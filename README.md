🔗 **Live Interactive Dashboard:** https://afficionado-coffee-analysisgit-fbbubfasrnbwwqvxbvsqnd.streamlit.app

# â˜• Afficionado Coffee Roasters â€” Sales Trend & Time-Based Performance Analysis

An end-to-end temporal sales analytics project and interactive **Streamlit** decision-support dashboard built to uncover peak demand hours, day-of-week trends, and cross-location customer behavior across Afficionado Coffee Roasters' three NYC locations (**Astoria**, **Hell's Kitchen**, and **Lower Manhattan**).

## ðŸ“Š Key Findings (H1 2025)
- **Total Revenue:** `$698,812.33` across `149,116` transactions and `214,470` units sold.
- **Strong Growth Trajectory:** Monthly revenue grew **+103.8%** from January (`$81,677.74`) to June 2025 (`$166,485.88`).
- **Morning Rush Dominance:** **55.56%** of total revenue (`$388,288.67`) occurs during **Morning (06:00â€“11:59)**, peaking at **10:00 AM** (`$88,673.39`).
- **Weekday vs. Weekend Parity:** Average daily revenue is virtually identical on Weekdays (`$3,858.38/day`) and Weekends (`$3,866.95/day`).
- **Location Divergence:** Lower Manhattan experiences steep post-commute evening drop-off after 18:00, while Astoria and Hell's Kitchen sustain evening traffic through 20:00.

## ðŸ—‚ï¸ Repository Structure
```text
â”œâ”€â”€ app.py                        # Interactive Streamlit dashboard
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ raw/                      # Original Excel dataset
â”‚   â””â”€â”€ processed/                # Cleaned & feature-engineered CSV
â”œâ”€â”€ docs/
â”‚   â”œâ”€â”€ research_paper.pdf        # Full EDA research paper with embedded charts
â”‚   â””â”€â”€ executive_summary.pdf     # Executive brief for stakeholders
â”œâ”€â”€ outputs/charts/               # High-resolution (300 DPI) static visualizations
â”œâ”€â”€ scripts/
â”‚   â”œâ”€â”€ preprocess.py             # Validation, date reconstruction & feature engineering
â”‚   â”œâ”€â”€ eda_analysis.py           # Statistical summaries & chart generation
â”‚   â””â”€â”€ generate_docs.py          # Automated PDF report builder
â””â”€â”€ requirements.txt              # Python dependencies
