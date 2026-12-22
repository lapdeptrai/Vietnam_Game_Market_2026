import sqlite3
import re

from functools import wraps
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash
from flask import session
from werkzeug.security import check_password_hash

from db import get_db

# 1 create auth blueprint

auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/api/auth"
)

# PHÂN QUYỀN
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        if "user_id" not in session:
            return jsonify({
                "success": False,
                "message": "Please login first"
            }), 401

        return f(*args, **kwargs)

    return decorated_function


def role_required(required_role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):

            # Kiểm tra đăng nhập
            if "user_id" not in session:
                return jsonify({
                    "success": False,
                    "message": "Please login first"
                }), 401

            # Kiểm tra quyền
            if session.get("role") != required_role:
                return jsonify({
                    "success": False,
                    "message": "You do not have permission"
                }), 403

            return f(*args, **kwargs)

        return decorated_function
    return decorator


# 2 validate register

def validate_register(username,password):
    #check empty
    if not username or not password:
        return "usernam and pass are require"
    
    # username 4-30 characters
    username = username.strip()
    if not re.fullmatch(r"[a-zA-Z0-9_]{4,30}",username):
        return "Username must contain 4-30 letters, numbers or underscores"
    
    #pass >=8 character
    if len(password)<8:
        return "Password must contain at least 8 characters"
    
    if len(password)>128:
        return "Password is too long"
    
    return None

# register api

@auth_bp.route("/register", methods=["POST"])
def register():
    
    # get json
    data = request.get_json(silent=True)
    
    if not isinstance(data,dict):
        return jsonify({
            "success": False,
            "message": "Invalid JSON data"
        }),400
    
    
    username = data.get("username")
    password = data.get("password")
    
    # validate data type
    if not isinstance(username,str) or not isinstance(password, str):
        return jsonify({
            "success": False,
            "message": "Username and password must be strings"
        }),400
    username = username.strip()
    
    
    #validate input
    error = validate_register(username,password)
    if error:
        return jsonify({
            "success": False,
            "message": error
        }),400
    
    conn = get_db()
    
    
    try:
        # Check existing username
        existing_user = conn.execute(
            """
                SELECT user_id FROM users WHERE username = ?
            """,(username,)
        ).fetchone()
        
        if existing_user:
            return jsonify({
                "success": False,
                "message": "Username already exists"
            }), 409
        
        # hash pass
        password_hash = generate_password_hash(
            password,
            method="scrypt"
        )
        
        
        # insert new user
        with conn:
            
            conn.execute(
                """
                INSERT INTO users (
                    username,
                    password_hash
                )
                VALUES (?, ?)
                """,(username,password_hash)
            )
        
        return jsonify({
            "success": True,
            "message": "Account registered successfully"
        }),201
    
    except sqlite3.IntegrityError:
        return jsonify({
            "success": False,
            "message": "Username already exists"
        }), 409
    
    except sqlite3.Error:
        return jsonify({
            "success": False,
            "message": "Database error"
        }), 500
    
    finally:
        conn.close



### api login
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    # Kiểm tra JSON
    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Invalid JSON data"
        }), 400

    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({
            "success": False,
            "message": "Username and password are required"
        }), 400

    username = username.strip()

    conn = get_db()

    try:
        # Tìm tài khoản
        user = conn.execute(
            """
            SELECT user_id, username, password_hash, role
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

        # Kiểm tra tài khoản và mật khẩu
        if user is None or not check_password_hash(
            user["password_hash"], password
        ):
            return jsonify({
                "success": False,
                "message": "Invalid username or password"
            }), 401

        # Xóa Session cũ và tạo Session mới
        session.clear()

        session.permanent = True
        session["user_id"] = user["user_id"]
        session["username"] = user["username"]
        session["role"] = user["role"]

        return jsonify({
            "success": True,
            "message": "Login successful",
            "user": {
                "user_id": user["user_id"],
                "username": user["username"],
                "role": user["role"]
            }
        }), 200

    except sqlite3.Error:
        return jsonify({
            "success": False,
            "message": "Database error"
        }), 500

    finally:
        conn.close()   


# api kiem tra trang thai dang nhap
@auth_bp.route("/me", methods=["GET"])
def me():
    if "user_id" not in session:
        return jsonify({
            "success": False,
            "message": "Not logged in"
        }), 401

    return jsonify({
        "success": True,
        "user": {
            "user_id": session["user_id"],
            "username": session["username"],
            "role": session["role"]
        }
    }), 200



#api logout
@auth_bp.route("/logout", methods=["POST"])
def logout():
    if "user_id" not in session:
        return jsonify({
            "success": False,
            "message": "Not logged in"
        }), 401

    session.clear()

    return jsonify({
        "success": True,
        "message": "Logout successful"
    }), 200



# API THỬ NGHIỆM PHÂN quyền
@auth_bp.route("/viewer-area", methods=["GET"])
@login_required
def viewer_area():
    return jsonify({
        "success": True,
        "message": "Welcome to Game Market",
        "access": "authenticated"
    }), 200


@auth_bp.route("/admin-area", methods=["GET"])
@role_required("admin")
def admin_area():
    return jsonify({
        "success": True,
        "message": "Welcome Admin",
        "access": "admin"
    }), 200


