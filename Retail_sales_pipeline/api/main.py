
from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from src.pipeline.database import engine

app = FastAPI()

@app.get("/health")
def get_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("select 1"))
        return {"status": "OK", "database": "Connected"}
    except Exception:
        return {"status": "Error", "database": "Not connected"}


@app.get("/customers/{customer_id}/summary")
def get_customer_summary(customer_id: str):
    query = text("""
        select c.customer_id, co.country_name, co.region, min(d.full_date) as first_order_date,
        max(d.full_date) as last_order_date, count(distinct f.invoice) as invoice_count,
        sum(f.gross_gbp) as total_gbp,sum(f.gross_usd) as total_usd
        from dim_customer c
        join fact_invoice_line f
        on c.customer_key = f.customer_key
        left join dim_country co
        on f.country_key = co.country_key
        left join dim_date d
        on f.date_key = d.date_key
        where c.customer_id = :customer_id
        and c.customer_id != 'UNKNOWN' and f.is_cancelled = 0 and f.is_stock_write_off = 0
        and f.is_non_product = 0  group by c.customer_id, co.country_name, co.region""")

    with engine.connect() as connection:
        result = connection.execute(
            query, {"customer_id": customer_id}
        ).mappings().first()

    if result is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    return dict(result)


@app.get("/products/top")
def get_top_products(month: str, limit: int = 10):
    if len(month) != 7 or month[4] != "-":
        raise HTTPException(status_code=422, detail="Use YYYY-MM format")

    if not month[:4].isdigit() or not month[5:].isdigit():
        raise HTTPException(status_code=422, detail="Use YYYY-MM format")

    if limit < 1 or limit > 100:
        raise HTTPException(status_code=422, detail="Limit must be between 1 and 100")

    query = text("""
        select p.stock_code, p.description,sum(f.gross_usd) as total_usd
        from fact_invoice_line f
        join dim_product p
        on f.product_key = p.product_key
        join dim_date d
        on f.date_key = d.date_key where date_format(d.full_date, '%Y-%m') = :month
        and f.is_cancelled = 0 and f.is_stock_write_off = 0 and f.is_non_product = 0
        group by p.stock_code, p.description
        order by total_usd desc
        limit :limit
    """)

    with engine.connect() as connection:
        result = connection.execute(query, {"month": month, "limit": limit}).mappings().all()
    return [dict(row) for row in result]


@app.get("/kpis/monthly")
def get_monthly_kpis(start: str, end: str, region: str = None):
    if len(start) != 7 or start[4] != "-":
        raise HTTPException(status_code=422, detail="Use YYYY-MM format")

    if len(end) != 7 or end[4] != "-":
        raise HTTPException(status_code=422, detail="Use YYYY-MM format")

    if not start[:4].isdigit() or not start[5:].isdigit():
        raise HTTPException(status_code=422, detail="Use YYYY-MM format")

    if not end[:4].isdigit() or not end[5:].isdigit():
        raise HTTPException(status_code=422, detail="Use YYYY-MM format")

    if start > end:
        raise HTTPException(status_code=422, detail="Start month cannot be after end month")

    query = text("""
        select date_format(d.full_date, '%Y-%m') as month,count(distinct f.invoice) as invoice_count,
        sum(f.quantity) as total_units,sum(f.gross_gbp) as total_gbp,sum(f.gross_usd) as total_usd
        from fact_invoice_line f
        join dim_date d
        on f.date_key = d.date_key
        join dim_country c
        on f.country_key = c.country_key
        where date_format(d.full_date, '%Y-%m')
        between :start and :end
        and f.is_cancelled = 0
        and f.is_stock_write_off = 0
        and f.is_non_product = 0
        and (:region is null or c.region = :region)
        group by date_format(d.full_date, '%Y-%m')
        order by month """)

    with engine.connect() as connection:
        result = connection.execute(query, {"start": start, "end": end, "region": region} ).mappings().all()

    return [dict(row) for row in result]


@app.get("/data-quality/summary")
def get_data_quality_summary():
    query = text("""
        select rule_code, count(*) as issue_count
        from data_quality_issue
        group by rule_code
        order by rule_code""")

    with engine.connect() as connection:
        result = connection.execute(query).mappings().all()

    return [dict(row) for row in result]
