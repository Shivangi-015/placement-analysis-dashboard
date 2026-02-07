# College Placement Analytics Dashboard

A Streamlit dashboard to analyze college placement data with interactive Plotly charts and PDF report export.

---

## What problem this dashboard solves

Placement cells and admins need to:

- **See at a glance** how placement rate and salaries vary by branch and over time.
- **Compare branches** on placement %, average package, and internship conversion.
- **Identify top recruiters and roles** so students and counselors know where to focus.
- **Share a single report** (e.g. with leadership) without sending raw CSV or screenshots.

This app turns a single CSV of placement data into:

- **Overview metrics** (total placed, avg placement %, avg/highest package) that respect your filters.
- **Trend charts** (placement %, salary, internship conversion) so you can spot improvements or drops.
- **Year-specific views** (branch comparison, top companies, top roles) for planning and storytelling.
- **A downloadable PDF** that includes all charts for offline use.

---

## How to run it locally

### 1. Prerequisites

- **Python 3.8+** installed on your machine.

### 2. Get the project and data

- Clone or copy this project folder.
- Add your placement data: put **`placement_data.csv`** in the **same folder** as `app.py`.

Expected CSV columns:

`year`, `branch`, `total_students`, `placed_students`, `unplaced_students`,  
`placement_percentage`, `highest_package_LPA`, `median_package_LPA`, `lowest_package_LPA`, `avg_package_LPA`,  
`top_company_1`, `top_company_1_students`, `top_company_2`, `top_company_2_students`,  
`top_company_3`, `top_company_3_students`,  
`top_job_role_1`, `top_job_role_2`, `top_job_role_3`,  
`internship_conversion_rate_percent`

### 3. Install dependencies

```bash
# Optional but recommended: use a virtual environment
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
```

### 4. Start the app

From the project folder:

```bash
streamlit run app.py
```

The app opens in your browser (usually **http://localhost:8501**).

### 5. Use the dashboard

- **Sidebar:** Choose **Year** and **Branch** (or “All”) to filter the overview metrics.
- **Overview:** Four metrics for the selected year and branch (or all data if nothing matches).
- **Trends:** Placement %, salary, and internship conversion over time (uses all data).
- **Year-specific:** Branch comparison, top recruiters, and top roles for the selected year.
- **Export:** Click “Generate PDF Report”, then “Download PDF” to save a report with all charts.

If the app can’t find or read the CSV, it shows an error and asks you to add `placement_data.csv` in the correct place.

---

## How to interpret the insights

| What you see | How to interpret it |
|--------------|----------------------|
| **Total Placed** | Number of students who got at least one offer (for selected year/branch). |
| **Avg Placement %** | Share of eligible students placed. Higher = stronger placement outcome. Compare across branches or years. |
| **Avg Package (LPA)** | Mean salary in Lakhs Per Annum. Use with **Highest Package** to see spread. |
| **Highest Package (LPA)** | Best offer in that slice. Useful for “peak” outcomes and branding. |
| **Placement % by branch (trend)** | Lines going up = improving placement; flat or down = need attention. Compare branches on the same chart. |
| **Salary trends (median vs avg)** | Median = typical offer; avg can be pulled up by a few high packages. Both rising = salary growth. |
| **Branch comparison** | Side‑by‑side placement % and avg package for one year. Highlights which branches lead or lag. |
| **Internship conversion rate** | % of interns who got a full‑time offer. Higher = internships are leading to jobs. |
| **Top recruiters** | Companies that hired the most students (selected year). Use for “who to invite” and student prep. |
| **Top job roles** | Most common roles; count = how many branches list that role. Shows where demand is. |

**LPA** = Lakhs Per Annum (1 LPA = ₹1,00,000 per year).

---

## Project structure and clean code

The code is split so that **UI**, **analytics**, and **I/O** stay separate and easy to change.

### What belongs where

| Layer | Module | Responsibility | Depends on |
|-------|--------|----------------|------------|
| **Utils** | `utils.py` | Data loading (CSV), config (e.g. `CSV_PATH`), image export (Plotly → bytes), and **PDF assembly** (list of figures → PDF bytes). No knowledge of Streamlit or chart logic. | pandas (for read_csv only), plotly.io, reportlab |
| **Analytics** | `analytics.py` | All **chart building** (Plotly figures) and **metric computation** (e.g. KPIs) from DataFrames. Inputs: `df`, optional params like `year`. Outputs: figures or dicts. No UI, no file I/O. | pandas, plotly |
| **App** | `app.py` | **Streamlit UI only**: layout, sidebar filters, captions, empty states. Calls `utils` for load/PDF and `analytics` for charts and KPIs. Does not implement chart logic or PDF layout. | streamlit, utils, analytics |

### How this avoids tight coupling

- **Utils** does not import `analytics` or `streamlit`. PDF is built from a list of `(title, figure)`; the app (or any script) decides which charts to include and gets figures from `analytics`. So changing charts or adding new ones doesn’t force changes inside `utils`.
- **Analytics** does not import `utils` or `streamlit`. It only needs DataFrames and simple parameters. You can reuse the same functions in a CLI, notebook, or another UI without pulling in Streamlit or file paths.
- **App** is the only place that knows about “year selectbox”, “branch filter”, and “when filtered data is empty”. It adapts the same analytics and utils for this UI (e.g. showing an info message instead of an empty chart).

So: **utils** = I/O and documents; **analytics** = data → charts and numbers; **app** = orchestration and UX.

---

## File structure

```
project-analysis-dashboard/
  app.py              # Streamlit UI and orchestration
  analytics.py        # Chart building and KPI computation
  utils.py            # Data load, image export, PDF build
  requirements.txt    # Python dependencies
  README.md           # This file
  placement_data.csv   # Add this file manually
```

## Tech stack

- **Python** 3.8+
- **Streamlit** — UI
- **Pandas** — data handling
- **Plotly** — interactive charts
- **ReportLab** — PDF export
- **Kaleido** — Plotly → image (for PDF)

## Notes

- If `placement_data.csv` is missing or invalid, the app shows an error and stops.
- When filters remove all rows, the app shows a warning and falls back to overall metrics and full-data charts so you never see misleading zeros or blank charts.
- PDF generation needs Kaleido (in `requirements.txt`) to render Plotly charts as images.
