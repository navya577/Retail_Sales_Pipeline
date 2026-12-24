

import pandas as pd
from decimal import Decimal
from src.pipeline.config import (FX_RATES_FILE,COUNTRY_REGION_FILE,NON_PRODUCT_CODES_FILE)


# R1 - Remove exact duplicate rows
def remove_duplicates(df):
    df = df.copy()
    if "source_row_id" in df.columns:
        columns_to_check = df.columns.drop("source_row_id")
    else:
        columns_to_check = df.columns
    duplicate_count = df.duplicated(subset=columns_to_check).sum()
    cleaned_df = df.drop_duplicates(subset=columns_to_check, keep="first").copy()
    return cleaned_df, int(duplicate_count)



# R2 - Identify cancellations and stock write-offs
def identify_transactions(df):
    df = df.copy()
    df["is_cancelled"] = (df["Invoice"].astype(str).str.strip().str.upper().str.startswith("C"))
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["is_stock_write_off"] = ((df["Quantity"] < 0) & (~df["is_cancelled"]))
    cancellation_count = int(df["is_cancelled"].sum())
    stock_write_off_count = int(df["is_stock_write_off"].sum())
    return df, cancellation_count, stock_write_off_count



# R3 - Handle missing Customer IDs
def handle_missing_customers(df):
    df = df.copy()
    missing_customers = (df["Customer ID"].isna() |(df["Customer ID"].astype(str).str.strip() == ""))
    missing_count = int(missing_customers.sum())
    df.loc[missing_customers, "Customer ID"] = "UNKNOWN"
    df["is_unknown_customer"] = missing_customers
    return df, missing_count



# R4 - Identify non-product codes
def identify_non_products(df):
    df = df.copy()
    non_product_codes = pd.read_csv(NON_PRODUCT_CODES_FILE,dtype=str)
    codes = (non_product_codes.iloc[:, 0].dropna().astype(str).str.strip().str.upper())
    df["is_non_product"] = ( df["StockCode"].astype(str).str.strip().str.upper().isin(codes))
    non_product_count = int(df["is_non_product"].sum())
    return df, non_product_count



# R5 - Identify free samples and negative prices
def check_prices(df):
    df = df.copy()
    price_numbers = pd.to_numeric( df["Price"], errors="coerce")
    df["is_free_sample"] = price_numbers == 0
    negative_prices = price_numbers < 0
    free_sample_count = int(df["is_free_sample"].sum())
    negative_price_count = int(negative_prices.sum())
    rejected_rows = df[negative_prices].copy()
    df = df[~negative_prices].copy()
    return df, rejected_rows, free_sample_count, negative_price_count



# R6 - Calculate gross revenue in GBP
def calculate_gross_revenue(df):
    df = df.copy()
    gross_values = []
    for quantity, price in zip(df["Quantity"], df["Price"]):
        quantity = Decimal(str(quantity))
        price = Decimal(str(price))
        gross = quantity * price
        gross_values.append(gross)
    df["gross_gbp"] = gross_values
    return df


# R7 - Convert GBP revenue into USD
def convert_gbp_to_usd(df):
    df = df.copy()
    df["original_order"] = range(len(df))
    fx = pd.read_csv(FX_RATES_FILE, dtype=str)
    date_column = fx.columns[0]
    if "Rate" in fx.columns:
        rate_column = "Rate"
    else:
        rate_column = fx.columns[3]
    fx[rate_column] = pd.to_numeric(fx[rate_column], errors="coerce")
    fx = fx.dropna(subset=[rate_column])
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    fx[date_column] = pd.to_datetime(fx[date_column],errors="coerce")
    fx = fx.dropna(subset=[date_column])
    fx = fx.rename(columns={date_column: "rate_date",rate_column: "fx_rate"})
    fx = fx[["rate_date", "fx_rate"]]
    fx = fx.sort_values("rate_date")
    valid_dates = df[df["InvoiceDate"].notna()].copy()
    invalid_dates = df[df["InvoiceDate"].isna()].copy()
    valid_dates = valid_dates.sort_values("InvoiceDate")
    valid_dates = pd.merge_asof(valid_dates, fx,left_on="InvoiceDate",right_on="rate_date",direction="backward")
    invalid_dates["rate_date"] = pd.NaT
    invalid_dates["fx_rate"] = None


    df = pd.concat([valid_dates, invalid_dates],ignore_index=True)
    df = df.sort_values("original_order")
    df["is_invalid_invoice_date"] = df["InvoiceDate"].isna()
    df["is_missing_fx_rate"] = (df["InvoiceDate"].notna() & df["fx_rate"].isna())
    usd_values = []

    for gross, rate in zip(df["gross_gbp"], df["fx_rate"]):
        if pd.isna(rate) or gross is None or pd.isna(gross):
            usd_values.append(None)
        else:
            rate = Decimal(str(rate))
            gross = Decimal(str(gross))
            usd = gross * rate
            usd_values.append(usd)

    df["gross_usd"] = usd_values
    df = df.drop(columns=["original_order"])
    return df



# R8 - Map countries to regions
def map_country_region(df):
    df = df.copy()
    country_data = pd.read_csv(COUNTRY_REGION_FILE,dtype=str)
    countries = (country_data.iloc[:, 0].fillna("").astype(str).str.strip().str.upper())
    regions = ( country_data.iloc[:, 1].fillna("Unknown").astype(str) .str.strip())
    country_map = dict(zip(countries, regions))
    invoice_countries = (df["Country"].fillna("") .astype(str).str.strip().str.upper())
    df["region"] = invoice_countries.map(country_map)
    df["region"] = df["region"].fillna("Unknown")
    return df
