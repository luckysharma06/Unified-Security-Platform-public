# Explaining the Unified Security Platform

## 1. Project Introduction

The Unified Security Platform (USP) is an educational cybersecurity project that brings different security assessment and investigation capabilities into one application.

## 2. Problem Being Addressed

Security tools often produce separate reports and findings. Reviewing these results independently can make it difficult to understand the overall security condition of an environment.

USP aims to organise findings from different security assessment sources in one place.

## 3. Proposed Solution

USP combines:

- Security log analysis.
- Website security assessment.
- Cloud security assessment.
- Software and container scanning.
- Centralised findings management.
- A unified dashboard.
- AI-assisted explanations and controlled investigation.
- Security reporting.

## 4. Technology Choices

Python provides the application logic.

Streamlit provides the user interface.

SQLite stores targets, assessments, and findings.

OWASP ZAP, Prowler, and Trivy provide security assessment capabilities in later phases.

Ollama and Qwen are planned for local AI-assisted analysis.

## 5. Architecture

USP uses a modular monolith. Each major capability has a separate module, but everything operates as one application.

## 6. Development Strategy

The project is being developed incrementally.

The first working version focuses on target registration, security log analysis, findings storage, assessment history, and a dashboard.

Additional assessment tools and AI features will be added in later phases.

## 7. Security Approach

The platform will only be used for authorised assessments.

Initial cloud checks will be read-only. AI operations will be restricted, and sensitive actions will require human approval.

## 8. Short Presentation Explanation

"My project is the Unified Security Platform, an educational cybersecurity application that aims to centralise security findings from different assessment tools. It combines log analysis, website security, cloud security, and software vulnerability scanning with a common findings database and dashboard. It will also include controlled AI-assisted explanations and investigation. I am developing it incrementally using Python, Streamlit, and SQLite, with security and authorisation boundaries built into the design."

## 9. Current Implementation Status

The project is currently in its setup and documentation stage. The application features described above are planned and will be implemented and tested in subsequent phases.
