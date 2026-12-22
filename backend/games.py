from flask import Blueprint, jsonify, request
from db import get_db
from auth import login_required, role_required
import math


games_bp = Blueprint(
    "games",
    __name__,
    url_prefix="/api/games"
)

@games_bp.route("/", methods=["GET"],strict_slashes=False)
@login_required

def get_games():
    conn = get_db()

    try:
        # 1. Lấy các tham số từ URL
        search = request.args.get("search", "").strip()
        genre = request.args.get("genre", "").strip()
        platform = request.args.get("platform", "").strip()
        publisher = request.args.get("publisher", "").strip()
        year = request.args.get("year", "").strip()
        # Lấy thông tin phân trang
        try:
            page = int(request.args.get("page", 1))
            limit = int(request.args.get("limit", 10))

            if page < 1 or limit < 1:
                raise ValueError

            limit = min(limit, 100)

        except ValueError:
            return jsonify({
                "success": False,
                "message": "Page and limit must be positive integers"
            }), 400

        # Tính OFFSET
        offset = (page - 1) * limit


        # 2. Khởi tạo điều kiện lọc
        conditions = ["g.game_name LIKE ?"]
        params = [f"%{search}%"]

        if genre:
            conditions.append("g.genre = ?")
            params.append(genre)

        if platform:
            conditions.append("p.platform_name = ?")
            params.append(platform)

        if publisher:
            conditions.append("pub.publisher_name = ?")
            params.append(publisher)

        if year:
            try:
                year = int(year)
            except ValueError:
                return jsonify({
                    "success": False,
                    "message": "Year must be a valid number"
                }), 400

            conditions.append("g.release_year = ?")
            params.append(year)

        # 3. Ghép các điều kiện WHERE
        where_clause = " AND ".join(conditions)


        # Đếm tổng số kết quả trước khi phân trang
        total = conn.execute(f"""
            SELECT COUNT(*)
            FROM game_sales gs
            JOIN games g
                ON gs.game_id = g.game_id
            JOIN platforms p
                ON gs.platform_id = p.platform_id
            LEFT JOIN publishers pub
                ON g.publisher_id = pub.publisher_id
            WHERE {where_clause}
        """, params).fetchone()[0]
    

        # 4. Truy vấn database
        rows = conn.execute(f"""
            SELECT
                g.game_id,
                p.platform_id,
                g.game_name,
                g.genre,
                p.platform_name,
                pub.publisher_name,
                g.release_year,gs.na_sales_m,
                gs.eu_sales_m,
                gs.jp_sales_m,
                gs.other_sales_m,
                gs.global_sales_m
            FROM game_sales gs
            JOIN games g
                ON gs.game_id = g.game_id
            JOIN platforms p
                ON gs.platform_id = p.platform_id
            LEFT JOIN publishers pub
                ON g.publisher_id = pub.publisher_id
            WHERE {where_clause}
            ORDER BY gs.global_sales_m DESC
            LIMIT ? OFFSET ?
        """, params + [limit, offset]).fetchall()

        # 5. Chuyển dữ liệu thành JSON
        games = []

        for row in rows:
            games.append({
                "id": f"{row['game_id']}-{row['platform_id']}",
                "game_id": row["game_id"],
                "platform_id": row["platform_id"],
                "name": row["game_name"],
                "genre": row["genre"],
                "platform": row["platform_name"],
                "publisher": row["publisher_name"],
                "year": row["release_year"],
                "na_sales": row["na_sales_m"],
                "eu_sales": row["eu_sales_m"],
                "jp_sales": row["jp_sales_m"],
                "other_sales": row["other_sales_m"],
                "sales": row["global_sales_m"]
            })

        total_pages = (total + limit - 1) // limit
        return jsonify({
            "success": True,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": total_pages,
            "data": games
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to retrieve games"
        }), 500

    finally:
        conn.close()


# api post game

@games_bp.route("/", methods=["POST"], strict_slashes=False)
@role_required("admin")
def add_game():
    conn = get_db()

    try:
        # 1. Nhận dữ liệu JSON từ frontend
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "message": "Invalid JSON data"
            }), 400

        # 2. Lấy và kiểm tra dữ liệu cơ bản
        name = data.get("name")
        publisher = data.get("publisher")
        platform = data.get("platform")
        genre = data.get("genre")
        year = data.get("year")

        if not all(isinstance(x, str) and x.strip()
                   for x in [name, publisher, platform]):
            return jsonify({
                "success": False,
                "message": "Name, publisher and platform are required"
            }), 400

        name = name.strip()
        publisher = publisher.strip()
        platform = platform.strip()
        genre = genre.strip() if isinstance(genre, str) else None

        # Kiểm tra năm phát hành
        if isinstance(year, bool):
            return jsonify({
                "success": False,
                "message": "Year must be a valid integer"
            }), 400

        try:
            year = int(year)
        except (ValueError, TypeError):
            return jsonify({
                "success": False,
                "message": "Year must be a valid integer"
            }), 400

        if year < 1950 or year > 2100:
            return jsonify({
                "success": False,
                "message": "Year is out of valid range"
            }), 400

        # 3. Nhận doanh số 4 khu vực
        import math

        sales_fields = {
            "na_sales": "na_sales_m",
            "eu_sales": "eu_sales_m",
            "jp_sales": "jp_sales_m",
            "other_sales": "other_sales_m"
        }

        sales = {}

        for key, column in sales_fields.items():
            value = data.get(key, 0)

            if isinstance(value, bool):
                return jsonify({
                    "success": False,
                    "message": f"{key} must be a valid number"
                }), 400

            try:
                value = float(value)
            except (ValueError, TypeError):
                return jsonify({
                    "success": False,
                    "message": f"{key} must be a valid number"
                }), 400

            if not math.isfinite(value) or value < 0:
                return jsonify({
                    "success": False,
                    "message": f"{key} must be non-negative"
                }), 400

            sales[column] = value

        # 4. Tự tính Global Sales
        global_sales = sum(sales.values())

        # 5. Tìm hoặc tạo Publisher
        row = conn.execute("""
            SELECT publisher_id
            FROM publishers
            WHERE publisher_name = ?
        """, (publisher,)).fetchone()

        if row:
            publisher_id = row["publisher_id"]
        else:
            cursor = conn.execute("""
                INSERT INTO publishers (publisher_name)
                VALUES (?)
            """, (publisher,))

            publisher_id = cursor.lastrowid

        # 6. Tìm hoặc tạo Game
        row = conn.execute("""
            SELECT game_id
            FROM games
            WHERE game_name = ?
              AND release_year = ?
              AND publisher_id = ?
        """, (name, year, publisher_id)).fetchone()

        if row:
            game_id = row["game_id"]
        else:
            cursor = conn.execute("""
                INSERT INTO games (
                    game_name,
                    release_year,
                    genre,
                    publisher_id
                )
                VALUES (?, ?, ?, ?)
            """, (name, year, genre, publisher_id))

            game_id = cursor.lastrowid

        # 7. Tìm hoặc tạo Platform
        row = conn.execute("""
            SELECT platform_id
            FROM platforms
            WHERE platform_name = ?
        """, (platform,)).fetchone()

        if row:
            platform_id = row["platform_id"]
        else:
            cursor = conn.execute("""
                INSERT INTO platforms (platform_name)
                VALUES (?)
            """, (platform,))

            platform_id = cursor.lastrowid

        # 8. Kiểm tra Game + Platform đã tồn tại chưa
        existing = conn.execute("""
            SELECT 1
            FROM game_sales
            WHERE game_id = ?
              AND platform_id = ?
        """, (game_id, platform_id)).fetchone()

        if existing:
            conn.rollback()

            return jsonify({
                "success": False,
                "message": "This game already exists on this platform"
            }), 409

        # 9. Thêm doanh số vào game_sales
        conn.execute("""
            INSERT INTO game_sales (
                game_id,
                platform_id,
                na_sales_m,
                eu_sales_m,
                jp_sales_m,
                other_sales_m,
                global_sales_m
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            game_id,
            platform_id,
            sales["na_sales_m"],
            sales["eu_sales_m"],
            sales["jp_sales_m"],
            sales["other_sales_m"],
            global_sales
        ))

        # 10. Xác nhận transaction
        conn.commit()

        return jsonify({
            "success": True,
            "message": "Game added successfully",
            "data": {
                "game_id": game_id,
                "platform_id": platform_id,
                "name": name,
                "platform": platform,
                "global_sales": global_sales
            }
        }), 201

    except Exception:
        conn.rollback()

        return jsonify({
            "success": False,
            "message": "Unable to add game"
        }), 500

    finally:
        conn.close()


# api update game


# API PUT - Update sales by platform


@games_bp.route(
    "/<int:game_id>/<int:platform_id>",
    methods=["PUT"]
)
@role_required("admin")
def update_game(game_id, platform_id):

    conn = get_db()

    try:
        # 1. Nhận dữ liệu JSON
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "message": "Invalid JSON data"
            }), 400

        # 2. Kiểm tra đủ 4 trường doanh số
        sales_fields = {
            "na_sales": "na_sales_m",
            "eu_sales": "eu_sales_m",
            "jp_sales": "jp_sales_m",
            "other_sales": "other_sales_m"
        }

        if not all(key in data for key in sales_fields):
            return jsonify({
                "success": False,
                "message": "All four sales fields are required"
            }), 400

        # 3. Kiểm tra dữ liệu doanh số
        sales = {}

        for key, column in sales_fields.items():

            value = data[key]

            if isinstance(value, bool):
                return jsonify({
                    "success": False,
                    "message": f"{key} must be a valid number"
                }), 400

            try:
                value = float(value)

            except (ValueError, TypeError):
                return jsonify({
                    "success": False,
                    "message": f"{key} must be a valid number"
                }), 400

            if not math.isfinite(value) or value < 0:
                return jsonify({
                    "success": False,
                    "message": f"{key} must be non-negative"
                }), 400

            sales[column] = value

        # 4. Tính Global Sales
        global_sales = sum(sales.values())

        # 5. Kiểm tra Game + Platform có tồn tại không
        existing = conn.execute("""
            SELECT 1
            FROM game_sales
            WHERE game_id = ?
              AND platform_id = ?
        """, (game_id, platform_id)).fetchone()

        if not existing:
            return jsonify({
                "success": False,
                "message": "Game or platform record not found"
            }), 404

        # 6. Cập nhật doanh số
        conn.execute("""
            UPDATE game_sales
            SET
                na_sales_m = ?,
                eu_sales_m = ?,
                jp_sales_m = ?,
                other_sales_m = ?,
                global_sales_m = ?
            WHERE game_id = ?
              AND platform_id = ?
        """, (
            sales["na_sales_m"],
            sales["eu_sales_m"],
            sales["jp_sales_m"],
            sales["other_sales_m"],
            global_sales,
            game_id,
            platform_id
        ))

        # 7. Xác nhận thay đổi
        conn.commit()

        return jsonify({
            "success": True,
            "message": "Game updated successfully",
            "data": {
                "game_id": game_id,
                "platform_id": platform_id,
                "na_sales": sales["na_sales_m"],
                "eu_sales": sales["eu_sales_m"],
                "jp_sales": sales["jp_sales_m"],
                "other_sales": sales["other_sales_m"],
                "global_sales": global_sales
            }
        }), 200

    except Exception:
        conn.rollback()

        return jsonify({
            "success": False,
            "message": "Unable to update game"
        }), 500

    finally:
        conn.close()



# API DELETE - Delete game by platform

@games_bp.route(
    "/<int:game_id>/<int:platform_id>",
    methods=["DELETE"]
)
@role_required("admin")
def delete_game(game_id, platform_id):

    conn = get_db()

    try:
        # 1. Kiểm tra game-platform có tồn tại không
        existing = conn.execute("""
            SELECT 1
            FROM game_sales
            WHERE game_id = ?
              AND platform_id = ?
        """, (game_id, platform_id)).fetchone()

        if not existing:
            return jsonify({
                "success": False,
                "message": "Game or platform record not found"
            }), 404

        # 2. Xóa bản ghi game_sales của platform được chọn
        conn.execute("""
            DELETE FROM game_sales
            WHERE game_id = ?
              AND platform_id = ?
        """, (game_id, platform_id))

        # 3. Kiểm tra game còn platform nào không
        remaining = conn.execute("""
            SELECT COUNT(*) AS total
            FROM game_sales
            WHERE game_id = ?
        """, (game_id,)).fetchone()["total"]

        game_deleted = False

        # 4. Nếu không còn platform thì xóa game
        if remaining == 0:
            conn.execute("""
                DELETE FROM games
                WHERE game_id = ?
            """, (game_id,))

            game_deleted = True

        conn.commit()

        return jsonify({
            "success": True,
            "message": "Game deleted successfully",
            "data": {
                "game_id": game_id,
                "platform_id": platform_id,
                "remaining_platforms": remaining,
                "game_deleted": game_deleted
            }
        }), 200

    except Exception:
        conn.rollback()

        return jsonify({
            "success": False,
            "message": "Unable to delete game"
        }), 500

    finally:
        conn.close()



    

