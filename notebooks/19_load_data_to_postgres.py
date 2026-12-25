
from sqlalchemy import create_engine, text

# PostgreSQL connection details
DB_USER = "postgres"
DB_PASSWORD = "saba2002"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "aqi360_db"

# Create database connection

DATABASE_URL = (
    f"postgresql+pg8000://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
engine = create_engine(DATABASE_URL)

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version();"))
        print("Connected successfully!")
        print(result.fetchone()[0])

except Exception as e:
    print("Connection failed:", e)

finally:
    engine.dispose()
