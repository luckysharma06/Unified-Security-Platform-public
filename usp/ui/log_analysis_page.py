
from pathlib import Path
import tempfile

import streamlit as st

from usp.database.operations import get_all_targets
from usp.modules.log_analysis.analysis_service import run_log_analysis


def render_log_analysis_page():

    st.title("📄 Security Log Analysis")

    st.write(
        "Upload authentication logs and analyse them "
        "for suspicious security activities."
    )

    st.divider()

    # ==========================================
    # 1. LOAD AUTHORIZED LOG SOURCES
    # ==========================================

    try:
        all_targets = get_all_targets()

        authorized_targets = [
            target
            for target in all_targets
            if target["target_type"] == "log_source"
            and target["authorization_status"] == "authorized"
        ]

    except Exception as error:
        st.error(f"Could not load registered targets: {error}")
        return

    if not authorized_targets:
        st.warning(
            "No authorized log sources are registered. "
            "Register and authorize a log source before analysis."
        )
        return

    # ==========================================
    # 2. ANALYSIS CONFIGURATION
    # ==========================================

    st.subheader("Analysis Configuration")

    with st.form("log_analysis_form"):

        target_ids = [
            target["target_id"]
            for target in authorized_targets
        ]

        selected_target_id = st.selectbox(
            "Select authorized log source",
            options=target_ids,
            format_func=lambda target_id: next(
                f"{target['name']} (ID: {target['target_id']})"
                for target in authorized_targets
                if target["target_id"] == target_id
            )
        )

        uploaded_file = st.file_uploader(
            "Upload authentication log CSV",
            type=["csv"]
        )

        threshold = st.number_input(
            "Failed login threshold",
            min_value=2,
            max_value=50,
            value=5,
            step=1,
            help="Number of failed login attempts required to trigger detection."
        )

        window_minutes = st.number_input(
            "Detection time window (minutes)",
            min_value=1,
            max_value=60,
            value=5,
            step=1
        )

        submitted = st.form_submit_button(
            "Run Security Analysis",
            type="primary"
        )

    # ==========================================
    # 3. PROCESS UPLOADED FILE
    # ==========================================

    if submitted:

        if uploaded_file is None:
            st.error("Please upload a CSV file first.")
            return

        # Limit uploaded file size to 10 MB
        if uploaded_file.size > 10 * 1024 * 1024:
            st.error("File size exceeds the 10 MB limit.")
            return

        temporary_path = None

        try:

            # Save uploaded content temporarily
            with tempfile.NamedTemporaryFile(
                mode="wb",
                suffix=".csv",
                prefix="usp_log_",
                delete=False
            ) as temporary_file:

                temporary_file.write(uploaded_file.getbuffer())
                temporary_path = Path(temporary_file.name)

            # ==================================
            # 4. CALL BACKEND ANALYSIS SERVICE
            # ==================================

            with st.spinner("Analysing security logs..."):

                result = run_log_analysis(
                    file_path=temporary_path,
                    target_id=selected_target_id,
                    threshold=int(threshold),
                    window_minutes=int(window_minutes)
                )

            st.success("Log analysis completed successfully!")

            # ==================================
            # 5. DISPLAY ANALYSIS SUMMARY
            # ==================================

            st.subheader("Analysis Summary")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Total Records",
                result["total_records"]
            )

            col2.metric(
                "Valid Records",
                result["valid_records"]
            )

            col3.metric(
                "Invalid Records",
                result["invalid_records"]
            )

            col4.metric(
                "Findings Detected",
                result["findings_detected"]
            )

            st.info(
                f"Assessment ID: {result['assessment_id']} | "
                f"Findings saved: {result['findings_saved']}"
            )

            # ==================================
            # 6. DISPLAY DETECTED FINDINGS
            # ==================================

            st.subheader("Detected Security Findings")

            if result["findings"]:

                st.dataframe(
                    [
                        {
                            "Rule ID": finding["external_id"],
                            "Title": finding["title"],
                            "Severity": finding["severity"],
                            "Affected Asset": finding["affected_asset"],
                            "Description": finding["description"]
                        }
                        for finding in result["findings"]
                    ],
                    hide_index=True,
                    use_container_width=True
                )

                # Show detailed evidence
                for index, finding in enumerate(
                    result["findings"],
                    start=1
                ):

                    with st.expander(
                        f"Finding {index}: {finding['title']}"
                    ):

                        st.write("**Evidence:**")
                        st.write(finding["evidence"])

                        st.write("**Recommendation:**")
                        st.write(finding["recommendation"])

            else:
                st.info(
                    "No suspicious activity was detected "
                    "in the uploaded logs."
                )

            # ==================================
            # 7. DISPLAY VALIDATION ERRORS
            # ==================================

            if result["validation_errors"]:

                st.subheader("Log Validation Issues")

                st.warning(
                    f"{len(result['validation_errors'])} "
                    "validation issue(s) were found."
                )

                st.write(result["validation_errors"])

        except Exception as error:

            st.error(f"Analysis failed: {error}")

        finally:

            # Remove temporary uploaded file
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
