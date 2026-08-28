# MetricWatch

An AI-powered anomaly detection agent that monitors business KPIs and automatically emails plain-English alerts when something looks off.

## The Problem

Most teams track KPIs in spreadsheets or dashboards — but dashboards only help if someone is actively looking at them. A sudden drop in revenue or a spike in refunds can go unnoticed for days if no one happens to check. MetricWatch removes that dependency: it watches the data for you and reaches out the moment something deviates from the norm, instead of waiting to be asked.

## How It Works

MetricWatch runs as a pipeline with four stages:

1. **Ingest** — reads daily business metrics (Revenue, Orders, Conversion Rate, Traffic, Cost, Refunds) from an Excel file
2. **Detect** — calculates a 7-day rolling average baseline for each metric, then flags any day where a metric moves beyond a defined threshold (a default sensitivity, with a custom, more lenient threshold for naturally volatile metrics like Refunds)
3. **Summarize** — converts each flagged anomaly into a plain-English sentence (e.g. *"Revenue decreased sharply (-62.6% vs. recent average)"*) instead of raw numbers
4. **Alert** — if any anomalies are found, combines them into a single email and sends it automatically via Gmail SMTP

No manual step is required after running the script — detection and alerting happen in one pass.

## Tech Stack

- **Python** — pandas for data processing, openpyxl for Excel reading
- **smtplib / email.message** — for constructing and sending real emails via Gmail's SMTP server
- **python-dotenv** — for safely loading credentials from a local `.env` file, kept out of version control
- **Git / GitHub** — incremental commits per feature, no notebooks — pure `.py` scripts throughout

## Sample Output

Console output:

```
MetricWatch Report
Total days analyzed: 120
Days with anomalies: 13
--------------------------------------------------
2026-05-21: Revenue decreased sharply (-62.6% vs. recent average). Meanwhile, Orders decreased sharply (-56.8% vs. recent average).
2026-06-05: Conversion_Rate decreased sharply (-66.0% vs. recent average). Meanwhile, Traffic increased sharply (133.9% vs. recent average).
2026-06-20: Refunds increased sharply (371.7% vs. recent average).
...
```

The same content is also delivered directly to the inbox as a single combined email alert.

## Setup

1. Clone the repo and install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create a `.env` file in the project root with your own Gmail credentials:
   ```
   EMAIL_ADDRESS=your_email@gmail.com
   EMAIL_APP_PASSWORD=your_16_character_app_password
   ```
   (Use a [Gmail App Password](https://myaccount.google.com/apppasswords), not your real account password — requires 2-Step Verification to be enabled.)
3. Place your metrics file at `data/business_metrics.xlsx` (or update the path in `main.py`)
4. Run the pipeline:
   ```bash
   python main.py
   ```

## Project Structure

```
MetricWatch/
├── data/                  # input Excel files
├── src/
│   ├── data_reader.py     # ingestion + cleaning
│   ├── anomaly_detector.py # rolling baseline + threshold flagging
│   ├── summarizer.py      # plain-English summary generation
│   └── alert_sender.py    # Gmail SMTP email alerting
├── main.py                # orchestrates the full pipeline
├── requirements.txt
└── .env                   # local secrets (not committed)
```

## Future Improvements

- Replace the rule-based summarizer with an LLM-generated summary for more natural, context-aware alert text
- Support multiple recipients / Slack as an alternate alert channel
- Add a scheduler (e.g. cron or GitHub Actions) to run the pipeline automatically on a daily cadence
