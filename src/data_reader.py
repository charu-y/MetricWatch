import pandas as pd
import os

def load_data(file_path):
    """
    Reads the business metrics Excel file and returns a cleaned DataFrame
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found at: {file_path}")

    df = pd.read_excel(file_path)
    return df
def remove_duplicates(df):
    """
    Removes exact duplicate rows. Reports how many were found.
    """
    duplicate_count = df.duplicated().sum()
    print(f"Duplicate rows found: {duplicate_count}")

    df = df.drop_duplicates()
    return df

def handle_missing_values(df):
    """
    Reports missing values per column, tehn fills them with the column average.
    """
    missing_counts = df.isnull().sum()
    print("Missing values per column:")
    print(missing_counts[missing_counts > 0])

    numeric_cols = df.select_dtypes(include="number").columns
    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())

    return df

def clean_data(df):
    """
    Full cleaning pipeline: remove duplicates, then handles missing values.
    """
    df = remove_duplicates(df)
    df = handle_missing_values(df)
    return df

def calculate_movement(df):
    """
    Calculates day-over-day change and percenatge chnange for each numeric metric.
    """
    df = df.sort_values("Date").reset_index(drop=True)

    numeric_cols = df.select_dtypes(include="number").columns

    for col in numeric_cols:
        df[f"{col}_change"] = df[col].diff()
        df[f"{col}_pct_change"] = df[col].pct_change() * 100

    return df


if __name__ == "__main__":
    df = load_data("../data/business_metrics.xlsx")
    print("Raw shape:", df.shape)

    df = clean_data(df)
    print("Cleaned shape:", df.shape)

    df = calculate_movement(df)
    print(df[["Date", "Revenue", "Revenue_change", "Revenue_pct_change"]].head(10))