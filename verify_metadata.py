from server.app.db.base import engine, Base
# from server.app.db.models import Video, AnalysisResult # Not importing models

print(f"Tables in metadata before create_all: {Base.metadata.tables.keys()}")
Base.metadata.create_all(bind=engine)
from sqlalchemy import inspect
inspector = inspect(engine)
print(f"Tables in DB: {inspector.get_table_names()}")
