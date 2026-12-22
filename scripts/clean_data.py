import pandas as pd
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "game_market_raw_combined.csv"



# define cols
REQUIRED_COLUMNS = [
    "game_name",
    "release_year",
    "genre",
    "platform_name",
    "publisher_name",
    "na_sales_m",
    "eu_sales_m",
    "jp_sales_m",
    "other_sales_m",
    "global_sales_m"
]

TEXT_COLUMNS = [
    "game_name",
    "genre",
    "platform_name",
    "publisher_name"
]

INTEGER_COLUMNS = [
    "release_year"
]

FLOAT_COLUMNS = [
    "na_sales_m",
    "eu_sales_m",
    "jp_sales_m",
    "other_sales_m",
    "global_sales_m"
]

# Load draw data
def load_raw_data():
    df = pd.read_csv(RAW_FILE)
    print(f"Raw data: {len(df)} rows")
    return df


# validate cols

def validate_columns(df):
    missing_cols = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]
    
    if missing_cols:
        raise ValueError(
            f"Missing columns: {missing_cols}"
        )
    return df[REQUIRED_COLUMNS].copy()

# clean text data
def clean_text(df):
    for col in TEXT_COLUMNS:
        
        df[col] = (
            df[col].astype("string").str.strip().replace("",pd.NA)
        )
    return df

# convert data types

def convert_data_types(df):
    #convert interger
    for col in INTEGER_COLUMNS:
        df[col] = pd.to_numeric(
            df[col],errors="coerce"
        ).astype("Int64")
    
    #convert float
    for col in FLOAT_COLUMNS:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )
    return df

# remove duplicate
def remove_duplicates(df):
    before = len(df)
    df = df.drop_duplicates()
    after = len(df)
    print(f"remove duplicate: {before-after}")
    return df

# data quality reprot
def data_quality_report(df):
    
    print("\n===== DATA QUALITY REPORT =====")

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isna().sum())

    print("\nDuplicate game names:")
    print(df["game_name"].duplicated().sum())

    print("\nNegative sales:")
    print((df[FLOAT_COLUMNS] < 0).sum())

    print("\nTotal rows:", len(df))
    
# main cleaning pipeline
def clean_data():
    df = load_raw_data()
    df = validate_columns(df)
    df = clean_text(df)
    df = convert_data_types(df)
    df = remove_duplicates(df)
    data_quality_report(df)
    return df

#===================================
if __name__ == "__main__":
    clean_df = clean_data()
    print("\nFirst 5 cleaned records:")
    print(clean_df.head())
    