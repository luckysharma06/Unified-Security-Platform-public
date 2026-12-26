# USP System Architecture

## 1. Architecture Overview

USP follows a modular monolith architecture. Its components are organised into separate Python packages but operate as one application.

## 2. Architecture Layers

1. **User Interface:** Streamlit pages and user interactions.
2. **Application Core:** Coordinates application operations and validates requests.
3. **Security Modules:** Log analysis, website, cloud, and software security.
4. **Processing Layer:** Normalises findings and validates assessment results.
5. **Database Layer:** Stores targets, assessments, and findings using SQLite.
6. **AI Layer:** Provides explanations and controlled investigation in later phases.
7. **Reporting Layer:** Generates reports from stored assessment data.

## 3. Main Data Flow

User input -> Application -> Security Module -> Result Processing -> Database -> Dashboard or Reports.

AI explanations will be treated separately from verified scanner evidence.

## 4. Common Finding Structure

Each finding is designed to contain:

- Finding ID
- Source
- Affected asset
- Title
- Severity
- Description
- Evidence
- Recommendation
- Status
- Detection and record timestamps

## 5. Technology Stack

Python, Streamlit, SQLite, OWASP ZAP, OWASP Juice Shop, Prowler, Trivy, Ollama, Qwen, Git, GitHub, and Docker.

## 6. Architectural Principles

- Modular organisation.
- Clear separation of responsibilities.
- Centralised finding storage.
- Input validation.
- Controlled integration of external tools.
- Human approval for sensitive operations.
- Maintainability and future extensibility.

## 7. Initial Implementation

V1 will implement the Streamlit interface, basic log analysis, finding processing, and SQLite storage.

The remaining integrations are planned features, not implemented components.

## 8. Architecture Status

This document describes the planned architecture. It will be updated when the actual implementation introduces changes.
