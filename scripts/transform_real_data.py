import pandas as pd

def transform_to_weekly(input_path, output_path):
    df = pd.read_csv(input_path)
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])

    weekly = df.set_index("Order_Date").groupby(pd.Grouper(freq="W")).agg(
        Revenue=("Revenue", "sum"),
        Orders=("Order_ID", "count"),
        Cost=("Cost", "sum"),
        Refunds=("Order_Status", lambda x: (x == "Returned").sum())
    ).reset_index().rename(columns={"Order_Date": "Date"})

    weekly.to_excel(output_path, index=False)
    print(f"Saved {len(weekly)} weeks to {output_path}")
    return weekly

if __name__ == "__main__":
    transform_to_weekly(
        "data/ecommerce_sales_dataset.csv",
        "data/real_world_metrics.xlsx"
    )