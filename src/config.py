from dotenv import load_dotenv
from sqlalchemy.engine import URL
import os

load_dotenv(override=True)

# table name -> its primary key
TABLES = {
    "categories": "category_id",
    "products": "product_id",
    "customers": "customer_id",
    "addresses": "address_id",
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id",
}

# small tables: reload everything each run
# every other table: incremental (only rows changed since the last run)
FULL_LOAD_TABLES = ["categories", "products"]


def get_config():
    config = {
        # source (Supabase)
        "SOURCE_DB_HOST": os.getenv("SOURCE_DB_HOST"),
        "SOURCE_DB_PORT": os.getenv("SOURCE_DB_PORT", "5432"),
        "SOURCE_DB_NAME": os.getenv("SOURCE_DB_NAME"),
        "SOURCE_DB_USER": os.getenv("SOURCE_DB_USER"),
        "SOURCE_DB_PASSWORD": os.getenv("SOURCE_DB_PASSWORD"),

        # warehouse (PostgreSQL)
        "WAREHOUSE_DB_HOST": os.getenv("WAREHOUSE_DB_HOST"),
        "WAREHOUSE_DB_PORT": os.getenv("WAREHOUSE_DB_PORT", "5432"),
        "WAREHOUSE_DB_NAME": os.getenv("WAREHOUSE_DB_NAME"),
        "WAREHOUSE_DB_USER": os.getenv("WAREHOUSE_DB_USER"),
        "WAREHOUSE_DB_PASSWORD": os.getenv("WAREHOUSE_DB_PASSWORD"),
    }

    # find every setting that is empty
    missing = []
    for name, value in config.items():
        if not value:
            missing.append(name)

    if missing:
        raise ValueError("Missing in .env: " + ", ".join(missing))

    return config


def build_url(config, prefix):
    # prefix is "SOURCE" or "WAREHOUSE"
    return URL.create(
        drivername="postgresql+psycopg2",
        username=config[f"{prefix}_DB_USER"],
        password=config[f"{prefix}_DB_PASSWORD"],
        host=config[f"{prefix}_DB_HOST"],
        port=int(config[f"{prefix}_DB_PORT"]),
        database=config[f"{prefix}_DB_NAME"],
    )


if __name__ == "__main__":
    cfg = get_config()
    print("Config loaded OK")
    print("Source host:", cfg["SOURCE_DB_HOST"])
    print("Warehouse database:", cfg["WAREHOUSE_DB_NAME"])