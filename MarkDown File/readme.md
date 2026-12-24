# Retail Sales Pipeline

## Project Overview

This project focuses on building an end-to-end data engineering pipeline using Python, Pandas, MySQL, and FastAPI.

The pipeline processes raw retail sales data, performs data cleaning and transformation, stores the processed data in a MySQL database, and exposes it through REST APIs.

## 1. Project Setup

### Python Version  #checking version will help us to see whether all requirements are satisfied or not
Python 3.12

### Virtual Environment  - 
 this is basically a separate place or an environment that  is created to isolate project dependencies and avoid conflicts between different Python projects. the libraries installed here in this environment will be only  used in this environment. then we have to activate the virtual environment using venv

'''
python -m venv venv
'''

### Activate Virtual Environment (Windows)

'''
venv\Scripts\activate.bat
'''

# importing libararies 



The following Python libraries are used in this project:

pandas: Data manipulation and cleaning.

numpy: Numerical operations.

openpyxl: Reading Excel workbooks.

sqlalchemy: Database connectivity.

mysql-connector-python: MySQL database driver.

fastapi: REST API development.

uvicorn: Running the FastAPI application.

pytest: Unit testing.




"""pip install pandas numpy openpyxl sqlalchemy mysql-connector-python fastapi uvicorn pytest"""


In the structure of pipeline , there is a config.py file which can be used for database connection using default connection 
the lines of the code to refer are as follows 

# MySQL database settings
'''MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3307"))
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "retail_sales")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "") '''


# cleaning file
we have made a test cleaning file because it is safer to check the code first on smaller chunk of data rather than whole data so that  actual data remains preserved. also, the error rectification becomes easier

After performing step i.e R1, R2,R3 etc. 
run test_cleaning.py under folder tests 
the result will look like this 

tests/test_cleaning.py::test_remove_duplicates PASSED

==================== 1 passed ====================


## 2. Transformation

After cleaning, all the functions are used in transform.py.

This file applies all the rules to the raw data and prepares the final data.

It also saves the data quality issues in MySQL.

## 3. Running the Pipeline

run.py is the main file of the pipeline.

It runs the raw data loading and transformation steps together.

To run the complete pipeline, use:

```bash
python -m src.pipeline.run
```

## 4. Pipeline Result

After running the pipeline, the output was:

- Raw rows loaded: 1,067,371
- Duplicate rows removed: 34,335
- Cancellations: 19,104
- Stock write-offs: 3,393
- Final fact rows: 1,033,031
- Data quality issues: 304,489

The pipeline completed successfully.

## 5. Database

MySQL is used to store the data.

The raw data is stored in stg_retail_raw.

The final data is stored in fact_invoice_line and dimension tables.

The data quality issues are stored in data_quality_issue.

## 6. Logging

logging.py is used to save pipeline messages.

It also saves errors if something goes wrong.

The log file is saved in the logs folder.

## 7. API

FastAPI will be used to get data from the MySQL database.

Different API endpoints will be created for customer details, top products, monthly sales and data quality results.





