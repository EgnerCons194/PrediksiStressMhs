import os
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import declarative_base, sessionmaker

# Sesuaikan user/password/host bila perlu, atau set variabel lingkungan DATABASE_URL.
# PostgreSQL: postgresql+psycopg2://user:pass@localhost:5432/stres_mahasiswa
DATABASE_URL = os.getenv(
    "DATABASE_URL", "mysql+pymysql://root:@localhost:3306/stres_mahasiswa")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def reset_legacy_prediction_table(table):
    inspector = inspect(engine)
    if not inspector.has_table(table.name):
        return

    columns = {column["name"] for column in inspector.get_columns(table.name)}
    legacy_columns = {"jam_tidur", "jam_belajar", "tingkat_kecemasan"}
    if legacy_columns.issubset(columns) and "anxiety_level" not in columns:
        table.drop(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
