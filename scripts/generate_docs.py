import os
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

DATA_PATH = os.path.join("data", "processed", "cleaned_coffee_sales.csv")
CHART_DIR = os.path.join("outputs", "charts")
DOCS_DIR = "docs"
os.makedirs(DOCS_DIR, exist_ok=True)


def make_table(data, col_widths=None):
    tbl = Table(data, colWidths=col_widths, hAlign="LEFT")
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("ALIGN", (0, 0), (0, -1), "LEFT"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return tbl


def add_chart(story, filename, width, height, caption, cap_style):
    path = os.path.join(CHART_DIR, filename)
    if os.path.exists(path):
        story.append(Spacer(1, 6))
        story.append(Image(path, width=width, height=height))
        story.append(Paragraph(f"<i>{caption}</i>", cap_style))
        story.append(Spacer(1, 8))


def build_pdfs():
    df = pd.read_csv(DATA_PATH, parse_dates=["transaction_date"])

    total_rev = df["revenue"].sum()
    total_qty = int(df["transaction_qty"].sum())
    total_txns = len(df)
    avg_order = df["revenue"].mean()

    styles = getSampleStyleSheet()
    title_st = ParagraphStyle(
        "DocTitle",
        parent=styles["Title"],
        fontSize=17,
        leading=21,
        textColor=colors.HexColor("#1E3A8A"),
        spaceAfter=6,
    )
    sub_st = ParagraphStyle(
        "DocSub",
        parent=styles["Normal"],
        fontSize=10,
        leading=13,
        textColor=colors.HexColor("#475569"),
        spaceAfter=14,
    )
    h1_st = ParagraphStyle(
        "H1",
        parent=styles["Heading1"],
        fontSize=12.5,
        leading=16,
        textColor=colors.HexColor("#0F766E"),
        spaceBefore=10,
        spaceAfter=5,
    )
    body_st = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontSize=9.8,
        leading=14,
        spaceAfter=6,
    )
    cap_st = ParagraphStyle(
        "Caption",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#475569"),
    )

    # =========================================================================
    # 1. RESEARCH PAPER PDF
    # =========================================================================
    rp_path = os.path.join(DOCS_DIR, "research_paper.pdf")
    rp_doc = SimpleDocTemplate(rp_path, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=40, bottomMargin=40)
    rp_story = []

    rp_story.append(Paragraph("Sales Trend and Time-Based Performance Analysis for Afficionado Coffee Roasters", title_st))
    rp_story.append(
        Paragraph(
            "<b>Prepared by:</b> Ashu Kumar Thakur | Data Analytics Internship Project (Unified Mentor)<br/>"
            "<b>Dataset Scope:</b> 149,116 Retail Transactions across 3 NYC Store Locations (Jan 1 – Jun 30, 2025)",
            sub_st,
        )
    )

    rp_story.append(Paragraph("1. Abstract & Problem Statement", h1_st))
    rp_story.append(
        Paragraph(
            "In specialty coffee retail, operational profitability depends heavily on aligning barista staffing, inventory prep, "
            "and store operating hours with temporal customer demand. Despite logging 149,116 point-of-sale transactions in 2025, "
            "Afficionado Coffee Roasters lacked a consolidated analytical view of multi-month sales momentum, day-of-week demand "
            "stability, and intra-day rush windows across its three physical branches (Astoria, Hell's Kitchen, and Lower Manhattan). "
            "This study applies temporal feature engineering, statistical aggregation, and interactive visual analytics to replace "
            "intuition-based scheduling with quantitative workforce and operational planning.",
            body_st,
        )
    )

    rp_story.append(Paragraph("2. Dataset Audit & Temporal Reconstruction Methodology", h1_st))
    rp_story.append(
        Paragraph(
            "The raw dataset (Afficionado Coffee Roasters.xlsx) comprises 149,116 valid records with zero missing values, zero "
            "duplicate transaction IDs, positive unit prices ($0.80–$45.00), and positive quantities (1–8 units). Store operating "
            "timestamps span strictly from 06:00:00 to 20:59:32. Because the source log records year (2025) and HH:MM:SS timestamps "
            "without an explicit calendar date column, sequential daily clock resets (where transaction_time wraps from evening back "
            "to morning exactly 180 times) were programmatically detected to reconstruct 181 consecutive operating days "
            "(January 1, 2025 through June 30, 2025). Engineered features include transaction revenue (qty x unit_price), hour (0–23), "
            "day of week, weekday/weekend flags, ISO week number, and four standardized time buckets.",
            body_st,
        )
    )

    kpi_table = [
        ["Metric", "Observed Value", "Operational Benchmark"],
        ["Total Revenue (H1 2025)", f"${total_rev:,.2f}", "$3,860.84 average daily revenue"],
        ["Total Units Sold", f"{total_qty:,} units", "1.44 average units per transaction"],
        ["Total Transactions", f"{total_txns:,} orders", f"${avg_order:.2f} average order value"],
        ["Active Store Locations", "3 Branches", "Hell's Kitchen, Astoria, Lower Manhattan"],
        ["Peak Demand Window", "08:00 – 10:59 AM", "10:00 AM is #1 single peak hour ($88,673.39)"],
    ]
    rp_story.append(make_table(kpi_table, col_widths=[160, 140, 210]))
    rp_story.append(Spacer(1, 8))

    rp_story.append(Paragraph("3. Sales Trend Analysis (Daily & Monthly Growth)", h1_st))
    rp_story.append(
        Paragraph(
            "Monthly revenue more than doubled across the six-month observation window, rising from $81,677.74 in January "
            "and $76,145.19 in February to $156,727.76 in May and $166,485.88 in June (+103.8% growth from January to June). "
            "All three stores exhibited synchronized upward trajectories without seasonal contraction.",
            body_st,
        )
    )
    add_chart(rp_story, "01_daily_revenue_trend.png", 470, 196, "Figure 1: Daily revenue trajectory with 7-day moving average (Jan–Jun 2025).", cap_st)
    add_chart(rp_story, "02_monthly_store_trend.png", 450, 225, "Figure 2: Monthly revenue expansion across Astoria, Hell's Kitchen, and Lower Manhattan.", cap_st)

    rp_story.append(PageBreak())
    rp_story.append(Paragraph("4. Day-of-Week & Weekday vs. Weekend Performance", h1_st))
    rp_story.append(
        Paragraph(
            "Normalizing revenue and transaction volume per active calendar day reveals remarkably balanced demand across the week. "
            "Thursday ($3,910.66/day) and Monday ($3,898.96/day) lead slightly, while Wednesday ($3,781.94/day) is the softest day. "
            "Overall, Weekdays ($3,858.38/day; 822.88 txns/day) and Weekends ($3,866.95/day; 826.23 txns/day) differ by less than 0.25%, "
            "indicating that residential/leisure weekend foot traffic fully offsets weekday commuter volume.",
            body_st,
        )
    )
    add_chart(rp_story, "03_day_of_week_performance.png", 480, 185, "Figure 3: Average daily revenue and transaction volume by day of week.", cap_st)

    rp_story.append(Paragraph("5. Time-of-Day Demand & Time-Bucket Distribution", h1_st))
    rp_story.append(
        Paragraph(
            "Intra-day demand is heavily front-loaded. The Morning bucket (06:00–11:59) generates 55.56% of total revenue "
            "($388,288.67 across 81,751 orders), anchored by a sharp 3-hour commuter surge between 08:00 AM and 10:59 AM. "
            "Afternoon (12:00–16:59) contributes 29.30% ($204,720.83) with a mild mid-afternoon lull around 14:00–15:00, "
            "while Evening (17:00–21:59) accounts for 15.14% ($105,802.83). Late hours (22:00–05:59) record 0% activity.",
            body_st,
        )
    )
    add_chart(rp_story, "04_hourly_demand_curve.png", 460, 209, "Figure 4: Hourly transaction count and revenue curve (06:00–20:59).", cap_st)
    add_chart(rp_story, "05_time_bucket_revenue.png", 410, 230, "Figure 5: Revenue share across standardized operational time buckets.", cap_st)

    rp_story.append(PageBreak())
    rp_story.append(Paragraph("6. Cross-Location Temporal Comparison", h1_st))
    store_table = [
        ["Store Location", "Store ID", "Transactions", "Units Sold", "Total Revenue", "Peak Hour"],
        ["Hell's Kitchen", "8", "50,735", "71,737", "$236,511.17", "10:00 AM ($33,605.81)"],
        ["Astoria", "3", "50,599", "70,991", "$232,243.91", "10:00 AM ($24,426.12)"],
        ["Lower Manhattan", "5", "47,782", "71,742", "$230,057.25", "10:00 AM ($30,641.46)"],
    ]
    rp_story.append(make_table(store_table, col_widths=[105, 50, 80, 75, 90, 110]))
    rp_story.append(Spacer(1, 6))
    rp_story.append(
        Paragraph(
            "While all three locations peak at 10:00 AM, evening retention diverges sharply by neighborhood profile. "
            "Lower Manhattan (a commercial financial district) sees steep post-commute drop-off after 18:00 (only 125 transactions "
            "at 19:00 and 75 at 20:00), whereas residential Astoria and theater/dining-oriented Hell's Kitchen sustain strong "
            "evening traffic through 19:00–20:00.",
            body_st,
        )
    )
    add_chart(rp_story, "06_store_hourly_heatmap.png", 480, 166, "Figure 6: Store Location x Hour revenue heatmap highlighting branch-level divergence.", cap_st)

    rp_story.append(Paragraph("7. Actionable Operational & Staffing Recommendations", h1_st))
    recs = [
        "<b>1. Peak-Window Shift Concentration (07:30 – 11:30 AM):</b> Schedule maximum barista coverage and pre-batch popular brewed coffees/pastries ahead of the 08:00–10:59 rush, which drives over half of daily revenue.",
        "<b>2. Branch-Specific Evening Closing Hours:</b> Reduce Lower Manhattan staffing to a lean skeleton crew after 18:00 (or test a 19:00 close), while maintaining full evening shifts in Astoria and Hell's Kitchen until 20:00.",
        "<b>3. Midday Lull Optimization (14:00 – 16:00):</b> Utilize the post-lunch slowdown for inventory restocking, equipment cleaning, and targeted afternoon combo promotions (e.g., tea/chocolate + bakery pairings).",
        "<b>4. Seven-Day Equalized Scheduling:</b> Avoid cutting weekend headcount; weekend daily demand ($3,866.95/day) matches weekday volume ($3,858.38/day), requiring full weekend shift parity.",
    ]
    for r in recs:
        rp_story.append(Paragraph(r, body_st))

    rp_doc.build(rp_story)

    # =========================================================================
    # 2. EXECUTIVE SUMMARY FOR GOVERNMENT & INSTITUTIONAL STAKEHOLDERS PDF
    # =========================================================================
    es_path = os.path.join(DOCS_DIR, "executive_summary.pdf")
    es_doc = SimpleDocTemplate(es_path, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=40, bottomMargin=40)
    es_story = []

    es_story.append(Paragraph("EXECUTIVE SUMMARY: Urban Specialty Retail Demand & Workforce Efficiency", title_st))
    es_story.append(
        Paragraph(
            "<b>Prepared for:</b> Government Economic Development, Labor Planning & Municipal Commerce Stakeholders<br/>"
            "<b>Case Study:</b> Afficionado Coffee Roasters (New York City Multi-Branch Operations, H1 2025)",
            sub_st,
        )
    )

    es_story.append(Paragraph("1. Purpose & Economic Context", h1_st))
    es_story.append(
        Paragraph(
            "Small and mid-sized specialty food-and-beverage retailers form a vital pillar of urban neighborhood employment and "
            "commercial corridor vitality. Analyzing 149,116 point-of-sale transactions ($698,812.33 gross revenue; 214,470 units sold) "
            "across three distinct New York City commercial zones—Lower Manhattan (financial core), Hell's Kitchen (midtown mixed-use), "
            "and Astoria (residential neighborhood)—provides empirical evidence on urban consumer mobility, peak transit-linked retail "
            "demand, and sustainable shift scheduling.",
            body_st,
        )
    )

    es_story.append(Paragraph("2. Key Empirical Findings", h1_st))
    es_bullets = [
        "<b>Sustained Post-Winter Commercial Expansion:</b> Monthly retail turnover rose 103.8% from January ($81,677.74) to June 2025 ($166,485.88), reflecting strong spring/summer urban foot-traffic recovery across all three districts.",
        "<b>Morning Transit-Corridor Concentration:</b> 55.56% of all retail spending ($388,288.67) occurs between 06:00 AM and 11:59 AM, peaking sharply during the 08:00–10:59 AM commuter window.",
        "<b>Neighborhood Foot-Traffic Divergence:</b> Commercial office zones (Lower Manhattan) experience steep evening drop-offs after 18:00, whereas residential and entertainment districts (Astoria and Hell's Kitchen) sustain active evening commerce until 20:00.",
        "<b>7-Day Economic Continuity:</b> Weekend average daily revenue ($3,866.95/day) matches weekday revenue ($3,858.38/day), demonstrating stable seven-day neighborhood economic activity.",
    ]
    for b in es_bullets:
        es_story.append(Paragraph(f"• {b}", body_st))

    add_chart(es_story, "06_store_hourly_heatmap.png", 480, 166, "Exhibit 1: Hourly commercial revenue distribution across NYC store districts.", cap_st)

    es_story.append(Paragraph("3. Strategic & Policy Implications for Workforce & Retail Planning", h1_st))
    es_recs = [
        "<b>Predictable Shift Scheduling & Labor Welfare:</b> Data-backed peak windows (07:30–11:30 AM) allow retailers to offer predictable core shifts rather than reactive on-call scheduling, improving retail worker income stability while reducing idle labor overhead.",
        "<b>District-Tailored Operating Hours & Transit Alignment:</b> Commercial-core businesses benefit from early opening (06:00 AM) and earlier evening wind-down (19:00 PM), aligning store hours with municipal transit frequency and public safety lighting.",
        "<b>Digital Analytics Adoption for SMEs:</b> Deploying lightweight open-source BI tools (such as the companion Streamlit analytics application) enables local brick-and-mortar enterprises to optimize inventory, curb food/beverage waste, and strengthen unit economics.",
    ]
    for r in es_recs:
        es_story.append(Paragraph(f"• {r}", body_st))

    es_doc.build(es_story)
    print("Generated successfully:")
    print(" ->", rp_path)
    print(" ->", es_path)


if __name__ == "__main__":
    build_pdfs()