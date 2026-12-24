
# Project Assumptions

## R1 - Exact Duplicates
 Exact duplicates are identified using all original CSV columns.
 Only one copy of each identical row is retained.
 The number of removed rows is recorded.
 Original raw data remains unchanged.

## R2 - Cancellations
Invoice numbers starting with C are flagged as cancellations.
Negative quantities on normal invoices are flagged separately as stock write-offs.
Both types of rows are retained in the cleaned data.
Their counts are reported separately.

## R3 - Missing Customer IDs
 Missing Customer IDs are replaced with the placeholder UNKNOWN.
These rows are retained because they represent real cash sales.
 Placeholder customers are excluded from customer-level calculations.

## R4 - Non-Product Lines
Stock codes are matched without considering uppercase or lowercase.
Non-product rows are retained and flagged.
They are excluded from product revenue calculations.

## R5 - Odd Prices
 Zero-price rows are treated as free samples and retained.
 Negative-price rows are rejected and recorded in the data quality log.
Rejected rows are not silently deleted.

## R6 - Line Total
Gross GBP is calculated as Quantity multiplied by Price.
Decimal values are used for monetary calculations.
Money is rounded to two decimal places only at the final stage.

## R7 - Currency Conversion
The exchange rate for the invoice date is used when available.
If no rate exists for that date, the most recent earlier rate is used.
A future exchange rate is never used.
Both the applied rate and its source date are stored.
If no earlier rate exists, the row is logged and excluded from the converted output.

## R8 - Country and Region
Country values are mapped using country_region.csv.
Values mapped to Unknown remain Unknown.
Missing or unmapped values are assigned Unknown.
No country is guessed or silently removed.

## Raw Data and Pipeline
Original CSV files are preserved unchanged under data/raw/.
Raw data is also loaded into MySQL staging tables.python -m src.pipeline.load_raw 
The pipeline is designed to run using one command:
python -m src.pipeline.run
Re-running the pipeline should not duplicate final records.
