# ☕ Afficionado Coffee Roasters — Sales Trend & Time-Based Performance Analysis

An end-to-end temporal sales analytics project and interactive **Streamlit** decision-support dashboard built to uncover peak demand hours, day-of-week trends, and cross-location customer behavior across Afficionado Coffee Roasters' three NYC locations (**Astoria**, **Hell's Kitchen**, and **Lower Manhattan**).

## 📊 Key Findings (H1 2025)
- **Total Revenue:** `$698,812.33` across `149,116` transactions and `214,470` units sold.
- **Strong Growth Trajectory:** Monthly revenue grew **+103.8%** from January (`$81,677.74`) to June 2025 (`$166,485.88`).
- **Morning Rush Dominance:** **55.56%** of total revenue (`$388,288.67`) occurs during **Morning (06:00–11:59)**, peaking at **10:00 AM** (`$88,673.39`).
- **Weekday vs. Weekend Parity:** Average daily revenue is virtually identical on Weekdays (`$3,858.38/day`) and Weekends (`$3,866.95/day`).
- **Location Divergence:** Lower Manhattan experiences steep post-commute evening drop-off after 18:00, while Astoria and Hell's Kitchen sustain evening traffic through 20:00.

## 🗂️ Repository Structure
```text
├── app.py                        # Interactive Streamlit dashboard
├── data/
│   ├── raw/                      # Original Excel dataset
│   └── processed/                # Cleaned & feature-engineered CSV
├── docs/
│   ├── research_paper.pdf        # Full EDA research paper with embedded charts
│   └── executive_summary.pdf     # Executive brief for stakeholders
├── outputs/charts/               # High-resolution (300 DPI) static visualizations
├── scripts/
│   ├── preprocess.py             # Validation, date reconstruction & feature engineering
│   ├── eda_analysis.py           # Statistical summaries & chart generation
│   └── generate_docs.py          # Automated PDF report builder
└── requirements.txt              # Python dependencies