from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
import pandas as pd
import os

load_dotenv()

#connection_url = URL.create(
#    drivername="postgresql+psycopg2",
#    username=os.getenv("WAREHOUSE_DB_USER"),
#    password=os.getenv("WAREHOUSE_DB_PASSWORD"),
#    host=os.getenv("WAREHOUSE_DB_HOST"),
#    port=int(os.getenv("WAREHOUSE_DB_PORT")),
#    database=os.getenv("WAREHOUSE_DB_NAME")
#)



connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("SOURCE_DB_USER"),
    password=os.getenv("SOURCE_DB_PASSWORD"),
    host=os.getenv("SOURCE_DB_HOST"),
    port=int(os.getenv("SOURCE_DB_PORT")),
    database=os.getenv("SOURCE_DB_NAME")
)


engine = create_engine(connection_url)

query = """
SELECT *
FROM shop.customers
LIMIT 5
"""


df = pd.read_sql(query, engine)

print(df.head())
print(df.dtypes)
#with engine.connect() as connection:
    #print("Connected to PostgreSQL successfully")
    #print ("Connected to SupaBase successfully")