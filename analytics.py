"""
Analytics: chart building and metric computation from placement data.
No UI or I/O—only DataFrame in, figures and dicts out.
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def compute_kpis(df):
    """
    Compute summary metrics from a placement DataFrame.
    Returns a dict with keys: total_placed, avg_placement_pct, avg_package_lpa, highest_package_lpa.
    Safe for empty df (returns zeros and 0.0 where applicable).
    """
    if df is None or df.empty:
        return {
            "total_placed": 0,
            "avg_placement_pct": 0.0,
            "avg_package_lpa": 0.0,
            "highest_package_lpa": 0.0,
        }
    return {
        "total_placed": int(df["placed_students"].sum()),
        "avg_placement_pct": round(df["placement_percentage"].mean(), 1),
        "avg_package_lpa": round(df["avg_package_LPA"].mean(), 1),
        "highest_package_lpa": int(df["highest_package_LPA"].max()),
    }


def build_placement_pct_chart(df):
    """Placement percentage by branch over years. Returns None if df is empty or has no rows."""
    if df is None or df.empty or "year" not in df.columns or "placement_percentage" not in df.columns:
        return None
    fig = px.line(
        df,
        x="year",
        y="placement_percentage",
        color="branch",
        markers=True,
        title="Placement % by Branch Over Years",
    )
    fig.update_layout(
        xaxis_title="Year",
        yaxis_title="Placement %",
        legend_title="Branch",
        hovermode="x unified",
    )
    return fig


def build_salary_trends_chart(df):
    """Median and average package (LPA) by branch over years. Returns None if df empty."""
    if df is None or df.empty or "branch" not in df.columns:
        return None
    fig = go.Figure()
    for branch in df["branch"].unique():
        b = df[df["branch"] == branch]
        fig.add_trace(
            go.Scatter(
                x=b["year"],
                y=b["median_package_LPA"],
                name=f"{branch} (median)",
                mode="lines+markers",
                line=dict(dash="solid"),
            )
        )
        fig.add_trace(
            go.Scatter(
                x=b["year"],
                y=b["avg_package_LPA"],
                name=f"{branch} (avg)",
                mode="lines+markers",
                line=dict(dash="dot"),
            )
        )
    fig.update_layout(
        title="Salary Trends (Median & Avg LPA) by Branch",
        xaxis_title="Year",
        yaxis_title="Package (LPA)",
        legend_title="Branch & type",
        hovermode="x unified",
    )
    return fig


def build_branch_comparison_chart(df, year_val):
    """Placement % and avg package by branch for one year. Returns None if no data for that year."""
    if df is None or df.empty:
        return None
    sub = df[df["year"] == year_val]
    if sub.empty:
        return None
    fig = make_subplots(
        rows=2,
        cols=1,
        subplot_titles=("Placement %", "Avg Package (LPA)"),
        vertical_spacing=0.15,
    )
    fig.add_trace(
        go.Bar(x=sub["branch"], y=sub["placement_percentage"], name="Placement %"),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Bar(x=sub["branch"], y=sub["avg_package_LPA"], name="Avg LPA"),
        row=2,
        col=1,
    )
    fig.update_layout(
        title=f"Branch Comparison ({year_val})",
        height=500,
        showlegend=False,
    )
    fig.update_xaxes(title_text="Branch", row=2, col=1)
    fig.update_yaxes(title_text="%", row=1, col=1)
    fig.update_yaxes(title_text="LPA", row=2, col=1)
    return fig


def build_internship_conversion_chart(df):
    """Internship conversion rate (%) by branch over years. Returns None if df empty."""
    if df is None or df.empty or "internship_conversion_rate_percent" not in df.columns:
        return None
    fig = px.line(
        df,
        x="year",
        y="internship_conversion_rate_percent",
        color="branch",
        markers=True,
        title="Internship Conversion Rate (%) by Branch",
    )
    fig.update_layout(
        xaxis_title="Year",
        yaxis_title="Conversion %",
        legend_title="Branch",
        hovermode="x unified",
    )
    return fig


def build_top_companies_chart(df, year_val):
    """Top recruiters by number of hires for a given year (across branches). Returns None if no data."""
    if df is None or df.empty:
        return None
    sub = df[df["year"] == year_val]
    if sub.empty:
        return None
    company_counts = {}
    for _, row in sub.iterrows():
        for i in range(1, 4):
            c = row.get(f"top_company_{i}")
            s = row.get(f"top_company_{i}_students", 0)
            if pd.notna(c) and c:
                company_counts[c] = company_counts.get(c, 0) + (s if pd.notna(s) else 0)
    if not company_counts:
        return None
    sorted_items = sorted(company_counts.items(), key=lambda x: -x[1])[:10]
    companies = [x[0] for x in sorted_items]
    counts = [x[1] for x in sorted_items]
    fig = go.Figure(go.Bar(x=counts, y=companies, orientation="h"))
    fig.update_layout(
        title=f"Top Recruiters by Hires ({year_val})",
        xaxis_title="Number of Students",
        yaxis_title="Company",
        height=400,
        yaxis=dict(autorange="reversed"),
    )
    return fig


def build_top_roles_chart(df, year_val):
    """Top job roles for a given year (how many branches list each role). Returns None if no data."""
    if df is None or df.empty:
        return None
    sub = df[df["year"] == year_val]
    if sub.empty:
        return None
    role_counts = {}
    for _, row in sub.iterrows():
        for i in range(1, 4):
            r = row.get(f"top_job_role_{i}")
            if pd.notna(r) and r:
                role_counts[r] = role_counts.get(r, 0) + 1
    if not role_counts:
        return None
    sorted_items = sorted(role_counts.items(), key=lambda x: -x[1])[:10]
    roles = [x[0] for x in sorted_items]
    counts = [x[1] for x in sorted_items]
    fig = go.Figure(go.Bar(x=counts, y=roles, orientation="h"))
    fig.update_layout(
        title=f"Top Job Roles ({year_val})",
        xaxis_title="Branches Offering Role",
        yaxis_title="Role",
        height=400,
        yaxis=dict(autorange="reversed"),
    )
    return fig


def get_available_years(df):
    """Return sorted list of years present in the data."""
    if df is None or df.empty or "year" not in df.columns:
        return []
    return sorted(df["year"].astype(int).unique().tolist())


def get_available_branches(df):
    """Return sorted list of branch names (for filters)."""
    if df is None or df.empty or "branch" not in df.columns:
        return []
    return sorted(df["branch"].unique().tolist())
