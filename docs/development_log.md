# USP Development Log

## Project Progress

### Phase 0: Planning and Design

**Status: Complete**

Completed planning activities:

- Problem statement and objectives.
- Project scope.
- Functional and non-functional requirements.
- Technology stack selection.
- Architecture design.
- Application workflow design.
- Database schema design.
- Security and safety planning.
- Documentation structure.
- Phase 0 review.

### Phase 1: Project Setup

**Status: In progress**

Completed or performed:

- Verified Python, Git, and VS Code installations.
- Created the USP project folder.
- Created and activated the Python virtual environment.
- Installed Streamlit.
- Verified SQLite availability.
- Configured VS Code interpreter settings.
- Initialised Git on the main branch.
- Prepared `.gitignore`.
- Created the project folder structure.
- Created Python package marker files.
- Created the initial README and project documentation.

Outstanding verification:

- Confirm the initial Git commit.
- Complete environment verification.
- Create and connect the GitHub repository.

### Phase 2: Application Foundation

**Status: Not started**

Planned:

- Create application entry point.
- Build Streamlit application foundation.
- Implement navigation.
- Create the initial dashboard layout.
- Test application startup and navigation.

### Phase 3: Database Implementation

**Status: Complete**

### What was implemented

- Created a reusable SQLite connection module.
- Implemented three relational database tables:
  - targets
  - assessments
  - findings
- Added primary keys, foreign keys, and database constraints.
- Implemented target CRUD operations.
- Implemented assessment creation, retrieval, and status updates.
- Implemented finding creation, retrieval, and status updates.
- Built target registration and assessment management interfaces.
- Built the findings management interface.
- Connected dashboard statistics to actual SQLite records.
- Implemented authorization restrictions for assessment registration.

### Testing

- 30 automated tests passed.
- Complete database workflow integration test passed.
- Live Streamlit interface verification passed.
- Verified data persistence after browser refresh.
- Verified unauthorized target assessment restrictions.

### What this phase fixed

USP can now permanently store and retrieve targets, assessments, and findings instead of displaying placeholder information.

### Concepts learned

- SQLite connections
- SQL tables and constraints
- Primary and foreign keys
- CRUD operations
- SQL JOIN, COUNT and GROUP BY
- Python modules and imports
- Streamlit forms and interfaces
- Unit and integration testing

### Result

The initial database foundation is complete.

The next development phase will focus on analysing security logs and detecting suspicious activities.
