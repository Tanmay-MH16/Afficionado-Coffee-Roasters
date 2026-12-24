# Afficionado Coffee Roasters — Sales Trend & Time-Based Performance Analysis

A Streamlit analytics dashboard built from the supplied **Afficionado Coffee Roasters.xlsx** workbook and aligned to the supplied project brief.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment (recommended).
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Start the dashboard:
   ```bash
   streamlit run app.py
   ```

## Pages
- Overview — sales KPIs, hourly revenue and category mix.
- Sales Trends — hourly revenue, transaction count and units.
- Time of Day — hourly and daypart demand.
- Store Performance — store-level comparison.
- Product Intelligence — category mix and product drill-down.
- Data Explorer — filtered transaction records and CSV export.
- Methodology — validation, definitions and source limitations.

## Source-data integrity
The workbook contains 149,116 transaction rows and 11 columns. All records have year 2025 and a transaction time, but there is **no calendar date or weekday column**. Daily/weekly/monthly trends and day-of-week comparisons are therefore intentionally not fabricated or presented as calculated results.

Revenue is calculated as `transaction_qty * unit_price`. It represents transaction sales value, not profit.

## Design
The interface uses a premium dark-charcoal and warm-cream palette, centered Afficionado wordmark, minimalist navigation symbols, editorial serif headings and warm neutral chart accents. The logo included in `assets/afficionado_logo.svg` is a clean vector wordmark recreation for this dashboard, not an official supplied brand asset.

## Project structure
```text
Afficionado_Coffee_Roasters_Project/
├── app.py
├── dashboard_utils.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
├── assets/
│   ├── afficionado_logo.svg
│   └── brand_mark.svg
└── data/
    └── Afficionado_Coffee_Roasters.xlsx
```
