import pandas as pd


def describe_change(metric_name, deviation_pct):
    """
    Converts a single metric's deviation into a plain-English phrase.
    """
    direction = "increased" if deviation_pct > 0 else "decreased"
    magnitude = "sharply" if abs(deviation_pct) > 40 else "noticeably"

    return f"{metric_name} {direction} {magnitude} ({deviation_pct:.1f}% vs. recent average)"


def summarize_day(row, metric_columns):
    """
    Takes one row of data and a list of metric names to check.
    Returns a plain-English summary of all anomalous metrics for that day.
    """
    sentences = []

    for metric in metric_columns:
        is_anomaly_col = f"{metric}_is_anomaly"
        deviation_col = f"{metric}_deviation_pct"

        if row.get(is_anomaly_col) == True:
            sentence = describe_change(metric, row[deviation_col])
            sentences.append(sentence)

    if not sentences:
        return None

    return ". Meanwhile, ".join(sentences) + "."


if __name__ == "__main__":
    import sys
    sys.path.append("..")
    from data_reader import load_data, clean_data, calculate_movement
    from anomaly_detector import calculate_baseline, flag_anomalies

    df = load_data("../data/business_metrics.xlsx")
    df = clean_data(df)
    df = calculate_movement(df)
    df = calculate_baseline(df)
    df = flag_anomalies(df, default_threshold=20, custom_thresholds={"Refunds": 50})

    metrics_to_check = ["Revenue", "Orders", "Conversion_Rate", "Traffic", "Cost", "Refunds"]

    print(f"Total rows in dataset: {len(df)}")
    print(f"Total Revenue anomalies: {df['Revenue_is_anomaly'].sum()}")
    print("---")

    anomaly_count = 0
    for idx, row in df.iterrows():
        summary = summarize_day(row, metrics_to_check)
        if summary:
            anomaly_count += 1
            print(f"{row['Date'].date()}: {summary}")

    print("---")
    print(f"Total days with anomalies printed: {anomaly_count}")