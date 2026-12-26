
import sqlite3
import streamlit as st

from usp.database.assessment_operations import (
    get_all_assessments
)

from usp.database.finding_operations import (
    create_finding,
    get_all_findings,
    update_finding_status,
    VALID_SEVERITIES,
    VALID_FINDING_STATUSES
)


# =================================================
# 1. FINDING REGISTRATION
# =================================================

def render_finding_registration():

    st.subheader("Register a Security Finding")

    try:
        assessments = get_all_assessments()

    except sqlite3.Error as error:
        st.error(f"Unable to load assessments: {error}")
        return

    if not assessments:
        st.info(
            "No assessments found. Create an assessment "
            "before registering a finding."
        )
        return

    # Prepare readable assessment options
    assessment_options = {}

    for assessment in assessments:

        label = (
            f"Assessment #{assessment['assessment_id']} | "
            f"{assessment['target_name']} | "
            f"{assessment['assessment_type'].replace('_', ' ').title()}"
        )

        assessment_options[label] = assessment

    with st.form("finding_registration_form", clear_on_submit=True):

        selected_label = st.selectbox(
            "Related Assessment",
            options=list(assessment_options.keys())
        )

        selected_assessment = assessment_options[selected_label]

        source = st.text_input(
            "Finding Source",
            value="Manual Entry",
            help="Example: Manual Entry, USP Log Analyzer, OWASP ZAP."
        )

        title = st.text_input(
            "Finding Title",
            placeholder="Example: Multiple Failed Login Attempts"
        )

        severity = st.selectbox(
            "Severity",
            options=sorted(
                VALID_SEVERITIES,
                key=lambda value: [
                    "Critical",
                    "High",
                    "Medium",
                    "Low",
                    "Informational"
                ].index(value)
            )
        )

        affected_asset = st.text_input(
            "Affected Asset",
            placeholder="Example: Local Test System"
        )

        description = st.text_area(
            "Description",
            placeholder="Explain the security issue..."
        )

        evidence = st.text_area(
            "Evidence",
            placeholder="Record the supporting evidence..."
        )

        recommendation = st.text_area(
            "Recommendation",
            placeholder="Describe the recommended corrective action..."
        )

        submitted = st.form_submit_button(
            "Save Finding",
            use_container_width=True
        )

        if submitted:

            if not source.strip():
                st.error("Finding source cannot be empty.")

            elif not title.strip():
                st.error("Finding title cannot be empty.")

            else:

                try:

                    finding_id = create_finding(
                        assessment_id=selected_assessment["assessment_id"],
                        source=source.strip(),
                        title=title.strip(),
                        severity=severity,
                        affected_asset=affected_asset.strip() or None,
                        description=description.strip() or None,
                        evidence=evidence.strip() or None,
                        recommendation=recommendation.strip() or None
                    )

                    st.success(
                        f"Finding saved successfully! "
                        f"Finding ID: {finding_id}"
                    )

                except (sqlite3.Error, ValueError) as error:

                    st.error(
                        f"Unable to save finding: {error}"
                    )


# =================================================
# 2. FINDING FILTERS AND HISTORY
# =================================================

def render_findings_history():

    st.subheader("Stored Security Findings")

    try:
        findings = get_all_findings()

    except sqlite3.Error as error:
        st.error(f"Unable to retrieve findings: {error}")
        return

    if not findings:
        st.info(
            "No security findings have been registered yet."
        )
        return

    # ---------------------------------------------
    # FINDING FILTERS
    # ---------------------------------------------

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:

        selected_severity = st.selectbox(
            "Filter by Severity",
            ["All"] + [
                "Critical",
                "High",
                "Medium",
                "Low",
                "Informational"
            ]
        )

    with filter_col2:

        selected_status = st.selectbox(
            "Filter by Status",
            ["All"] + sorted(VALID_FINDING_STATUSES)
        )

    # Apply selected filters
    filtered_findings = findings

    if selected_severity != "All":

        filtered_findings = [
            finding for finding in filtered_findings
            if finding["severity"] == selected_severity
        ]

    if selected_status != "All":

        filtered_findings = [
            finding for finding in filtered_findings
            if finding["status"] == selected_status
        ]

    st.caption(
        f"Showing {len(filtered_findings)} of {len(findings)} findings."
    )

    if not filtered_findings:

        st.info("No findings match the selected filters.")

        return

    # ---------------------------------------------
    # DISPLAY FINDINGS
    # ---------------------------------------------

    for finding in filtered_findings:

        title = (
            f"#{finding['finding_id']} | "
            f"{finding['severity']} | "
            f"{finding['title']}"
        )

        with st.expander(title):

            detail_col1, detail_col2 = st.columns(2)

            with detail_col1:

                st.write(
                    f"**Target:** {finding['target_name']}"
                )

                st.write(
                    f"**Assessment:** "
                    f"{finding['assessment_type'].replace('_', ' ').title()}"
                )

                st.write(
                    f"**Source:** {finding['source']}"
                )

                st.write(
                    f"**Affected Asset:** "
                    f"{finding['affected_asset'] or 'Not specified'}"
                )

            with detail_col2:

                st.write(
                    f"**Severity:** {finding['severity']}"
                )

                st.write(
                    f"**Status:** {finding['status']}"
                )

                st.write(
                    f"**Created:** {finding['created_at']}"
                )

                st.write(
                    f"**Detected:** "
                    f"{finding['detected_at'] or 'Not specified'}"
                )

            st.markdown("**Description**")

            st.write(
                finding["description"] or "No description provided."
            )

            st.markdown("**Evidence**")

            st.write(
                finding["evidence"] or "No evidence recorded."
            )

            st.markdown("**Recommendation**")

            st.write(
                finding["recommendation"] or "No recommendation provided."
            )

            st.divider()

            # -------------------------------------
            # UPDATE FINDING STATUS
            # -------------------------------------

            st.markdown("**Update Finding Status**")

            new_status = st.selectbox(
                "Select New Status",
                options=sorted(VALID_FINDING_STATUSES),
                index=sorted(VALID_FINDING_STATUSES).index(
                    finding["status"]
                ),
                key=f"finding_status_{finding['finding_id']}"
            )

            if st.button(
                "Update Status",
                key=f"update_finding_{finding['finding_id']}"
            ):

                try:

                    updated = update_finding_status(
                        finding_id=finding["finding_id"],
                        status=new_status
                    )

                    if updated:

                        st.success(
                            "Finding status updated successfully."
                        )

                    else:

                        st.error("Finding record was not found.")

                except (sqlite3.Error, ValueError) as error:

                    st.error(
                        f"Unable to update status: {error}"
                    )


# =================================================
# 3. MAIN FINDINGS PAGE
# =================================================

def render_findings_page():

    st.title("🔍 Security Findings Management")

    st.caption(
        "Register, review, filter, and manage security findings."
    )

    registration_tab, history_tab = st.tabs(
        [
            "Register Finding",
            "View Findings"
        ]
    )

    with registration_tab:
        render_finding_registration()

    with history_tab:
        render_findings_history()
