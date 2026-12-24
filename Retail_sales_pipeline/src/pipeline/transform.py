
import pandas as pd
from decimal import Decimal
from sqlalchemy import text
from src.pipeline.database import engine
from src.pipeline.cleaning import( remove_duplicates,identify_transactions,handle_missing_customers,identify_non_products,check_prices,calculate_gross_revenue,convert_gbp_to_usd,map_country_region)

def add_issues(issue_list, df, condition, rule, description, action):
    selected_rows = df[condition]
    for source_id in selected_rows["source_row_id"]:
        issue_list.append({"source_row_id": int(source_id),"rule_code": rule, "issue_description": description,"action_taken": action})
def transform_data():
    print("Starting data transformation...")
    df = pd.read_sql("SELECT * FROM stg_retail_raw",con=engine)
    issues = []

    # R1 - Remove exact duplicates
    duplicate_columns = df.columns.drop("source_row_id")
    duplicate_mask = df.duplicated(subset=duplicate_columns,keep="first")
    duplicate_rows = df[duplicate_mask].copy()
    df, duplicate_count = remove_duplicates(df)
    add_issues( issues,duplicate_rows,pd.Series(True, index=duplicate_rows.index),"R1","Exact duplicate row","Duplicate row removed")
    print("R1 duplicates removed:", duplicate_count)


    # R2 - Identify cancellations and stock write-offs
    df, cancellation_count, stock_write_off_count = (identify_transactions(df))
    print("R2 cancellations:", cancellation_count)
    print("R2 stock write-offs:", stock_write_off_count)
    add_issues(issues,df, df["is_cancelled"],"R2","Cancellation transaction","Kept and flagged")
    add_issues(issues,df,df["is_stock_write_off"],"R2","Negative quantity on normal invoice", "Kept and flagged as stock write-off" )


    # R3 - Replace missing Customer IDs
    df, missing_customer_count = handle_missing_customers(df)
    print("R3 missing customers:", missing_customer_count)
    add_issues(issues,df,df["is_unknown_customer"],"R3","Missing Customer ID","Replaced with UNKNOWN")


    # R4 - Identify non-product codes
    df, non_product_count = identify_non_products(df)
    print("R4 non-product rows:", non_product_count)
    add_issues(issues,df,df["is_non_product"],"R4", "Non-product stock code","Kept and flagged; excluded from product revenue")


    # R5 - Check free samples and negative prices
    df, rejected_rows, free_sample_count, negative_price_count = (check_prices(df))
    print("R5 free samples:", free_sample_count)
    print("R5 negative prices rejected:", negative_price_count)
    add_issues(issues,rejected_rows,pd.Series(True, index=rejected_rows.index), "R5","Negative product price", "Rejected from final data")
    add_issues(issues,df,df["is_free_sample"], "R5","Free sample with zero price","Kept with zero revenue")


    # R6 - Calculate GBP revenue
    df = calculate_gross_revenue(df)
    print("R6 GBP revenue calculated")


    # R7 - Convert GBP revenue into USD
    df = convert_gbp_to_usd(df)
    print("R7 USD conversion completed")
    add_issues( issues,df, df["is_invalid_invoice_date"], "R7", "Invalid invoice date","Kept with no date key or USD conversion")
    add_issues(issues, df,df["is_missing_fx_rate"],"R7", "Exchange rate not available","Kept with missing USD revenue")


    # R8 - Map countries to regions
    df = map_country_region(df)
    print("R8 country regions mapped")
    unknown_region = df["region"] == "Unknown"
    add_issues(issues,df,unknown_region,"R8","Country region not found","Kept with Unknown region")

    # with engine.begin() as connection:
    #     print("Saving data into MySQL...")
    #     connection.execute(text("DELETE FROM fact_invoice_line"))
    #     connection.execute(text("DELETE FROM data_quality_issue"))
    #     connection.execute(text("DELETE FROM dim_customer"))
    #     connection.execute(text("DELETE FROM dim_product"))
    #     connection.execute(text("DELETE FROM dim_country"))
    #     connection.execute(text("DELETE FROM dim_date"))


    with engine.begin() as connection:
        print("Deleting old fact data...", flush=True)
        connection.execute(text("TRUNCATE TABLE fact_invoice_line"))
        print("Deleting old issue data...", flush=True)
        connection.execute(text("DELETE FROM data_quality_issue"))
        print("Deleting old customer data...", flush=True)
        connection.execute(text("DELETE FROM dim_customer"))
        print("Deleting old product data...", flush=True)
        connection.execute(text("DELETE FROM dim_product"))
        print("Deleting old country data...", flush=True)
        connection.execute(text("DELETE FROM dim_country"))
        print("Deleting old date data...", flush=True)
        connection.execute(text("DELETE FROM dim_date"))
        print("Old data deleted!", flush=True)

        customers = df[["Customer ID"]].drop_duplicates().copy()
        customers = customers.rename(columns={"Customer ID": "customer_id"} )
        customers.to_sql( "dim_customer",con=connection,if_exists="append",index=False)
        products = df[["StockCode", "Description"]].copy()
        products["StockCode"] = (products["StockCode"].astype(str).str.strip().str.upper())
        products = products.drop_duplicates( subset=["StockCode"], keep="first").copy()
        products = products.rename(columns={"StockCode": "stock_code","Description": "description"})
        products.to_sql("dim_product",con=connection, if_exists="append",index=False)

        countries = df[["Country", "region"]].copy()
        countries["Country"] = countries["Country"].fillna("Unknown")
        countries = countries.drop_duplicates(subset=["Country"],keep="first")
        countries = countries.rename(columns={"Country": "country_name"} )

        countries.to_sql("dim_country", con=connection,if_exists="append", index=False)
        valid_dates = df[df["InvoiceDate"].notna()].copy()

        dates = pd.DataFrame({"full_date": valid_dates["InvoiceDate"].dt.date.unique()})
        dates["year"] = pd.to_datetime(dates["full_date"]).dt.year
        dates["month"] = pd.to_datetime(dates["full_date"]).dt.month
        dates["day"] = pd.to_datetime(dates["full_date"]).dt.day
        dates.to_sql( "dim_date",con=connection,if_exists="append",index=False)

        customer_keys = pd.read_sql("SELECT customer_key, customer_id FROM dim_customer", con=connection)
        product_keys = pd.read_sql("SELECT product_key, stock_code FROM dim_product",con=connection)
        country_keys = pd.read_sql("SELECT country_key, country_name FROM dim_country",con=connection)

        date_keys = pd.read_sql("SELECT date_key, full_date FROM dim_date",con=connection)

        df["Customer ID"] = df["Customer ID"].astype(str)
        df = df.merge( customer_keys,left_on="Customer ID",right_on="customer_id",how="left")
        df["StockCode"] = (df["StockCode"].astype(str) .str.strip().str.upper())
        df = df.merge(product_keys,left_on="StockCode",right_on="stock_code", how="left")
        df["Country"] = df["Country"].fillna("Unknown")

        df = df.merge(country_keys,left_on="Country",right_on="country_name",how="left")
        df["full_date"] = df["InvoiceDate"].dt.date

        df = df.merge(date_keys,on="full_date",how="left")

    
        fact = pd.DataFrame({
            "source_row_id": df["source_row_id"],
            "invoice": df["Invoice"].astype(str),
            "customer_key": df["customer_key"],
            "product_key": df["product_key"],
            "country_key": df["country_key"],
            "date_key": df["date_key"],
            "quantity": df["Quantity"],
            "price_gbp": [Decimal(str(value)) 
                          if pd.notna(value) 
                          else None for value in df["Price"]],

            "gross_gbp": df["gross_gbp"],

            "fx_rate": [
                Decimal(str(value)) 
                if pd.notna(value) 
                else None
                for value in df["fx_rate"]],
            "rate_date": df["rate_date"].dt.date,
            "gross_usd": df["gross_usd"],
            "is_cancelled": df["is_cancelled"],
            "is_stock_write_off": df["is_stock_write_off"],
            "is_non_product": df["is_non_product"],
            "is_free_sample": df["is_free_sample"]})

    
        fact = fact.astype(object).where(pd.notna(fact),None)
        fact.to_sql("fact_invoice_line",con=connection,if_exists="append",index=False,chunksize=1000,method="multi")
        if issues:
            issue_df = pd.DataFrame(issues)
            issue_df.to_sql("data_quality_issue",con=connection,if_exists="append",index=False,chunksize=1000)

    print("Transformation completed successfully!")
    print("Final fact rows:", len(fact))
    print("Total data quality issues:", len(issues))

if __name__ == "__main__":
    transform_data()
