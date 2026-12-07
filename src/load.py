import pandas as pd
from sqlalchemy import text

def load_table(df, engine, table_name):
    if df.empty:
        print(f"No data to load for {table_name}")
        return

    with engine.begin() as connection:
        # CHANGED: empty the table instead of dropping it
        connection.execute(text(f"TRUNCATE TABLE staging.{table_name}"))

        df.to_sql(
            name=table_name,
            con=connection,
            schema="staging",
            if_exists="append",      # CHANGED: was "replace"
            index=False
        )

    print(f"Loaded {len(df)} records into staging.{table_name}")