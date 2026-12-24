
import pandas as pd
from sqlalchemy import text
from src.pipeline.config import RAW_DATA_FILE
from src.pipeline.database import engine, create_database, create_tables
def load_raw_data():
    if not RAW_DATA_FILE.exists():
        raise FileNotFoundError("Raw CSV file not found!")
    create_database()
    create_tables()
    with engine.begin() as connection:
        connection.execute(text("DELETE FROM stg_retail_raw"))

    chunks = pd.read_csv( RAW_DATA_FILE,chunksize=10000, dtype=str)

    total_rows = 0
    for chunk in chunks:
        start_id = total_rows + 1
        end_id = total_rows + len(chunk) + 1
        chunk.insert(0,"source_row_id", range(start_id, end_id))

        if total_rows == 0:
            chunk.to_sql(
                "stg_retail_raw",
                con=engine,
                if_exists="append",
                index=False
            )
        else:
            chunk.to_sql(
                "stg_retail_raw",
                con=engine,
                if_exists="append",
                index=False
            )
        total_rows += len(chunk)
        print("Rows uploaded:", total_rows)

    print("Raw data uploaded successfully!")
    print("Total rows:", total_rows)

if __name__ == "__main__":
    load_raw_data()
