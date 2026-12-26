# USP Security and Safety Principles

## 1. Purpose

USP is an educational security assessment platform. All assessments must remain within authorised boundaries.

## 2. Authorised Assessments

- Only assess systems with proper authorisation.
- Use local OWASP Juice Shop for website security practice.
- Do not scan random public websites.
- Confirm target details before assessment.

## 3. Cloud Security

- Begin with read-only cloud permissions.
- Do not automatically change cloud configurations.
- Never place cloud credentials in source code.
- Protect configuration and secret files.

## 4. Input Validation

- Validate uploaded files and target identifiers.
- Reject unsupported formats and invalid inputs.
- Handle malformed data without crashing.
- Avoid unsafe execution of user-supplied input.

## 5. AI Safety

- Do not allow unrestricted AI-generated commands.
- Restrict AI tools to explicitly approved operations.
- Validate structured AI responses.
- Require human approval for sensitive actions.
- Distinguish AI explanations from verified scanner evidence.

## 6. Database Safety

- Use parameterised SQL queries.
- Enforce database relationships.
- Store only necessary evidence.
- Do not store credentials or secrets.

## 7. Auditability

Assessment activities and sensitive operations should be recorded where appropriate.

## 8. Failure Handling

A failed scan must be recorded without unnecessarily destroying previously stored results.

## 9. Security Review

Security and safety requirements must be considered during implementation and testing, not added only at the end.

## 10. Current Status

These principles define the intended security boundaries. Their enforcement will be implemented and tested throughout development.
