# USP Technical Decisions

## 1. Modular Monolith

**Decision:** Use a modular monolith architecture.

**Reason:** It keeps deployment and development manageable while maintaining separation between application components.

## 2. Python

**Decision:** Use Python as the primary programming language.

**Reason:** Python supports application development and integration with the selected security tools.

## 3. Streamlit

**Decision:** Use Streamlit for the initial user interface.

**Reason:** It allows rapid development of a functional Python-based dashboard.

## 4. SQLite

**Decision:** Use SQLite for the initial database.

**Reason:** It is lightweight, local, relational, and suitable for the initial single-user application.

## 5. Local Development

**Decision:** Develop initially on Windows 11 using a Python virtual environment.

**Reason:** It isolates project dependencies from the global Python installation.

## 6. Security Tool Selection

- OWASP ZAP: Website security assessment.
- OWASP Juice Shop: Local vulnerable practice environment.
- Prowler: Cloud security assessment.
- Trivy: Software and container vulnerability assessment.

## 7. AI Integration

**Decision:** Consider Ollama with Qwen during the AI development phase.

**Reason:** Local model execution supports experimentation without sending assessment data to an external AI service by default.

Model selection will depend on available machine resources.

## 8. Security Boundaries

**Decision:** Use authorised targets, read-only initial cloud access, restricted AI operations, and human approval for sensitive actions.

**Reason:** The platform must remain controlled and safe.

## 9. Decision Review

Technical decisions may change when implementation or testing reveals a better approach. Changes must be documented with their reasons.
