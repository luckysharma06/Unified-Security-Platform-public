
import sqlite3
import streamlit as st

from usp.database.operations import (
    create_target,
    get_all_targets
)


# Target types supported by USP
TARGET_TYPES = {
    "Log Source": "log_source",
    "Website": "website",
    "Cloud Account": "cloud_account",
    "Software Project": "software_project"
}


AUTHORIZATION_STATUSES = {
    "Pending": "pending",
    "Authorized": "authorized",
    "Not Authorized": "not_authorized"
}


def render_target_page():

    st.title("🛡️ Security Assessments")

    st.caption(
        "Register and manage targets for security assessments."
    )

    st.divider()

    # ==========================================
    # TARGET REGISTRATION FORM
    # ==========================================

    st.subheader("Register a New Target")

    with st.form("target_registration_form", clear_on_submit=True):

        name = st.text_input(
            "Target Name",
            placeholder="Example: Local Juice Shop"
        )

        target_type_label = st.selectbox(
            "Target Type",
            list(TARGET_TYPES.keys())
        )

        identifier = st.text_input(
            "Target Identifier",
            placeholder="Example: localhost:3000"
        )

        description = st.text_area(
            "Description",
            placeholder="Describe this target..."
        )

        authorization_label = st.selectbox(
            "Authorization Status",
            list(AUTHORIZATION_STATUSES.keys())
        )

        authorization_notes = st.text_area(
            "Authorization Notes",
            placeholder="Record ownership or permission details..."
        )

        authorization_confirmation = st.checkbox(
            "I confirm that I own this target or have explicit "
            "permission to assess it."
        )

        submitted = st.form_submit_button(
            "Register Target",
            use_container_width=True
        )

        if submitted:

            # Validate required information
            if not name.strip():
                st.error("Please enter a target name.")

            elif not identifier.strip():
                st.error("Please enter a target identifier.")

            else:

                authorization_status = AUTHORIZATION_STATUSES[
                    authorization_label
                ]

                # Require explicit confirmation for authorized status
                if (
                    authorization_status == "authorized"
                    and not authorization_confirmation
                ):
                    st.error(
                        "Please confirm ownership or explicit "
                        "authorization before marking this target "
                        "as authorized."
                    )

                else:

                    try:

                        target_id = create_target(
                            name=name.strip(),
                            target_type=TARGET_TYPES[target_type_label],
                            identifier=identifier.strip(),
                            description=description.strip() or None,
                            authorization_status=authorization_status,
                            authorization_notes=(
                                authorization_notes.strip() or None
                            )
                        )

                        st.success(
                            f"Target registered successfully! "
                            f"Target ID: {target_id}"
                        )

                    except sqlite3.Error as error:

                        st.error(
                            f"Database error while registering target: "
                            f"{error}"
                        )

    st.divider()

    # ==========================================
    # REGISTERED TARGETS
    # ==========================================

    st.subheader("Registered Targets")

    try:

        targets = get_all_targets()

        if not targets:

            st.info(
                "No targets registered yet. "
                "Use the form above to register your first target."
            )

        else:

            st.write(
                f"Total registered targets: {len(targets)}"
            )

            for target in targets:

                with st.expander(
                    f"#{target['target_id']} | "
                    f"{target['name']} | "
                    f"{target['authorization_status'].replace('_', ' ').title()}"
                ):

                    st.write(
                        f"**Target Type:** "
                        f"{target['target_type'].replace('_', ' ').title()}"
                    )

                    st.write(
                        f"**Identifier:** {target['identifier']}"
                    )

                    st.write(
                        f"**Description:** "
                        f"{target['description'] or 'Not provided'}"
                    )

                    st.write(
                        f"**Authorization:** "
                        f"{target['authorization_status'].replace('_', ' ').title()}"
                    )

                    st.write(
                        f"**Authorization Notes:** "
                        f"{target['authorization_notes'] or 'Not provided'}"
                    )

                    st.caption(
                        f"Created: {target['created_at']}"
                    )

    except sqlite3.Error as error:

        st.error(
            f"Unable to retrieve registered targets: {error}"
        )
