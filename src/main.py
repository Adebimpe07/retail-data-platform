from sqlalchemy import create_engine, text
from config import get_config, build_url, TABLES
from load import load_table
import pandas as pd

config = get_config()

source_engine = create_engine(build_url(config, "SOURCE"))
warehouse_engine = create_engine(build_url(config, "WAREHOUSE"))

try:
    for table in TABLES:
        query = text(f"SELECT * FROM shop.{table}")
        df = pd.read_sql(query, source_engine)
        print(f"Extracted {len(df)} records from {table}")
        load_table(df, warehouse_engine, table)

    print("Pipeline completed successfully!")

finally:
    source_engine.dispose()
    warehouse_engine.dispose()