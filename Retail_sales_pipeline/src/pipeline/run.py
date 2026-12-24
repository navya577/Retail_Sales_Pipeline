
from src.pipeline.logging import setup_logging
from src.pipeline.load_raw import load_raw_data
from src.pipeline.transform import transform_data

def main():
    logger = setup_logging()

    try:
        logger.info("Pipeline started")
        logger.info("Loading raw data")
        load_raw_data()
        logger.info("Transforming data")
        transform_data()
        logger.info("Pipeline completed successfully")
    except Exception:
        logger.exception("Pipeline failed")
        raise
if __name__ == "__main__":
    main()
