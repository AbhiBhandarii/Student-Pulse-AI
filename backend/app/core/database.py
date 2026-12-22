from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings

connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def ensure_schema_columns():
    """Safely adds newly introduced columns to existing tables without losing data."""
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())

    is_sqlite = settings.DATABASE_URL.startswith("sqlite")
    bool_default_true = "1" if is_sqlite else "TRUE"
    bool_default_false = "0" if is_sqlite else "FALSE"

    migrations = {
        "student_profiles": [
            ("college_id", "VARCHAR(120) DEFAULT ''"),
            ("college_country", "VARCHAR(100) DEFAULT ''"),
            ("college_website", "VARCHAR(255) DEFAULT ''"),
            ("department", "VARCHAR(120) DEFAULT ''"),
            ("masters_degree", "VARCHAR(150) DEFAULT ''"),
            ("cgpa", "VARCHAR(30) DEFAULT ''"),
            ("experience_json", "TEXT DEFAULT '[]'"),
            ("achievements", "TEXT DEFAULT ''"),
            ("linkedin_url", "VARCHAR(255) DEFAULT ''"),
            ("github_profile", "VARCHAR(255) DEFAULT ''"),
        ],
        "student_skills": [
            ("is_shareable", f"BOOLEAN DEFAULT {bool_default_true}"),
            ("learning_note", "TEXT DEFAULT ''"),
            ("mastery_verified", f"BOOLEAN DEFAULT {bool_default_false}"),
        ],
        "projects": [
            ("primary_language", "VARCHAR(80) DEFAULT ''"),
        ],
        "resources": [
            ("instructor", "VARCHAR(120) DEFAULT ''"),
            ("language", "VARCHAR(50) DEFAULT 'English'"),
            ("is_youtube", f"BOOLEAN DEFAULT {bool_default_false}"),
        ],
    }

    with engine.begin() as conn:
        for table_name, columns in migrations.items():
            if table_name not in existing_tables:
                continue
            existing_cols = {c["name"] for c in inspector.get_columns(table_name)}
            for col_name, col_def in columns:
                if col_name not in existing_cols:
                    conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_def}"))
