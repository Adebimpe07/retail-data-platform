
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from load import load_table
import pandas as pd
import os

load_dotenv()

# Source connection
source_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("SOURCE_DB_USER"),
    password=os.getenv("SOURCE_DB_PASSWORD"),
    host=os.getenv("SOURCE_DB_HOST"),
    port=int(os.getenv("SOURCE_DB_PORT")),
    database=os.getenv("SOURCE_DB_NAME")
)

source_engine = create_engine(source_url)

# Warehouse connection
warehouse_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("WAREHOUSE_DB_USER"),
    password=os.getenv("WAREHOUSE_DB_PASSWORD"),
    host=os.getenv("WAREHOUSE_DB_HOST"),
    port=int(os.getenv("WAREHOUSE_DB_PORT")),
    database=os.getenv("WAREHOUSE_DB_NAME")
)

warehouse_engine = create_engine(warehouse_url)

# Extract categories from Supabase
query = """
SELECT *
FROM shop.categories
"""

df = pd.read_sql(text(query), source_engine)

print(f"Extracted {len(df)} categories")

# Load into local warehouse
load_table(df, warehouse_engine, "categories")

source_engine.dispose()
warehouse_engine.dispose()
