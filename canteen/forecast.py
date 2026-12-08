"""Part D: forecast how much of each item the canteen will sell, and turn it into a cooking plan.

Write `forecast` and `cooking_plan` so they do exactly what their docstrings say. `mae` is done for you: use it in
RESEARCH.md to compare your methods on a held-back last week of your own data.
You may use the standard library, numpy or pandas (add what you use to requirements.txt).
"""
from __future__ import annotations
from datetime import timedelta
from datetime import datetime

def forecast(orders: list[dict], days: int = 7) -> dict[str, dict[str, int]]:
    """Predict how many of each item will be sold on each of the `days` days after the last order date.

    `orders` are clean orders (what Part A's clean() returns). Return
    {"YYYY-MM-DD": {item: quantity, ...}, ...} with:

    - exactly `days` dates: the day after the last order date, the day after that, and so on, in date order;
    - every item that appears in `orders`, on every date;
    - each quantity a whole number (int), 0 or more.

    A day between the first and last order date with no orders counts as 0 sold.
    """
    
    # Handle empty data
    if not orders or days <= 0:
        return {}

    # Get all unique food items
    items = []

    for order in orders:
        if order["item"] not in items:
            items.append(order["item"])

    items.sort()

    # Find the first and last order dates
    first_date = orders[0]["ts"].date()
    last_date = orders[0]["ts"].date()

    for order in orders:
        date = order["ts"].date()

        if date < first_date:
            first_date = date

        if date > last_date:
            last_date = date

    # Store daily sales of every item
    daily_sales = {}

    current_date = first_date

    while current_date <= last_date:
        daily_sales[current_date] = {}

        for item in items:
            daily_sales[current_date][item] = 0

        current_date += timedelta(days=1)

    # Add the actual quantities sold
    for order in orders:
        date = order["ts"].date()
        item = order["item"]

        daily_sales[date][item] += order["qty"]

    # Calculate total sales for each weekday
    weekday_totals = {}
    weekday_counts = {}

    for day in range(7):
        weekday_totals[day] = {}
        weekday_counts[day] = 0

        for item in items:
            weekday_totals[day][item] = 0

    current_date = first_date

    while current_date <= last_date:
        day = current_date.weekday()

        weekday_counts[day] += 1

        for item in items:
            weekday_totals[day][item] += daily_sales[current_date][item]

        current_date += timedelta(days=1)

    # Predict sales for the next few days
    predictions = {}

    for i in range(1, days + 1):
        future_date = last_date + timedelta(days=i)
        date_text = future_date.strftime("%Y-%m-%d")

        day = future_date.weekday()
        predictions[date_text] = {}

        for item in items:
            if weekday_counts[day] > 0:
                average = (
                    weekday_totals[day][item] / weekday_counts[day]
                )
            else:
                average = 0

            quantity = int(round(average))

            if quantity < 0:
                quantity = 0
            predictions[date_text][item] = quantity

    return predictions



def cooking_plan(fc: dict[str, dict[str, int]]) -> list[str]:
    """One line per item for the cook, items in alphabetical order.

    `fc` is what forecast() returns. Each line starts with "<item>: cook <total> over the next <n> days", where
    <total> is the sum of that item's forecast and <n> is the number of dates in `fc`. After that, add anything that
    helps the cook, for example the busiest day:
    "Samosa: cook 84 over the next 7 days, most on Wed 2026-09-16 (16)"
    """
    
    lines = []

    # Get all food items
    items = []

    for date in fc:
        for item in fc[date]:
            if item not in items:
                items.append(item)

    # Arrange items alphabetically
    items.sort()

    # Count the total number of forecast days
    total_days = len(fc)

    # Create one cooking instruction for each item
    for item in items:

        total_quantity = 0
        highest_quantity = -1
        busiest_date = ""

        # Check the forecast for every date
        for date in sorted(fc):

            quantity = fc[date].get(item, 0)

            total_quantity += quantity

            if quantity > highest_quantity:
                highest_quantity = quantity
                busiest_date = date

        # Convert the date into a readable format
        formatted_date = datetime.strptime(
            busiest_date, "%Y-%m-%d"
        ).strftime("%a %Y-%m-%d")

        # Create the cooking instruction
        message = (
            f"{item}: cook {total_quantity} over the next "
            f"{total_days} days, most on {formatted_date} "
            f"({highest_quantity})"
        )

        lines.append(message)

    return lines



def mae(fc: dict[str, dict[str, int]], actual: dict[str, dict[str, int]]) -> float:
    """Mean absolute error: the average of |forecast - actual| over every (date, item) in `actual`. Done for you.

    A date or item missing from `fc` counts as a forecast of 0. Lower is better.
    """
    errors = [abs(fc.get(d, {}).get(i, 0) - q) for d in actual for i, q in actual[d].items()]
    return sum(errors) / len(errors)