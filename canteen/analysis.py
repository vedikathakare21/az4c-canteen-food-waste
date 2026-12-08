"""Part A: clean the canteen's orders and answer the manager's questions.

Write each function so it does exactly what its docstring says. `load_menu` is done for you.
You may use the standard library, or pandas if you prefer (add it to requirements.txt).
"""
from __future__ import annotations

import csv
from pathlib import Path
from datetime import datetime

PAYMENTS = ("cash", "upi", "card")


def load_menu(path: str | Path) -> dict[str, dict]:
    """The menu as {item: {"category": str, "price": float}}. Done for you."""
    with open(path, newline="", encoding="utf-8") as f:
        return {r["item"]: {"category": r["category"], "price": float(r["price"])} for r in csv.DictReader(f)}


def load_orders(path: str | Path) -> list[dict]:
    """Every row of the raw orders CSV as a dict of strings (keys = the CSV's header), in file order."""
    
def load_orders(path: str | Path) -> list[dict]:
    """Every row of the raw orders CSV as a dict of strings (keys = the CSV's header), in file order."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))



def clean(rows: list[dict], menu: dict[str, dict]) -> list[dict]:
    """The orders you can trust, in file order. For each raw row:

    - an order_id seen before is a duplicate: keep only the first;
    - the timestamp is "YYYY-MM-DD HH:MM" or "DD/MM/YYYY HH:MM"; anything else: drop the row;
    - qty must be a whole number above 0, else drop the row;
    - the item name may have extra spaces or odd capitals ("  SAMOSA", "vada  pav"): tidy it to the menu's name
      (single spaces, Title Case); an item not on the menu: drop the row;
    - payment is cash, upi or card in any case, with spaces around it: store it lower case; anything else: drop;
    - ignore the raw price column: the price is the menu's.

    Each clean order is a dict with exactly these keys:
    {"order_id": str, "ts": datetime, "student_id": str, "item": str, "qty": int, "payment": str, "price": float}
    """
    
def clean(rows: list[dict], menu: dict[str, dict]) -> list[dict]:
    """Clean orders by removing duplicates and invalid records."""

    cleaned_orders = []
    seen_ids = set()

    menu_lookup = {}

    for menu_item, details in menu.items():
        normalized_name = " ".join(menu_item.split()).casefold()
        menu_lookup[normalized_name] = (menu_item, details)

    for row in rows:
        order_id = str(row.get("order_id", "")).strip()
        if order_id in seen_ids:
            continue

        seen_ids.add(order_id)
        timestamp = str(row.get("timestamp", "")).strip()

        ts = None
        for date_format in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M"):
            try:
                ts = datetime.strptime(timestamp, date_format)
                break
            except ValueError:
                continue

        if ts is None:
            continue
        try:
            qty = int(str(row.get("qty", "")).strip())
        except (ValueError, TypeError):
            continue

        if qty <= 0:
            continue

        raw_item = " ".join(str(row.get("item", "")).split())

        menu_entry = menu_lookup.get(raw_item.casefold())

        if menu_entry is None:
            continue

        item, details = menu_entry
        payment = str(row.get("payment", "")).strip().lower()

        if payment not in PAYMENTS:
            continue
        price = float(details["price"])
        cleaned_orders.append({
            "order_id": order_id,
            "ts": ts,
            "student_id": str(row.get("student_id", "")),
            "item": item,
            "qty": qty,
            "payment": payment,
            "price": price
        })

    return cleaned_orders



def total_revenue(orders: list[dict]) -> float:
    """The money taken: the sum of qty * price, rounded to 2 decimals."""
    
    total = 0
    for order in orders:
        total += order["qty"] * order["price"]
    return round(total, 2)



def top_items(orders: list[dict], n: int = 3) -> list[tuple[str, int]]:
    """The n items sold most, as (item, total quantity), most first; a tie goes in alphabetical order."""
    
    item_totals = {}
    for order in orders:
        item = order["item"]
        qty = order["qty"]

        if item in item_totals:
            item_totals[item] += qty
        else:
            item_totals[item] = qty

    sorted_items = sorted(
        item_totals.items(),
        key=lambda x: (-x[1], x[0])
    )
    return sorted_items[:max(0, n)]



def busiest_hour(orders: list[dict]) -> int:
    """The hour of the day (0-23) with the most orders (count orders, not quantity); a tie gives the earlier hour."""
    
    hour_counts = {}
    for order in orders:
        hour = order["ts"].hour

        if hour in hour_counts:
            hour_counts[hour] += 1
        else:
            hour_counts[hour] = 1

    if not hour_counts:
        return 0

    busiest = min(
        hour_counts,
        key=lambda hour: (-hour_counts[hour], hour)
    )
    return busiest



def revenue_by_day(orders: list[dict]) -> dict[str, float]:
    """Money taken per day as {"YYYY-MM-DD": revenue rounded to 2 decimals}, in date order."""
    
    daily_revenue = {}
    for order in orders:
        date = order["ts"].strftime("%Y-%m-%d")

        revenue = order["qty"] * order["price"]

        if date in daily_revenue:
            daily_revenue[date] += revenue
        else:
            daily_revenue[date] = revenue

    sorted_revenue = {}

    for date in sorted(daily_revenue):
        sorted_revenue[date] = round(daily_revenue[date], 2)
    return sorted_revenue