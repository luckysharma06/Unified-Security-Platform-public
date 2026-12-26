# Problems and Solutions

This document records actual development issues and their resolutions.

## 1. Streamlit Executable Blocked

**Problem:** Running `streamlit --version` directly was blocked by Windows Application Control.

**Resolution:** Use Python module execution instead:

`python -m streamlit --version`

Do not disable Windows security controls to work around this restriction.

## 2. PowerShell Virtual Environment Activation

**Problem:** PowerShell initially restricted activation scripts.

**Resolution:** The process-scoped execution policy was set to RemoteSigned for the development terminal session.

Activation command:

`.\.venv\Scripts\Activate.ps1`

This was a process-level setting, not a machine-wide policy change.

## 3. Git Whitespace Warning

**Problem:** `git diff --cached --check` reported trailing whitespace in `.gitignore`.

**Resolution:** The trailing whitespace was corrected. A final clean check still needs confirmation.

## 4. Requirements Document Location

**Problem:** `project_requirements.md` was initially created in the project root.

**Resolution:** It was moved into the `docs` folder.

## 5. Future Issues

Record each new issue using:

- Date
- Problem
- Cause
- Solution
- Verification result
