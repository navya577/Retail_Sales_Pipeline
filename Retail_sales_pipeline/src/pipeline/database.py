
from sqlalchemy import create_engine, text
from src.pipeline.config import ( DATABASE_URL, MYSQL_HOST, MYSQL_PORT,MYSQL_USER,MYSQL_PASSWORD,MYSQL_DATABASE,PROJECT_ROOT)


server_url = (f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
              f"@{MYSQL_HOST}:{MYSQL_PORT}/"
)

server_engine = create_engine(server_url)

def create_database():
    with server_engine.connect() as connection:
        connection.execute(text(f"CREATE DATABASE IF NOT EXISTS `{MYSQL_DATABASE}`"))
    print("Database is ready!")

engine = create_engine(DATABASE_URL)

def test_connection():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        print("MySQL connection successful!")
        return True
    except Exception as error:
        print("MySQL connection failed:", error)
        return False

def create_tables():
    sql_file = PROJECT_ROOT / "sql" / "create_tables.sql"

    with open(sql_file, "r") as file:
        sql = file.read()

    with engine.begin() as connection:
        for query in sql.split(";"):
            if query.strip():
                connection.exec_driver_sql(query)

    print("All tables are ready!")