from datetime import date, datetime


def parse_vk_birth_date(value: str | None) -> date | None:
    if not value:
        return None
    parts = value.split(".")
    if len(parts) != 3:
        return None
    try:
        return datetime.strptime(value, "%d.%m.%Y").date()
    except ValueError:
        return None


def calculate_age(birth_date: date | None) -> int | None:
    if birth_date is None:
        return None
    
    result = date.today().year - birth_date.year 

    return result
