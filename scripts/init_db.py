from sqlalchemy import text
from src.persistence.database import engine, Base
from src.models.database_models import Document, ProcessingTask, TextSegment

def init_database():
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
    
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully")

if __name__ == "__main__":
    init_database()