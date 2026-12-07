from dotenv import load_dotenv
import os

load_dotenv(override=True)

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


if __name__ == "__main__":
    cfg = get_config()
    print("Config loaded OK")
    print("Source host:", cfg["SOURCE_DB_HOST"])
    print("Warehouse database:", cfg["WAREHOUSE_DB_NAME"])