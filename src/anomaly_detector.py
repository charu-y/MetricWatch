import pandas as pd

def calculate_baseline(df, window = 7):
    """
    Calculates a rolling moving average for each numneric metric, used as the 'normal' baseline to compare today'svalue against.
    """
    numeric_cols = df.select_dtypes(include="number").columns

    for col in numeric_cols:
        if "_change" in col or "pct_change" in col:
            continue  #skip columns we already calculated in Day 1
        df[f"{col}_baseline"] = df[col].rolling(window=window, min_periods=1).mean()

    return df

def flag_anomalies(df, default_threshold=20, custom_thresholds={"Refunds": 50}):
    """
    Flags a metric as anomlaies if it deviates from its baseline by more than threshold_pct percent. Different metrics can have different thresholds via custom_thresholds.
    """
    if custom_thresholds is None:
        custom_thresholds = {}

    baseline_cols = [col for col in df.columns if col.endswith("_baseline")]

    for baseline_col in baseline_cols:
        original_col = baseline_col.replace("_baseline", "")
        deviation_col = f"{original_col}_deviation_pct"
        flag_col = f"{original_col}_is_anomaly"

        threshold = custom_thresholds.get(original_col, default_threshold)

        df[deviation_col] = ((df[original_col] - df[baseline_col]) / df[baseline_col]) * 100
        df[flag_col] = df[deviation_col].abs() > threshold

    return df


if __name__ == "__main__":
    from data_reader import load_data, clean_data, calculate_movement

    df = load_data("../data/business_metrics.xlsx")
    df = clean_data(df)
    df = calculate_movement(df)
    df = calculate_baseline(df)
    df = flag_anomalies(df)

    anomalies = df[df["Revenue_is_anomaly"]==True]
    print(f"Total anomalies detected: {len(anomalies)}")
    print(df[df["Revenue_deviation_pct"].abs()>20][["Date", "Revenue_deviation_pct"]])
