
import sqlite3

from pathlib import Path

from usp.database.connection import DATABASE_PATH, get_connection


def initialize_database(
    database_path: str | Path = DATABASE_PATH
) -> None:
    """
    Create the USP database tables if they do not already exist.
    """

    connection = get_connection(database_path)

    try:

        connection.executescript(

            """
            -- =========================================
            -- TABLE 1: TARGETS
            -- =========================================

            CREATE TABLE IF NOT EXISTS targets (

                target_id INTEGER PRIMARY KEY AUTOINCREMENT,

                name TEXT NOT NULL
                    CHECK (length(trim(name)) > 0),

                target_type TEXT NOT NULL
                    CHECK (
                        target_type IN (
                            'log_source',
                            'website',
                            'cloud_account',
                            'software_project'
                        )
                    ),

                identifier TEXT NOT NULL
                    CHECK (length(trim(identifier)) > 0),

                description TEXT,

                authorization_status TEXT NOT NULL
                    DEFAULT 'pending'
                    CHECK (
                        authorization_status IN (
                            'pending',
                            'authorized',
                            'not_authorized'
                        )
                    ),

                authorization_notes TEXT,

                created_at TEXT NOT NULL
                    DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),

                updated_at TEXT NOT NULL
                    DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
            );


            -- =========================================
            -- TABLE 2: ASSESSMENTS
            -- =========================================

            CREATE TABLE IF NOT EXISTS assessments (

                assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,

                target_id INTEGER NOT NULL,

                assessment_type TEXT NOT NULL,

                tool_name TEXT,

                status TEXT NOT NULL
                    DEFAULT 'queued'
                    CHECK (
                        status IN (
                            'queued',
                            'running',
                            'completed',
                            'failed',
                            'cancelled'
                        )
                    ),

                input_name TEXT,

                started_at TEXT,

                completed_at TEXT,

                summary TEXT,

                error_message TEXT,

                created_at TEXT NOT NULL
                    DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),

                FOREIGN KEY (target_id)
                    REFERENCES targets(target_id)
                    ON DELETE RESTRICT
            );


            -- =========================================
            -- TABLE 3: FINDINGS
            -- =========================================

            CREATE TABLE IF NOT EXISTS findings (

                finding_id INTEGER PRIMARY KEY AUTOINCREMENT,

                assessment_id INTEGER NOT NULL,

                source TEXT NOT NULL,

                external_id TEXT,

                affected_asset TEXT,

                title TEXT NOT NULL
                    CHECK (length(trim(title)) > 0),

                severity TEXT NOT NULL
                    CHECK (
                        severity IN (
                            'Critical',
                            'High',
                            'Medium',
                            'Low',
                            'Informational'
                        )
                    ),

                description TEXT,

                evidence TEXT,

                recommendation TEXT,

                status TEXT NOT NULL
                    DEFAULT 'Open'
                    CHECK (
                        status IN (
                            'Open',
                            'In Progress',
                            'Resolved',
                            'False Positive',
                            'Accepted Risk'
                        )
                    ),

                detected_at TEXT,

                created_at TEXT NOT NULL
                    DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),

                updated_at TEXT NOT NULL
                    DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),

                FOREIGN KEY (assessment_id)
                    REFERENCES assessments(assessment_id)
                    ON DELETE RESTRICT
            );


            -- =========================================
            -- DATABASE INDEXES
            -- =========================================

            CREATE INDEX IF NOT EXISTS idx_assessments_target
                ON assessments(target_id);

            CREATE INDEX IF NOT EXISTS idx_assessments_status
                ON assessments(status);

            CREATE INDEX IF NOT EXISTS idx_findings_assessment
                ON findings(assessment_id);

            CREATE INDEX IF NOT EXISTS idx_findings_severity
                ON findings(severity);

            CREATE INDEX IF NOT EXISTS idx_findings_status
                ON findings(status);

            """
        )

        connection.commit()

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()
