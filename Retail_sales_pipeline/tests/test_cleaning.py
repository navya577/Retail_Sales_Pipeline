
import pandas as pd
from decimal import Decimal
from src.pipeline import cleaning


# Test R1 - Remove duplicate rows
def test_remove_duplicates():
    data = {
        "Invoice": ["1001", "1002", "1002"],
        "Quantity": [2, 3, 3]}
    df = pd.DataFrame(data)
    cleaned_df, duplicate_count = cleaning.remove_duplicates(df)
    assert duplicate_count == 1
    assert len(cleaned_df) == 2



# Test R2 - Identify cancellations and stock write-offs
def test_identify_transactions():
    data = { "Invoice": ["C1001", "1002", "1003"],"Quantity": [-2, -3, 5]}
    df = pd.DataFrame(data)
    cleaned_df, cancellation_count, stock_count = (cleaning.identify_transactions(df))
    assert cancellation_count == 1
    assert stock_count == 1
    assert cleaned_df["is_cancelled"].iloc[0] == True
    assert cleaned_df["is_stock_write_off"].iloc[1] == True



# Test R3 - Handle missing Customer IDs
def test_handle_missing_customers():
    data = {"Customer ID": ["12345", None, ""]}
    df = pd.DataFrame(data)
    cleaned_df, missing_count = (cleaning.handle_missing_customers(df))
    assert missing_count == 2
    assert cleaned_df["Customer ID"].iloc[1] == "UNKNOWN"
    assert cleaned_df["Customer ID"].iloc[2] == "UNKNOWN"





# Test R4 - Identify non-product codes
def test_identify_non_products(monkeypatch, tmp_path):
    codes_file = tmp_path / "non_product_codes.csv"
    codes_data = {"StockCode": ["POST", "DOT"]}
    codes_df = pd.DataFrame(codes_data)
    codes_df.to_csv(codes_file, index=False)
    monkeypatch.setattr(cleaning, "NON_PRODUCT_CODES_FILE", codes_file)
    data = {"StockCode": ["POST", "1001", "dot"]}
    df = pd.DataFrame(data)
    cleaned_df, count = cleaning.identify_non_products(df)
    assert count == 2
    assert cleaned_df["is_non_product"].tolist() == [True, False, True]



# Test R5 - Identify free samples and negative prices
def test_check_prices():
    data = {"Price": ["0", "10.50", "-5"]}
    df = pd.DataFrame(data)
    cleaned_df, rejected_rows, free_count, negative_count = (cleaning.check_prices(df))
    assert free_count == 1
    assert negative_count == 1
    assert len(rejected_rows) == 1
    assert len(cleaned_df) == 2
    assert cleaned_df["is_free_sample"].iloc[0] == True


# Test R6 - Calculate gross revenue in GBP
def test_calculate_gross_revenue():
    data = {
        "Quantity": [2, 3],
        "Price": ["10.50", "5.00"]}
    df = pd.DataFrame(data)
    cleaned_df = cleaning.calculate_gross_revenue(df)
    assert cleaned_df["gross_gbp"].iloc[0] == Decimal("21.00")
    assert cleaned_df["gross_gbp"].iloc[1] == Decimal("15.00")


# Test R7 - Convert GBP revenue into USD
def test_convert_gbp_to_usd(monkeypatch, tmp_path):
    fx_file = tmp_path / "fx_rates.csv"
    fx_data = {
        "Date": ["2021-01-01", "2021-01-03"],
        "Rate": ["1.30", "1.40"]}
    fx_df = pd.DataFrame(fx_data)
    fx_df.to_csv(fx_file, index=False)
    monkeypatch.setattr(cleaning, "FX_RATES_FILE", fx_file)
    data = {
        "InvoiceDate": ["2021-01-02"],
        "gross_gbp": [Decimal("10.00")]}

    df = pd.DataFrame(data)
    cleaned_df = cleaning.convert_gbp_to_usd(df)
    assert Decimal(str(cleaned_df["fx_rate"].iloc[0])) == Decimal("1.30")
    assert cleaned_df["gross_usd"].iloc[0] == Decimal("13.0000")


# Test R8 - Map countries to regions
def test_map_country_region(monkeypatch, tmp_path):
    country_file = tmp_path / "country_region.csv"
    country_data = {
        "Country": ["United Kingdom", "France"],
        "Region": ["Europe", "Europe"]}

    country_df = pd.DataFrame(country_data)
    country_df.to_csv(country_file, index=False)

    monkeypatch.setattr(cleaning, "COUNTRY_REGION_FILE", country_file)
    data = { "Country": ["United Kingdom", "France", "India"]}
    df = pd.DataFrame(data)
    cleaned_df = cleaning.map_country_region(df)
    assert cleaned_df["region"].tolist() == [ "Europe", "Europe", "Unknown"]
