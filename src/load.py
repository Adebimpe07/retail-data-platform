
import pandas as pd
from sqlalchemy import text
from logger import log


def setup_watermarks(engine):
    # a small table that remembers how far each table has been loaded
    with engine.begin() as connection:
        connection.execute(text("CREATE SCHEMA IF NOT EXISTS etl"))
        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS etl.watermarks (
                table_name      TEXT PRIMARY KEY,
                last_updated_at TIMESTAMPTZ,
                last_run_at     TIMESTAMPTZ
            )
        """))


def get_watermark(engine, table_name):
    with engine.connect() as connection:
        return connection.execute(
            text("SELECT last_updated_at FROM etl.watermarks WHERE table_name = :t"),
            {"t": table_name},
        ).scalar()


def load_full(chunks, engine, table_name):
    total = 0

    with engine.begin() as connection:
        # empty the table once, then add every chunk
        connection.execute(text(f"TRUNCATE TABLE staging.{table_name}"))

        for chunk in chunks:
            chunk.to_sql(table_name, connection, schema="staging",
                         if_exists="append", index=False)
            total += len(chunk)

    log.info(f"Full load: {total} records into staging.{table_name}")


def load_incremental(chunks, engine, table_name, primary_key):
    total = 0
    newest = None
    now = pd.Timestamp.now(tz="UTC")

    with engine.begin() as connection:
        for chunk in chunks:
            # 1. delete the old version of these rows (if we have them)
            keys = chunk[primary_key].tolist()
            connection.execute(
                text(f"DELETE FROM staging.{table_name} WHERE {primary_key} = ANY(:keys)"),
                {"keys": keys},
            )

            # 2. insert the new version
            chunk.to_sql(table_name, connection, schema="staging",
                         if_exists="append", index=False)
            total += len(chunk)

            # 3. remember the newest updated_at
            #    (ignore future dates: some source rows have them)
            updated = pd.to_datetime(chunk["updated_at"], utc=True)
            chunk_newest = updated[updated <= now].max()
            if pd.notna(chunk_newest) and (newest is None or chunk_newest > newest):
                newest = chunk_newest

        # 4. save the watermark in the SAME transaction:
        #    if the load fails, the watermark doesn't move
        if newest is not None:
            connection.execute(
                text("""
                    INSERT INTO etl.watermarks (table_name, last_updated_at, last_run_at)
                    VALUES (:t, :wm, now())
                    ON CONFLICT (table_name)
                    DO UPDATE SET last_updated_at = :wm, last_run_at = now()
                """),
                {"t": table_name, "wm": newest.to_pydatetime()},
            )

    log.info(f"Incremental load: {total} new/changed records into staging.{table_name}")