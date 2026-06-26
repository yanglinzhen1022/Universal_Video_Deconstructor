import pytest
from sqlalchemy import inspect
from server.app.db.base import SessionLocal, engine, Base
from server.app.db.models import Video, AnalysisResult

def test_db_setup():
    # Verify that we can create a session
    db = SessionLocal()
    assert db is not None
    db.close()

def test_tables_created():
    # Ensure tables are created for the test
    Base.metadata.create_all(bind=engine)
    
    # Verify that tables exist in the database
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    assert "videos" in tables
    assert "analysis_results" in tables

def test_models_importable():
    # Verify models can be imported and have correct attributes
    video = Video(title="Test Video", platform="douyin")
    assert video.title == "Test Video"
    assert video.platform == "douyin"

    result = AnalysisResult(content='{"result": "success"}')
    assert result.content == '{"result": "success"}'
