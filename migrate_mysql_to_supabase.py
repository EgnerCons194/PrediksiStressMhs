import os

from sqlalchemy import MetaData, Table, create_engine, func, inspect, select, text

from models import RiwayatPrediksi


SOURCE_URL = os.getenv("MYSQL_SOURCE_URL")
TARGET_URL = os.getenv("DATABASE_URL")
TABLE = RiwayatPrediksi.__table__
BATCH_SIZE = 500


def main():
    if not SOURCE_URL or not TARGET_URL:
        raise SystemExit(
            "Set MYSQL_SOURCE_URL (MySQL lama) dan DATABASE_URL (Supabase PostgreSQL)."
        )
    if not TARGET_URL.startswith("postgresql+psycopg://"):
        raise SystemExit(
            "DATABASE_URL harus memakai skema postgresql+psycopg://."
        )

    source_engine = create_engine(SOURCE_URL, pool_pre_ping=True)
    target_engine = create_engine(TARGET_URL, pool_pre_ping=True)
    try:
        TABLE.metadata.create_all(bind=target_engine)
        target_columns = [column.name for column in TABLE.columns]

        source_table = Table(
            TABLE.name, MetaData(), autoload_with=source_engine
        )
        missing_columns = sorted(set(target_columns) - set(source_table.c.keys()))
        if missing_columns:
            raise RuntimeError(
                "Tabel MySQL tidak sesuai dengan skema aplikasi; kolom yang "
                f"tidak ditemukan: {', '.join(missing_columns)}"
            )

        with source_engine.connect() as source, target_engine.begin() as target:
            actual_target_columns = {
                column["name"]
                for column in inspect(target_engine).get_columns(TABLE.name)
            }
            missing_target_columns = sorted(
                set(target_columns) - actual_target_columns
            )
            if missing_target_columns:
                raise RuntimeError(
                    "Skema tabel Supabase tidak sesuai; kolom yang tidak "
                    f"ditemukan: {', '.join(missing_target_columns)}"
                )

            existing_rows = target.execute(
                select(func.count()).select_from(TABLE)
            ).scalar_one()
            if existing_rows:
                raise RuntimeError(
                    "Tabel tujuan sudah berisi data. Migrasi dibatalkan agar "
                    "data Supabase tidak tertimpa."
                )

            query = select(*(source_table.c[name] for name in target_columns))
            result = source.execute(query)
            copied = 0
            while True:
                rows = result.fetchmany(BATCH_SIZE)
                if not rows:
                    break
                target.execute(
                    TABLE.insert(),
                    [dict(row._mapping) for row in rows],
                )
                copied += len(rows)

            target.execute(
                text(
                    "SELECT setval("
                    "pg_get_serial_sequence('riwayat_prediksi', 'id'), "
                    "COALESCE(MAX(id), 1), MAX(id) IS NOT NULL"
                    ") FROM riwayat_prediksi"
                )
            )

        print(f"Migrasi selesai: {copied} baris disalin ke Supabase.")
    finally:
        source_engine.dispose()
        target_engine.dispose()


if __name__ == "__main__":
    main()
