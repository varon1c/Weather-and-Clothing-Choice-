from typing import List


def generate_reminders(temp: float, precip: str, wind: float, hum: int, uv: int, age: int, health: str) -> List[str]:
    reminders: List[str] = [
        "Check weather updates before leaving home.",
        "Charge your phone and bring a powerbank.",
    ]
    if precip != "none":
        reminders.append("Watch out for slippery roads and flooding.")
    if temp >= 32:
        reminders.append("Avoid outdoor activities during peak sun hours (10 AM - 3 PM).")
    if uv >= 6:
        reminders.append("Apply sunscreen every 2 hours when outdoors.")
    if wind >= 25:
        reminders.append("Secure hats and loose items in strong winds.")

    if age < 12:
        reminders.append("Ensure children wear hats and drink water often.")
        reminders.append("Avoid prolonged outdoor play in extreme heat.")
    elif age >= 60:
        reminders.append("Monitor for signs of heat stress or dehydration.")
        reminders.append("Walk in shaded areas and rest often.")

    if health == "high":
        reminders.append("Stay indoors if possible during extreme heat.")
        reminders.append("Drink water with electrolytes regularly.")

    return reminders
