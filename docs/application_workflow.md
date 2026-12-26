# USP Application Workflow

## 1. Main Navigation

The planned application navigation includes:

1. Dashboard
2. Security Assessments
3. Findings Management
4. AI Investigation
5. Reports
6. Settings

## 2. Dashboard Workflow

The dashboard will display security statistics, finding severity, recent assessments, and important findings.

## 3. Log Analysis Workflow

1. User selects or imports a supported log file.
2. Application validates the input.
3. Log processor reads and processes entries.
4. Detection rules identify suspicious activities.
5. Results are converted into standardised findings.
6. Assessment and findings are stored in SQLite.
7. Dashboard displays the results.

## 4. Website Assessment Workflow

1. User registers an authorised website target.
2. Application validates the target and authorisation.
3. OWASP ZAP performs the configured assessment.
4. Results are collected and normalised.
5. Findings are stored and displayed.

Practice testing will use OWASP Juice Shop locally.

## 5. Cloud Assessment Workflow

1. User registers an authorised cloud target.
2. Access configuration is checked.
3. Prowler performs approved read-only checks.
4. Results are processed and stored.
5. Findings are displayed.

## 6. Software Security Workflow

1. User selects an authorised software project or container.
2. Trivy performs the configured scan.
3. Results are processed into common findings.
4. Findings are stored and displayed.

## 7. AI Investigation Workflow

1. User selects a finding or investigation.
2. Application supplies relevant evidence to the AI layer.
3. AI provides an explanation or proposed investigation.
4. Approved operations are restricted to defined tools.
5. Sensitive actions require human approval.
6. Investigation activities are recorded.

## 8. Reporting Workflow

Reports will be generated from stored assessments and findings. They will distinguish scanner evidence from AI-generated explanations.

## 9. Error Handling

- Invalid inputs must be rejected safely.
- Scanner failures must be recorded.
- Previous findings must not be unnecessarily lost when an assessment fails.
- Errors should be understandable and logged appropriately.

## 10. Current Status

These workflows describe planned behaviour. They will be updated as individual features are implemented and tested.
