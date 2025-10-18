def format_item(text: str) -> str:
    """Turn 'light_cotton_t-shirt' into 'Light Cotton T-Shirt'."""
    return text.replace("_", " ").title()
