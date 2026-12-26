# USP Database Design

## 1. Overview

USP will initially use SQLite as its relational database.

The database will store registered targets, assessment history, and security findings.

## 2. Planned Tables

### 2.1 targets

| Column | Purpose |
|---|---|
| target_id | Primary key |
| name | Target name |
| target_type | log_source, website, cloud_account, or software_project |
| identifier | Target identifier |
| description | Additional information |
| authorization_status | Authorisation status |
| authorization_notes | Authorisation details |
| created_at | Creation timestamp |
| updated_at | Last update timestamp |

### 2.2 assessments

| Column | Purpose |
|---|---|
| assessment_id | Primary key |
| target_id | Foreign key referencing targets |
| assessment_type | Type of assessment |
| tool_name | Tool used |
| status | queued, running, completed, failed, or cancelled |
| input_name | Input file or assessment identifier |
| started_at | Start timestamp |
| completed_at | Completion timestamp |
| summary | Assessment summary |
| error_message | Error details, if applicable |
| created_at | Record creation timestamp |

### 2.3 findings

| Column | Purpose |
|---|---|
| finding_id | Primary key |
| assessment_id | Foreign key referencing assessments |
| source | Finding source |
| external_id | Original tool finding identifier |
| affected_asset | Affected asset |
| title | Finding title |
| severity | Critical, High, Medium, Low, or Informational |
| description | Finding description |
| evidence | Supporting evidence |
| recommendation | Suggested remediation |
| status | Open, In Progress, Resolved, False Positive, or Accepted Risk |
| detected_at | Detection timestamp |
| created_at | Record creation timestamp |
| updated_at | Last update timestamp |

## 3. Relationships

- One target can have multiple assessments.
- One assessment can have multiple findings.
- Each assessment belongs to a target.
- Each finding belongs to an assessment.

## 4. Database Rules

- Use primary keys and foreign keys.
- Enable SQLite foreign key enforcement.
- Validate data before inserting records.
- Use parameterised SQL queries.
- Store only necessary evidence.
- Do not store passwords or API secrets.

## 5. Future Tables

Possible future tables include:

- audit_events
- ai_analyses
- investigation_runs

These are not part of the initial database implementation.

## 6. Current Status

The schema has been designed but has not yet been implemented. Database creation and testing belong to Phase 3.
