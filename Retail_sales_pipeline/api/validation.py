from datetime import datetime
from fastapi import HTTPException


def validate_month(value, field_name):

    try:
        datetime.strptime(value, "%Y-%m")
        return value

    except (ValueError, TypeError):
        raise HTTPException(
            status_code=422,
            detail=field_name + " must be in YYYY-MM format"
        )
