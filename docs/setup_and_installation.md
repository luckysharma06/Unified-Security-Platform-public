# USP Setup and Installation

## 1. Development Environment

Current development environment:

- Operating system: Windows 11.
- Python: 3.14.7.
- Git: 2.56.1.windows.1.
- VS Code: 1.148.0.
- Streamlit: 1.67.0.
- Database: SQLite.

## 2. Project Setup

Open the project folder in VS Code and open a PowerShell terminal.

Create a virtual environment:

`py -m venv .venv`

Activate it:

`.\.venv\Scripts\Activate.ps1`

Install dependencies:

`python -m pip install -r requirements.txt`

## 3. Verify Dependencies

Check Python:

`python --version`

Check Streamlit:

`python -c "import streamlit; print(streamlit.__version__)"`

Check SQLite:

`python -c "import sqlite3; print(sqlite3.sqlite_version)"`

## 4. Running Streamlit

Use Python module execution rather than the standalone Streamlit executable:

`python -m streamlit --version`

The actual application run command will be documented after the application entry point is created in Phase 2.

## 5. Version Control

The project uses Git with the `main` branch.

The `.gitignore` file excludes the virtual environment, Python cache files, local database files, and secret configuration files.

## 6. Installation Notes

Install project dependencies inside the virtual environment.

Do not place credentials or secrets in source code or commit them to Git.

## 7. Current Status

The development environment and initial dependency installation have been completed. Git commit verification and GitHub setup remain outstanding.
