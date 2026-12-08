from config import get_config, TABLES, FULL_LOAD_TABLES
from db import get_engine, connect_with_retry
from extract import extract_table
from load import setup_watermarks, get_watermark, load_full, load_incremental
from logger import log

log.info("===== Pipeline started =====")

config = get_config()

source_engine = get_engine(config, "SOURCE")
warehouse_engine = get_engine(config, "WAREHOUSE")

try:
    connect_with_retry(warehouse_engine, "warehouse")
    connect_with_retry(source_engine, "source")
    setup_watermarks(warehouse_engine)

    for table, primary_key in TABLES.items():

        if table in FULL_LOAD_TABLES:
            watermark = None
        else:
            watermark = get_watermark(warehouse_engine, table)

        log.info(f"{table}: reading rows changed since {watermark}" if watermark
                 else f"{table}: reading all rows")

        # stream_results: the database sends the rows in pieces
        with source_engine.connect().execution_options(stream_results=True) as conn:
            chunks = extract_table(conn, table, watermark)

            if table in FULL_LOAD_TABLES:
                load_full(chunks, warehouse_engine, table)
            else:
                load_incremental(chunks, warehouse_engine, table, primary_key)

    log.info("===== Pipeline completed successfully =====")

except Exception:
    log.exception("===== Pipeline FAILED =====")
    raise

finally:
    source_engine.dispose()
    warehouse_engine.dispose()