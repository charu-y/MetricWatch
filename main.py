import sys
sys.path.append("src")
from alert_sender import send_alert_email

from data_reader import load_data, clean_data, calculate_movement
from anomaly_detector import calculate_baseline, flag_anomalies
from summarizer import summarize_day

def run_pipeline(file_path):
    """
    Runs the full MetricWatch pipeline: load, clean, detect anomalies, summarize.
    Returns the processed DataFrame and a list of (date, summary) for anomalous days.
    """
    df = load_data(file_path)
    df = clean_data(df)
    df = calculate_movement(df)
    df = calculate_baseline(df)
    df = flag_anomalies(df, default_threshold=20, custom_thresholds={"Refunds": 50})

    metrics_to_check = ["Revenue", "Orders", "Conversion_Rate", "Traffic", "Cost", "Refunds"]

    anomaly_summaries = []
    for idx, row in df.iterrows():
        summary = summarize_day(row, metrics_to_check)
        if summary:
            anomaly_summaries.append((row["Date"].date(), summary))

    return df, anomaly_summaries

if __name__ == "__main__":
    df, anomalies = run_pipeline("data/business_metrics.xlsx")

    print(f"MetricWatch Report")
    print(f"Total days analyzed: {len(df)}")
    print(f"Days with anomalies: {len(anomalies)}")
    print("-" * 50)

    for date, summary in anomalies:
        print(f"{date}: {summary}")

    if anomalies:
        body_line = []
        for date, summary in anomalies:
            line = f"{date}: {summary}"
            body_line.append(line)

        email_body = "\n" .join(body_line)
        subject = f"MetricWatch Alert: {len(anomalies)} anomalies detected"

        send_alert_email(subject, email_body)