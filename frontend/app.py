import streamlit as st
import requests
import pandas as pd
import os

# =========================================================
# CONFIGURATION
# =========================================================

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="Data Quality Engine",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# CSS
# =========================================================

st.markdown(
    """
    <style>

    .stApp {
        background-color: #f7f8fa;
        color: #1f2937;
    }

    .main {
        background-color: #f7f8fa;
        color: #1f2937;
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e5e7eb;
    }

    [data-testid="stSidebar"] * {
        color: #1f2937 !important;
    }

    .page-title {
        font-size: 30px;
        font-weight: 600;
        color: #1f2937 !important;
        margin-bottom: 5px;
    }

    .page-subtitle {
        font-size: 15px;
        color: #6b7280 !important;
        margin-bottom: 28px;
    }

    .section-title {
        font-size: 20px;
        font-weight: 600;
        color: #1f2937 !important;
        margin-top: 25px;
        margin-bottom: 12px;
    }

    .score-card {
        background-color: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 25px;
        text-align: center;
    }

    .score-number {
        font-size: 42px;
        font-weight: 600;
        color: #2563eb !important;
    }

    .score-label {
        font-size: 13px;
        color: #6b7280 !important;
    }

    .metric-card {
        background-color: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 18px;
        min-height: 100px;
    }

    .metric-label {
        font-size: 13px;
        color: #6b7280 !important;
    }

    .metric-number {
        font-size: 26px;
        font-weight: 600;
        color: #111827 !important;
        margin-top: 5px;
    }

    .warning-status {
        display: inline-block;
        background-color: #fff7ed;
        color: #c2410c !important;
        border: 1px solid #fed7aa;
        padding: 6px 12px;
        border-radius: 5px;
        font-size: 13px;
        font-weight: 500;
    }

    .ready-status {
        display: inline-block;
        background-color: #ecfdf5;
        color: #047857 !important;
        border: 1px solid #a7f3d0;
        padding: 6px 12px;
        border-radius: 5px;
        font-size: 13px;
        font-weight: 500;
    }

    .footer {
        text-align: center;
        color: #9ca3af !important;
        font-size: 12px;
        margin-top: 40px;
        padding-top: 20px;
        border-top: 1px solid #e5e7eb;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def metric_card(label, value):

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-number">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_status(status):

    if status == "READY":

        st.markdown(
            f'<span class="ready-status">{status}</span>',
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            f'<span class="warning-status">{status}</span>',
            unsafe_allow_html=True
        )


def get_runs():

    try:

        response = requests.get(
            f"{API_URL}/runs",
            timeout=10
        )

        if response.status_code == 200:
            return response.json()

    except requests.exceptions.RequestException:
        pass

    return None


def get_run(run_id):

    try:

        response = requests.get(
            f"{API_URL}/runs/{run_id}",
            timeout=10
        )

        if response.status_code == 200:
            return response.json()

    except requests.exceptions.RequestException:
        pass

    return None


def get_run_issues(run_id):

    try:

        response = requests.get(
            f"{API_URL}/runs/{run_id}/issues",
            timeout=10
        )

        if response.status_code == 200:
            return response.json()

    except requests.exceptions.RequestException:
        pass

    return None


def download_file(run_id, file_type):

    try:

        response = requests.get(
            f"{API_URL}/runs/{run_id}/download/{file_type}",
            timeout=20
        )

        if response.status_code == 200:
            return response.content

    except requests.exceptions.RequestException:
        pass

    return None


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown(
        """
        <h2 style="margin-bottom:5px;">
            Analysis
        </h2>

        <p style="color:#6b7280;">
            Upload a CSV dataset and run the quality checks.
        </p>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Dataset")

    uploaded_file = st.file_uploader(
        "Choose CSV file",
        type=["csv"]
    )

    analyze_button = st.button(
        "Analyze Dataset",
        use_container_width=True
    )

    st.divider()

    st.markdown("### System")

    st.caption("Backend: FastAPI")
    st.caption("Processing: Pandas + Scikit-learn")
    st.caption("Storage: SQLite")


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="page-title">Data Quality Engine</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="page-subtitle">'
    'Upload a dataset to validate, clean and assess its quality.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# CHECK BACKEND
# =========================================================

try:

    health_response = requests.get(
        API_URL,
        timeout=3
    )

    backend_running = health_response.status_code == 200

except requests.exceptions.RequestException:

    backend_running = False


if not backend_running:

    st.warning("Backend is not running.")

    st.code(
        "uvicorn src.api:app --reload",
        language="bash"
    )

    st.stop()


# =========================================================
# ANALYZE DATASET
# =========================================================

if analyze_button:

    if uploaded_file is None:

        st.warning(
            "Please choose a CSV file first."
        )

    else:

        with st.spinner("Analyzing dataset..."):

            try:

                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "text/csv"
                    )
                }

                response = requests.post(
                    f"{API_URL}/analyze",
                    files=files,
                    timeout=120
                )

                if response.status_code == 200:

                    st.session_state["result"] = response.json()

                    st.success(
                        "Dataset analysis completed."
                    )

                else:

                    st.error(
                        f"Analysis failed: {response.text}"
                    )

            except requests.exceptions.RequestException as error:

                st.error(
                    f"Could not connect to backend: {error}"
                )


# =========================================================
# CURRENT ANALYSIS RESULT
# =========================================================

if "result" in st.session_state:

    result = st.session_state["result"]

    run_id = result["run_id"]
    filename = result["filename"]

    quality = result["quality"]
    metrics = result["metrics"]
    rows = result["rows"]
    issues = result["issues"]


    # -----------------------------------------------------
    # RESULT HEADER
    # -----------------------------------------------------

    st.markdown(
        '<div class="section-title">Analysis Result</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns([1, 2, 2])

    with col1:

        with st.container(border=True):

            st.metric(
                label="Readiness Score / 100",
                value=f'{quality["readiness_score"]:.2f}'
            )

    with col2:

        st.markdown("**File**")
        st.write(filename)

        st.markdown("**Run ID**")
        st.write(run_id)

    with col3:

        st.markdown("**Status**")
        show_status(quality["status"])


    # -----------------------------------------------------
    # DATASET OVERVIEW
    # -----------------------------------------------------

    st.markdown(
        '<div class="section-title">Dataset Overview</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "Total Rows",
            metrics["total_rows"]
        )

    with c2:
        metric_card(
            "Columns",
            metrics["total_columns"]
        )

    with c3:
        metric_card(
            "Cleaned Rows",
            metrics["cleaned_rows"]
        )

    with c4:
        metric_card(
            "Rejected Rows",
            metrics["rejected_rows"]
        )


    # -----------------------------------------------------
    # QUALITY CHECKS
    # -----------------------------------------------------

    st.markdown(
        '<div class="section-title">Quality Checks</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "Missing Cells",
            metrics["missing_cells"]
        )

    with c2:
        metric_card(
            "Duplicate Rows",
            metrics["duplicate_rows"]
        )

    with c3:
        total_issues = (
            metrics["high_issues"]
            + metrics["critical_issues"]
            + metrics["medium_issues"]
            + metrics["low_issues"]
        )

        metric_card(
            "Validation Issues",
            total_issues
        )

    with c4:
        metric_card(
            "Outliers",
            metrics["statistical_outliers"]
        )


    # -----------------------------------------------------
    # ISSUE SUMMARY
    # -----------------------------------------------------

    st.markdown(
        '<div class="section-title">Issue Summary</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "Critical",
            metrics["critical_issues"]
        )

    with c2:
        metric_card(
            "High",
            metrics["high_issues"]
        )

    with c3:
        metric_card(
            "Medium",
            metrics["medium_issues"]
        )

    with c4:
        metric_card(
            "Low",
            metrics["low_issues"]
        )


    # -----------------------------------------------------
    # DETECTED ISSUES
    # -----------------------------------------------------

    st.markdown(
        '<div class="section-title">Detected Issues</div>',
        unsafe_allow_html=True
    )

    if issues:

        issue_df = pd.DataFrame(issues)

        st.dataframe(
            issue_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success(
            "No data quality issues were detected."
        )


    # -----------------------------------------------------
    # ROW CLASSIFICATION
    # -----------------------------------------------------

    st.markdown(
        '<div class="section-title">Row Classification</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "Cleaned",
            rows["cleaned"]
        )

    with c2:
        st.metric(
            "Review",
            rows["review"]
        )

    with c3:
        st.metric(
            "Rejected",
            rows["rejected"]
        )


    # -----------------------------------------------------
    # OUTPUT FILES
    # -----------------------------------------------------

    st.markdown(
        '<div class="section-title">Output Files</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        data = download_file(
            run_id,
            "cleaned"
        )

        if data:

            st.download_button(
                "Download Cleaned Data",
                data=data,
                file_name="cleaned_data.csv",
                mime="text/csv",
                use_container_width=True
            )

    with c2:

        data = download_file(
            run_id,
            "review"
        )

        if data:

            st.download_button(
                "Download Review Data",
                data=data,
                file_name="review_data.csv",
                mime="text/csv",
                use_container_width=True
            )

    with c3:

        data = download_file(
            run_id,
            "rejected"
        )

        if data:

            st.download_button(
                "Download Rejected Data",
                data=data,
                file_name="rejected_data.csv",
                mime="text/csv",
                use_container_width=True
            )


    c1, c2, c3 = st.columns(3)

    with c1:

        data = download_file(
            run_id,
            "issues"
        )

        if data:

            st.download_button(
                "Download Issue Report",
                data=data,
                file_name="issue_report.csv",
                mime="text/csv",
                use_container_width=True
            )

    with c2:

        data = download_file(
            run_id,
            "log"
        )

        if data:

            st.download_button(
                "Download Transformation Log",
                data=data,
                file_name="transformation_log.csv",
                mime="text/csv",
                use_container_width=True
            )

    with c3:

        data = download_file(
            run_id,
            "report"
        )

        if data:

            st.download_button(
                "Download Quality Report",
                data=data,
                file_name="quality_report.json",
                mime="application/json",
                use_container_width=True
            )


# =========================================================
# PREVIOUS RUNS
# =========================================================

st.markdown(
    '<div class="section-title">Previous Runs</div>',
    unsafe_allow_html=True
)

runs_data = get_runs()


if runs_data and runs_data.get("runs"):

    runs = runs_data["runs"]

    runs_df = pd.DataFrame(runs)

    display_columns = [
        "run_id",
        "run_date",
        "total_rows",
        "readiness_score",
        "status",
        "cleaned_rows",
        "review_rows",
        "rejected_rows",
        "statistical_outliers"
    ]

    available_columns = [
        column
        for column in display_columns
        if column in runs_df.columns
    ]

    st.dataframe(
        runs_df[available_columns],
        use_container_width=True,
        hide_index=True
    )


    # -----------------------------------------------------
    # SELECT PREVIOUS RUN
    # -----------------------------------------------------

    run_ids = [
        run["run_id"]
        for run in runs
    ]

    selected_run = st.selectbox(
        "Select a run to view details",
        run_ids
    )


    if st.button(
        "View Selected Run",
        use_container_width=False
    ):

        selected_data = get_run(
            selected_run
        )

        selected_issues = get_run_issues(
            selected_run
        )


        if selected_data:

            st.session_state[
                "selected_run"
            ] = selected_data

            st.session_state[
                "selected_issues"
            ] = selected_issues


# =========================================================
# SELECTED RUN DETAILS
# =========================================================

if "selected_run" in st.session_state:

    selected = st.session_state[
        "selected_run"
    ]

    selected_issue_data = st.session_state.get(
        "selected_issues"
    )


    st.markdown(
        '<div class="section-title">Selected Run Details</div>',
        unsafe_allow_html=True
    )


    # -----------------------------------------------------
    # BASIC INFORMATION
    # -----------------------------------------------------

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        metric_card(
            "Run ID",
            selected["run_id"]
        )

    with c2:

        metric_card(
            "Rows",
            selected["total_rows"]
        )

    with c3:

        metric_card(
            "Readiness",
            selected["readiness_score"]
        )

    with c4:

        metric_card(
            "Outliers",
            selected["statistical_outliers"]
        )


    # -----------------------------------------------------
    # STATUS
    # -----------------------------------------------------

    st.markdown("**Status**")

    show_status(
        selected["status"]
    )


    # -----------------------------------------------------
    # SELECTED RUN METRICS
    # -----------------------------------------------------

    st.markdown(
        '<div class="section-title">Run Metrics</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        metric_card(
            "Missing Rate",
            f'{selected["missing_rate"] * 100:.2f}%'
        )

    with c2:

        metric_card(
            "Duplicate Rate",
            f'{selected["duplicate_rate"] * 100:.2f}%'
        )

    with c3:

        metric_card(
            "High Issues",
            selected["high_issues"]
        )

    with c4:

        metric_card(
            "Medium Issues",
            selected["medium_issues"]
        )


    # -----------------------------------------------------
    # ROW RESULTS
    # -----------------------------------------------------

    c1, c2, c3 = st.columns(3)

    with c1:

        st.metric(
            "Cleaned Rows",
            selected["cleaned_rows"]
        )

    with c2:

        st.metric(
            "Review Rows",
            selected["review_rows"]
        )

    with c3:

        st.metric(
            "Rejected Rows",
            selected["rejected_rows"]
        )


    # -----------------------------------------------------
    # PREVIOUS RUN ISSUES
    # -----------------------------------------------------

    st.markdown(
        '<div class="section-title">Issues in Selected Run</div>',
        unsafe_allow_html=True
    )

    if selected_issue_data:

        selected_issues_list = selected_issue_data.get(
            "issues",
            []
        )

        if selected_issues_list:

            selected_issue_df = pd.DataFrame(
                selected_issues_list
            )

            st.dataframe(
                selected_issue_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.success(
                "No issues recorded for this run."
            )


# =========================================================
# FOOTER
# =========================================================

st.markdown(
    """
    <div class="footer">
        Data Quality Engine · FastAPI · Pandas · Scikit-learn · SQLite
    </div>
    """,
    unsafe_allow_html=True
)