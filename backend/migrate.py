from sqlalchemy import text
from app.database import engine

with engine.connect() as conn:
    try:
        conn.execute(text("ALTER TABLE queries ADD COLUMN session_id VARCHAR NOT NULL DEFAULT 'default'"))
        conn.commit()
        print("Successfully added session_id column")
    except Exception as e:
        print("Error or already added:", e)
