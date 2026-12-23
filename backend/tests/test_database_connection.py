
from sqlalchemy import inspect, text

from app.database.session import engine, SessionLocal, initialize_database


def test_database_connection():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1")).scalar()

    assert result == 1


def test_database_session():
    db = SessionLocal()

    try:
        result = db.execute(text("SELECT 1")).scalar()
        assert result == 1
    finally:
        db.close()


def test_database_tables_created():
    initialize_database()

    inspector = inspect(engine)
    tables = inspector.get_table_names()

    expected_tables = {
        "raw_records",
        "cleaned_records",
        "entity_matches",
        "classification_results",
        "processing_logs",
    }

    assert expected_tables.issubset(set(tables))
