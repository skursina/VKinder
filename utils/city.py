def extract_city_id(city_data: dict | None) -> int | None:
    if not city_data:
        return None
    return city_data.get("id")
