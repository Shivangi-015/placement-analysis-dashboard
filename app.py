"""
College Placement Analytics Dashboard — Streamlit UI.
Orchestrates layout, filters, and calls into utils (data, PDF) and analytics (charts, metrics).
"""
import streamlit as st
from utils import CSV_PATH, load_data, build_pdf_document
import analytics


@st.cache_data
def _cached_load_data(path):
    """Thin wrapper so we can use Streamlit cache for data load."""
    return load_data(path)


def _apply_filters(df, year, branch):
    """Return subset of df for selected year and branch ('All' = no branch filter)."""
    out = df[df["year"] == year]
    if branch != "All":
        out = out[out["branch"] == branch]
    return out


def _render_chart_or_empty(fig, empty_message="No data for the selected filters."):
    """Show a Plotly chart or a short message if the figure is None or empty."""
    if fig is None:
        st.info(empty_message)
        return
    # Plotly's empty Figure has no data
    if hasattr(fig, "data") and len(fig.data) == 0:
        st.info(empty_message)
        return
    st.plotly_chart(fig, use_container_width=True)


def main():
    st.set_page_config(
        page_title="Placement Analytics",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("College Placement Analytics Dashboard")
    st.markdown(
        "Track placement rates, salary trends, top recruiters, and internship conversions by branch and year."
    )
    st.markdown("---")

    # Load data (cached)
    df = _cached_load_data(CSV_PATH)
    if df is None:
        st.error(
            f"**Data not found.** Add **{CSV_PATH}** in the same folder as this app and ensure it has the expected columns."
        )
        st.stop()

    # Filters in sidebar
    st.sidebar.header("Filters")
    years = analytics.get_available_years(df)
    branches = ["All"] + analytics.get_available_branches(df)
    if not years:
        st.sidebar.warning("No years in data.")
        st.warning("Data has no year column or is empty. Cannot continue.")
        st.stop()
    year_selected = st.sidebar.selectbox(
        "Year",
        years,
        index=len(years) - 1,
        help="Select the year for year-specific charts and metrics.",
    )
    branch_selected = st.sidebar.selectbox(
        "Branch",
        branches,
        help="Filter metrics by branch. 'All' shows combined data.",
    )

    # Filtered view for KPIs; fallback to full data if filter yields nothing
    view_df = _apply_filters(df, year_selected, branch_selected)
    filters_empty = view_df.empty
    if filters_empty:
        st.warning(
            "No rows match the selected filters. Showing **overall** metrics and charts for all data."
        )
        view_df = df.copy()
    else:
        view_df = view_df.copy()

    full_df = df.copy()

    # ——— Key metrics ———
    st.subheader("Overview")
    kpis = analytics.compute_kpis(view_df)
    filter_label = " (all data)" if filters_empty or branch_selected == "All" else f" — {branch_selected}"
    st.caption(f"Metrics for selected year and branch{filter_label}.")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Placed", kpis["total_placed"])
    with col2:
        st.metric("Avg Placement %", f"{kpis['avg_placement_pct']}%")
    with col3:
        st.metric("Avg Package (LPA)", kpis["avg_package_lpa"])
    with col4:
        st.metric("Highest Package (LPA)", kpis["highest_package_lpa"])

    st.markdown("---")

    # ——— Trends (always use full dataset for consistency) ———
    st.subheader("Trends Over Time")
    st.caption(
        "These charts use **all** data so you can compare branches and see year-on-year patterns."
    )

    with st.expander("Placement % by branch", expanded=True):
        st.caption("Higher lines mean better placement rates for that branch.")
        _render_chart_or_empty(
            analytics.build_placement_pct_chart(full_df),
            empty_message="No placement data available.",
        )

    with st.expander("Salary trends (median & average LPA)", expanded=True):
        st.caption("Solid lines = median package; dotted lines = average package. LPA = Lakhs per annum.")
        _render_chart_or_empty(
            analytics.build_salary_trends_chart(full_df),
            empty_message="No salary data available.",
        )

    with st.expander("Internship conversion rate", expanded=True):
        st.caption("Share of interns who received a full-time offer from the same company.")
        _render_chart_or_empty(
            analytics.build_internship_conversion_chart(full_df),
            empty_message="No internship conversion data available.",
        )

    st.markdown("---")

    # ——— Year-specific comparison ———
    st.subheader("Year-specific comparison")
    st.caption(
        f"Charts below are for **{year_selected}**. Change the year in the sidebar to update them."
    )

    with st.expander("Branch comparison (placement % and avg package)", expanded=True):
        st.caption("Compare placement rate and average salary across branches for the selected year.")
        _render_chart_or_empty(
            analytics.build_branch_comparison_chart(full_df, year_selected),
            empty_message=f"No data for {year_selected}. Select another year.",
        )

    with st.expander("Top recruiters by hires", expanded=True):
        st.caption("Companies that hired the most students in the selected year (across branches).")
        _render_chart_or_empty(
            analytics.build_top_companies_chart(full_df, year_selected),
            empty_message=f"No recruiter data for {year_selected}.",
        )

    with st.expander("Top job roles", expanded=True):
        st.caption("Most common roles offered; count = number of branches that list this role.")
        _render_chart_or_empty(
            analytics.build_top_roles_chart(full_df, year_selected),
            empty_message=f"No role data for {year_selected}.",
        )

    st.markdown("---")

    # ——— Export PDF ———
    st.subheader("Export report")
    st.caption("Generate a PDF with all charts. Choose the year used for year-specific charts in the report.")
    if "pdf_bytes" not in st.session_state:
        st.session_state["pdf_bytes"] = None

    pdf_year = st.selectbox(
        "Year for PDF (year-specific charts)",
        years,
        index=len(years) - 1,
        key="pdf_year",
    )
    if st.button("Generate PDF Report"):
        with st.spinner("Generating PDF..."):
            try:
                charts_info = [
                    ("Placement % by Branch Over Years", analytics.build_placement_pct_chart(full_df)),
                    ("Salary Trends (Median & Avg LPA) by Branch", analytics.build_salary_trends_chart(full_df)),
                    ("Branch Comparison", analytics.build_branch_comparison_chart(full_df, pdf_year)),
                    ("Internship Conversion Rate by Branch", analytics.build_internship_conversion_chart(full_df)),
                    ("Top Recruiters by Hires", analytics.build_top_companies_chart(full_df, pdf_year)),
                    ("Top Job Roles", analytics.build_top_roles_chart(full_df, pdf_year)),
                ]
                st.session_state["pdf_bytes"] = build_pdf_document(charts_info)
                st.success("PDF ready. Use the button below to download.")
            except Exception as e:
                st.error(f"PDF generation failed: {e}")
                st.session_state["pdf_bytes"] = None

    if st.session_state["pdf_bytes"] is not None:
        st.download_button(
            label="Download PDF",
            data=st.session_state["pdf_bytes"],
            file_name="placement_analytics_report.pdf",
            mime="application/pdf",
            key="pdf_download",
        )


if __name__ == "__main__":
    main()
