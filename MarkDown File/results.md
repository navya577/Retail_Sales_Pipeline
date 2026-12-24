
# Retail Sales Data Pipeline – Results

## 1. Pipeline Execution Summary

The Retail Sales Data Engineering Pipeline was executed successfully.

Total raw records loaded: 1,067,371

Duplicate records removed: 34,335

Final fact records: 1,006,032

Pipeline execution status: Successful

## 2. Data Cleaning Results

R1 – Duplicate records removed: 34,335

R2 – Cancellations identified: 19,104

R2 – Stock write-offs identified: 3,393

R3 – Missing customer IDs handled: 235,151

R4 – Non-product records identified: 5,674

R5 – Free samples identified: 6,014

R5 – Negative price records rejected: 5

## 3. Overall Sales Results

Total invoices: 41,384

Total units sold: 11,431,981

Total GBP revenue: £19,657,410.92

Total USD revenue: $31,029,436.53

Distinct customers excluding UNKNOWN: 5,942

## 4. December 2010 Sales Results

Total invoices: 1,622

Total units sold: 360,606

GBP revenue: £775,714.95

USD revenue: $1,215,943.73

## 5. Top 5 Products – March 2011

Products are ranked by USD revenue.

1. REGENCY CAKESTAND 3 TIER (22423) – $29,671.74

2. JUMBO BAG RED WHITE SPOTTY (85099B) – $16,319.87

3. PARTY BUNTING (47566) – $14,715.25

4. JUMBO BAG STRAWBERRY (85099F) – $9,431.89

5. WHITE HANGING HEART T-LIGHT HOLDER (85123A) – $9,034.84

## 6. Data Quality Summary

R1: 34,335 issues

R2: 22,497 issues

R3: 235,151 issues

R4: 5,674 issues

R5: 6,019 issues

R8: 813 issues

## 7. API Testing Results

The FastAPI application was started successfully using Uvicorn.

The following API endpoints were tested through Swagger UI.

GET /health

GET /customers/{customer_id}/summary

GET /products/top

GET /kpis/monthly

GET /data-quality/summary

Health endpoint returned HTTP 200 OK.

Database connection status: Connected.

## 8. Final Conclusion

Raw data was successfully loaded into the MySQL staging table.

Data cleaning and transformation were completed successfully.

Star schema tables were populated.

Data quality issues were recorded.

GBP to USD currency conversion was completed.

FastAPI application was started successfully.

All five API endpoints were tested.

The Retail Sales Data Engineering Pipeline completed successfully.



# problems faced
As mentioned in the pdf , " we are not looking for clever code. We are looking for a pipeline that runs end to end,
numbers we can reproduce, and honest notes about anything you were unsure of. If you get stuck on one rule,
write down what you tried and move on — that scores better than silence."

I would like to share the issues I faced :
1 Time taken to delete rows, so i replace the deletion command for fact table by TRUNCATE command.
2 Using Fast API for testing. currently I am on beginner stage of fast api and know little about swagger ui so used that for testing.

