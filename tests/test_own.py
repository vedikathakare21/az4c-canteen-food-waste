
from datetime import datetime

from canteen.analysis import clean, top_items, busiest_hour
from canteen.forecast import forecast


# Sample menu 
MENU = {
    "Samosa": {"category": "Snacks", "price": 15.0},
    "Masala Chai": {"category": "Drinks", "price": 12.0}
}


# Helper function to create sample rows
def make_row(order_id, timestamp, item, qty="1", payment="UPI"):
    return {
        "order_id": order_id,
        "timestamp": timestamp,
        "student_id": "S001",
        "item": item,
        "qty": qty,
        "price": "999",
        "payment": payment,
        "feedback": ""
    }


# Test 1: Check both date formats
def test_both_date_formats():

    rows = [
        make_row("O1", "2026-08-14 12:05", "Samosa"),
        make_row("O2", "14/08/2026 13:10", "Masala Chai")
    ]

    result = clean(rows, MENU)

    assert result[0]["ts"] == datetime(2026, 8, 14, 12, 5)
    assert result[1]["ts"] == datetime(2026, 8, 14, 13, 10)


# Test 2: Check duplicate removal
def test_duplicate_orders():

    rows = [
        make_row("O1", "2026-08-14 12:05", "Samosa", "2"),
        make_row("O1", "2026-08-14 13:10", "Masala Chai", "5")
    ]

    result = clean(rows, MENU)

    assert len(result) == 1
    assert result[0]["item"] == "Samosa"
    assert result[0]["qty"] == 2
    assert result[0]["price"] == 15.0


# Test 3: Check alphabetical order when quantities are tied
def test_top_items_tie():

    orders = [
        {"item": "Vada Pav", "qty": 5},
        {"item": "Samosa", "qty": 5},
        {"item": "Masala Chai", "qty": 5}
    ]

    result = top_items(orders, 3)

    assert result == [
        ("Masala Chai", 5),
        ("Samosa", 5),
        ("Vada Pav", 5)
    ]


# Test 4: Check busiest hour tie-breaking
def test_busiest_hour_tie():

    orders = [
        {"ts": datetime(2026, 8, 14, 12, 10)},
        {"ts": datetime(2026, 8, 14, 9, 20)}
    ]

    assert busiest_hour(orders) == 9


# Test 5: Check a day with no orders
def test_missing_order_day():

    orders = [
        {
            "order_id": "O1",
            "ts": datetime(2026, 8, 3, 9, 0),
            "student_id": "S001",
            "item": "Samosa",
            "qty": 10,
            "payment": "upi",
            "price": 15.0
        },
        {
            "order_id": "O2",
            "ts": datetime(2026, 8, 4, 9, 0),
            "student_id": "S001",
            "item": "Masala Chai",
            "qty": 4,
            "payment": "upi",
            "price": 12.0
        },
        {
            "order_id": "O3",
            "ts": datetime(2026, 8, 11, 9, 0),
            "student_id": "S001",
            "item": "Masala Chai",
            "qty": 2,
            "payment": "upi",
            "price": 12.0
        }
    ]

    result = forecast(orders, days=7)

    # August 10 is a Monday with no orders.
    # Monday average = (10 + 0) / 2 = 5.
    assert result["2026-08-17"]["Samosa"] == 5