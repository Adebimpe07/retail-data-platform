import pandas as pd
from sqlalchemy import text


def extract_table(connection, table, watermark=None):
    # no watermark = read every row
    # watermark    = read only rows changed since the last run
    if watermark is None:
        query = text(f"SELECT * FROM shop.{table}")
        params = {}
    else:
        query = text(f"SELECT * FROM shop.{table} WHERE updated_at >= :watermark")
        params = {"watermark": watermark}

    # gives the rows back 10,000 at a time instead of all at once
    return pd.read_sql(query, connection, params=params, chunksize=10000)