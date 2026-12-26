import streamlit as st
from usp.ui.target_page import render_target_page
from usp.ui.assessment_page import render_assessment_page
from usp.ui.dashboard_page import render_dashboard_page
from usp.ui.findings_page import render_findings_page
from usp.ui.log_analysis_page import render_log_analysis_page
from usp.ui.website_security_page import render_website_security_page
# =====================================================
# 1. APPLICATION CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Unified Security Platform",
    page_icon="🛡️",
    layout="wide"
)


# =====================================================
# 2. SIDEBAR NAVIGATION
# =====================================================

st.sidebar.title("🛡️ USP")
st.sidebar.caption("Unified Security Platform")
st.sidebar.divider()

selected_page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Log Analysis",
        "Findings",
        "Assessments",
        "Website Security",
        "Reports",
        "Settings"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Version 0.1.0")
st.sidebar.caption("Development Build")


# =====================================================
# 3. DASHBOARD PAGE
# =====================================================

if selected_page == "Dashboard":

    render_dashboard_page()

    # ------------------------------
    # Security Overview
    # ------------------------------

    st.subheader("Security Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        label="Total Assessments",
        value="0"
    )

    col2.metric(
        label="Open Findings",
        value="0"
    )

    col3.metric(
        label="Critical Findings",
        value="0"
    )

    col4.metric(
        label="Registered Targets",
        value="0"
    )

    st.caption(
        "These values will be populated from the SQLite database "
        "when the database and assessment modules are implemented."
    )

    st.divider()

    # ------------------------------
    # Security Findings Overview
    # ------------------------------

    st.subheader("Findings by Severity")

    severity_col1, severity_col2, severity_col3, severity_col4, severity_col5 = st.columns(5)

    severity_col1.metric("Critical", "0")
    severity_col2.metric("High", "0")
    severity_col3.metric("Medium", "0")
    severity_col4.metric("Low", "0")
    severity_col5.metric("Informational", "0")

    st.info(
        "No security findings are available yet. "
        "Severity statistics will appear after security analysis "
        "functionality is implemented."
    )

    st.divider()

    # ------------------------------
    # Assessment Modules
    # ------------------------------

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

    # ------------------------------
    # Recent Assessment Activity
    # ------------------------------

    st.subheader("Recent Assessment Activity")

    st.info(
    "No assessment history is available yet. "
    "Assessment records will appear here after database integration."
)

    st.divider()

    # ------------------------------
    # Development Status
    # ------------------------------

    st.subheader("USP Development Status")

    st.info(
        "USP is currently under development. "
        "The initial version focuses on application foundations, "
        "security log analysis, findings management, "
        "and database integration."
    )


# =====================================================
# 4. LOG ANALYSIS PAGE
# =====================================================

elif selected_page == "Log Analysis":

    render_log_analysis_page()
#------------------------------------------------
# 5. WEBSITE SECURITY PAGE
#-------------------------------------------------

elif selected_page == "Website Security":

    render_website_security_page()

# =====================================================
# 5. FINDINGS PAGE
# =====================================================

elif selected_page == "Findings":

    render_findings_page()

# =====================================================
# 6. ASSESSMENTS PAGE
# =====================================================

elif selected_page == "Assessments":

    targets_tab, assessment_tab = st.tabs(
        ["Target Management", "Assessment History"]
    )

    with targets_tab:
        render_target_page()

    with assessment_tab:
        render_assessment_page()


# =====================================================
# 7. REPORTS PAGE
# =====================================================

elif selected_page == "Reports":

    st.title("📊 Security Reports")

    st.write(
        "View and export security assessment reports."
    )

    st.info(
        "Report generation will be implemented in Phase 11."
    )


# =====================================================
# 8. SETTINGS PAGE
# =====================================================

elif selected_page == "Settings":

    st.title("⚙️ Application Settings")

    st.write(
        "USP application information and configuration."
    )

    st.subheader("Application Information")

    st.write("Application: Unified Security Platform")
    st.write("Version: 0.1.0")
    st.write("Framework: Streamlit")
    st.write("Database: SQLite")
    st.write("Architecture: Modular Monolith")

    st.success(
        "USP application interface is running."
    )
