from dotenv import load_dotenv
import os


load_dotenv()

print("Host", os.getenv("WAREHOUSE_DB_HOST"))
print("Database", os.getenv("WAREHOUSE_DB_NAME"))
print("User", os.getenv("WAREHOUSE_DB_USER"))