
import sqlite3
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database file
DATABASE = BASE_DIR / "datashield.db"


def initialize_db():
    connection = sqlite3.connect(DATABASE)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_rows INTEGER,
            total_columns INTEGER,
            quality_score INTEGER,
            quality_rating TEXT,
            duplicates INTEGER,
            missing_values INTEGER,
            invalid_emails INTEGER,
            invalid_ages INTEGER
        )
    """)

    connection.commit()
    connection.close()


def save_analysis(data):
    connection = sqlite3.connect(DATABASE)

    connection.execute("""
        INSERT INTO analyses (
            filename,
            total_rows,
            total_columns,
            quality_score,
            quality_rating,
            duplicates,
            missing_values,
            invalid_emails,
            invalid_ages
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["filename"],
        data["total_rows"],
        data["total_columns"],
        data["quality_score"],
        data["quality_rating"],
        data["duplicates"],
        data["missing_values"],
        data["invalid_emails"],
        data["invalid_ages"]
    ))

    connection.commit()
    connection.close()


def get_history():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    cursor = connection.execute("""
        SELECT *
        FROM analyses
        ORDER BY upload_date DESC
    """)

    history = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return history


if __name__ == "__main__":
    initialize_db()
    print("Database location:", DATABASE)
    print("Saved records:", get_history())



 
def get_analysis_by_id(analysis_id):
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    cursor = connection.execute("""
        SELECT *
        FROM analyses
        WHERE id = ?
    """, (analysis_id,))

    analysis = cursor.fetchone()

    connection.close()

    return dict(analysis) if analysis else None



def get_dashboard_stats():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    cursor = connection.execute("""
        SELECT
            COUNT(*) AS total_datasets,
            AVG(quality_score) AS average_score,
            SUM(duplicates + missing_values + invalid_emails + invalid_ages) AS total_issues,
            MAX(quality_score) AS best_score
        FROM analyses
    """)

    stats = dict(cursor.fetchone())

    connection.close()

    # Handle an empty database
    if stats["total_datasets"] == 0:
        stats["average_score"] = 0
        stats["total_issues"] = 0
        stats["best_score"] = 0

    else:
        stats["average_score"] = round(stats["average_score"])
        stats["total_issues"] = stats["total_issues"] or 0
        stats["best_score"] = stats["best_score"] or 0

    return stats
