
import sqlite3
import streamlit as st

from usp.database.dashboard_operations import (
    get_dashboard_summary,
    get_findings_by_severity,
    get_recent_assessments
)


def render_dashboard_page():

    st.title("🛡️ Security Operations Dashboard")

    st.caption(
        "Live overview of security assessments and findings."
    )

    st.divider()

    # ==========================================
    # 1. LOAD DATABASE INFORMATION
    # ==========================================

    try:

        summary = get_dashboard_summary()

        severity_counts = get_findings_by_severity()

        recent_assessments = get_recent_assessments(limit=5)

    except sqlite3.Error as error:

        st.error(f"Unable to load dashboard data: {error}")

        return

    # ==========================================
    # 2. SECURITY OVERVIEW
    # ==========================================

    st.subheader("Security Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Registered Targets",
        summary["total_targets"]
    )

    col2.metric(
        "Total Assessments",
        summary["total_assessments"]
    )

    col3.metric(
        "Open Findings",
        summary["open_findings"]
    )

    col4.metric(
        "Critical Findings",
        summary["critical_findings"]
    )

    st.caption("Statistics retrieved directly from SQLite.")

    st.divider()

    # ==========================================
    # 3. FINDINGS BY SEVERITY
    # ==========================================

    st.subheader("Findings by Severity")

    severity_order = [
        "Critical",
        "High",
        "Medium",
        "Low",
        "Informational"
    ]

    severity_columns = st.columns(5)

    for column, severity in zip(
        severity_columns,
        severity_order
    ):

        column.metric(
            severity,
            severity_counts.get(severity, 0)
        )

    if not severity_counts:

        st.info(
            "No security findings have been recorded yet."
        )

    st.divider()

    # ==========================================
    # 4. SECURITY ASSESSMENT MODULES
    # ==========================================

    st.subheader("Security Assessment Modules")

    module_col1, module_col2 = st.columns(2)

    with module_col1:

        st.markdown("### 📄 Log Analysis")

        st.write(
            "Analyse security logs and identify suspicious activities."
        )

        st.caption("Status: Planned")

        st.markdown("### 🌐 Website Security")

        st.write(
            "Assess authorised websites using OWASP ZAP."
        )

        st.caption("Status: Planned")

    with module_col2:

        st.markdown("### ☁️ Cloud Security")

        st.write(
            "Assess cloud environments using Prowler."
        )

        st.caption("Status: Planned")

        st.markdown("### 📦 Software Security")

        st.write(
            "Identify software and container vulnerabilities using Trivy."
        )

        st.caption("Status: Planned")

    st.divider()

    # ==========================================
    # 5. RECENT ASSESSMENT ACTIVITY
    # ==========================================

    st.subheader("Recent Assessment Activity")

    if not recent_assessments:

        st.info("No assessment history is available yet.")

    else:

        for assessment in recent_assessments:

            title = (
                f"Assessment #{assessment['assessment_id']} | "
                f"{assessment['target_name']} | "
                f"{assessment['status'].title()}"
            )

            with st.expander(title):

                st.write(
                    f"**Assessment Type:** "
                    f"{assessment['assessment_type'].replace('_', ' ').title()}"
                )

                st.write(
                    f"**Target:** {assessment['target_name']}"
                )

                st.write(
                    f"**Status:** {assessment['status'].title()}"
                )

                st.write(
                    f"**Tool:** "
                    f"{assessment['tool_name'] or 'Not specified'}"
                )

                st.caption(
                    f"Created: {assessment['created_at']}"
                )

    st.divider()

    # ==========================================
    # 6. DEVELOPMENT STATUS
    # ==========================================

    st.subheader("USP Development Status")

    st.info(
        "The initial database foundation is implemented. "
        "Security scanning and automated analysis capabilities "
        "will be introduced in subsequent development phases."
    )
