
import sqlite3
import streamlit as st

from usp.database.operations import (
    get_all_targets,
    update_target
)

from usp.database.assessment_operations import (
    create_assessment,
    get_all_assessments
)


# =================================================
# 1. ASSESSMENT CONFIGURATION
# =================================================

ASSESSMENT_CONFIG = {
    "log_source": (
        "log_analysis",
        "USP Internal Log Analyzer (planned)"
    ),

    "website": (
        "website_security",
        "OWASP ZAP (planned)"
    ),

    "cloud_account": (
        "cloud_security",
        "Prowler (planned)"
    ),

    "software_project": (
        "software_security",
        "Trivy (planned)"
    )
}


# =================================================
# 2. ASSESSMENT REGISTRATION
# =================================================

def render_assessment_registration():

    st.subheader("Create Assessment Record")

    try:
        targets = get_all_targets()

    except sqlite3.Error as error:
        st.error(f"Unable to load targets: {error}")
        return

    if not targets:
        st.info(
            "No registered targets found. "
            "Register a target before creating an assessment."
        )
        return

    # Create readable options for the target selector
    target_options = {}

    for target in targets:

        label = (
            f"#{target['target_id']} | "
            f"{target['name']} | "
            f"{target['authorization_status'].replace('_', ' ').title()}"
        )

        target_options[label] = target

    selected_label = st.selectbox(
        "Select Target",
        options=list(target_options.keys())
    )

    selected_target = target_options[selected_label]

    target_type = selected_target["target_type"]

    assessment_type, tool_name = ASSESSMENT_CONFIG[target_type]

    st.caption(
        f"Assessment Type: {assessment_type.replace('_', ' ').title()}"
    )

    st.caption(f"Planned Tool: {tool_name}")

    # Block targets explicitly marked as not authorized
    is_not_authorized = (
        selected_target["authorization_status"] == "not_authorized"
    )

    if is_not_authorized:
        st.error(
            "This target is marked as not authorized. "
            "An assessment record cannot be created."
        )

    with st.form("create_assessment_form"):

        input_name = st.text_input(
            "Input Name (Optional)",
            placeholder="Example: authentication.log"
        )

        authorization_confirmation = False

        # Pending targets require an explicit confirmation
        if selected_target["authorization_status"] == "pending":

            st.warning(
                "This target has pending authorization status."
            )

            authorization_confirmation = st.checkbox(
                "I confirm that I own this target or have "
                "explicit permission to assess it."
            )

        submitted = st.form_submit_button(
            "Create Assessment Record",
            use_container_width=True,
            disabled=is_not_authorized
        )

        if submitted:

            try:

                # Update authorization only after explicit confirmation
                if selected_target["authorization_status"] == "pending":

                    if not authorization_confirmation:

                        st.error(
                            "Please confirm authorization before "
                            "creating the assessment."
                        )

                        return

                    previous_notes = (
                        selected_target["authorization_notes"] or ""
                    )

                    confirmation_note = (
                        "Authorization confirmed during "
                        "assessment registration."
                    )

                    updated_notes = "\n".join(
                        part for part in (
                            previous_notes,
                            confirmation_note
                        ) if part
                    )

                    updated = update_target(
                        target_id=selected_target["target_id"],
                        name=selected_target["name"],
                        target_type=selected_target["target_type"],
                        identifier=selected_target["identifier"],
                        description=selected_target["description"],
                        authorization_status="authorized",
                        authorization_notes=updated_notes
                    )

                    if not updated:
                        st.error(
                            "Unable to update target authorization."
                        )
                        return

                # Create a queued assessment record
                assessment_id = create_assessment(
                    target_id=selected_target["target_id"],
                    assessment_type=assessment_type,
                    tool_name=tool_name,
                    input_name=input_name.strip() or None
                )

                st.success(
                    f"Assessment record created successfully! "
                    f"Assessment ID: {assessment_id}"
                )

                st.info(
                    "The assessment is currently queued. "
                    "No security scanner has been executed."
                )

            except (sqlite3.Error, ValueError) as error:

                st.error(
                    f"Unable to create assessment: {error}"
                )


# =================================================
# 3. ASSESSMENT HISTORY
# =================================================

def render_assessment_history():

    st.subheader("Assessment History")

    try:

        assessments = get_all_assessments()
        targets = get_all_targets()

    except sqlite3.Error as error:

        st.error(f"Unable to retrieve assessment history: {error}")
        return

    if not assessments:

        st.info(
            "No assessment records available yet."
        )
        return

    # Build target filter options
    filter_options = {"All Targets": None}

    for target in targets:

        label = (
            f"#{target['target_id']} | {target['name']}"
        )

        filter_options[label] = target["target_id"]

    selected_filter = st.selectbox(
        "Filter History by Target",
        options=list(filter_options.keys())
    )

    selected_target_id = filter_options[selected_filter]

    # Filter assessments
    filtered_assessments = assessments

    if selected_target_id is not None:

        filtered_assessments = [
            assessment
            for assessment in assessments
            if assessment["target_id"] == selected_target_id
        ]

    st.write(
        f"Showing {len(filtered_assessments)} assessment record(s)."
    )

    # Display individual assessment records
    for assessment in filtered_assessments:

        title = (
            f"Assessment #{assessment['assessment_id']} | "
            f"{assessment['target_name']} | "
            f"{assessment['status'].title()}"
        )

        with st.expander(title):

            col1, col2 = st.columns(2)

            with col1:

                st.write(
                    f"**Assessment Type:** "
                    f"{assessment['assessment_type'].replace('_', ' ').title()}"
                )

                st.write(
                    f"**Target Type:** "
                    f"{assessment['target_type'].replace('_', ' ').title()}"
                )

                st.write(
                    f"**Tool:** "
                    f"{assessment['tool_name'] or 'Not specified'}"
                )

            with col2:

                st.write(
                    f"**Status:** {assessment['status'].title()}"
                )

                st.write(
                    f"**Input:** "
                    f"{assessment['input_name'] or 'Not specified'}"
                )

                st.write(
                    f"**Created:** {assessment['created_at']}"
                )

            st.write(
                f"**Summary:** "
                f"{assessment['summary'] or 'No summary available.'}"
            )

            if assessment["started_at"]:

                st.caption(
                    f"Started: {assessment['started_at']}"
                )

            if assessment["completed_at"]:

                st.caption(
                    f"Completed: {assessment['completed_at']}"
                )

            if assessment["error_message"]:

                st.error(
                    assessment["error_message"]
                )


# =================================================
# 4. MAIN ASSESSMENT PAGE
# =================================================

def render_assessment_page():

    st.title("🛡️ Security Assessment Management")

    st.caption(
        "Create assessment records and review assessment history."
    )

    registration_tab, history_tab = st.tabs(
        [
            "Create Assessment",
            "Assessment History"
        ]
    )

    with registration_tab:
        render_assessment_registration()

    with history_tab:
        render_assessment_history()
