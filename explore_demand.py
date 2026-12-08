
from datetime import timedelta
from canteen.analysis import load_menu, load_orders, clean

menu = load_menu("data/menu.csv")
orders = load_orders("data/orders.csv")

orders = clean(orders, menu)
daily_sales = {}
for order in orders:
    date = order["ts"].date()
    qty = order["qty"]

    if date not in daily_sales:
        daily_sales[date] = 0

    daily_sales[date] = daily_sales[date] + qty

start_date = min(daily_sales)
end_date = max(daily_sales)
print("Total cleaned orders:", len(orders))
print("Date range:", start_date, "to", end_date)
day_names = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

day_sales = [0, 0, 0, 0, 0, 0, 0]
day_counts = [0, 0, 0, 0, 0, 0, 0]

current_date = start_date

while current_date <= end_date:
    day_number = current_date.weekday()
    qty = daily_sales.get(current_date, 0)

    day_sales[day_number] += qty
    day_counts[day_number] += 1

    current_date += timedelta(days=1)

print("\nAverage sales by weekday:")

for i in range(7):
    average = day_sales[i] / day_counts[i]
    print(day_names[i], ":", round(average, 1), "units")

print("\nWeekly sales:")

current_date = start_date

while current_date <= end_date:
    week_start = current_date
    total = 0
    days = 0

    for i in range(7):
        if current_date > end_date:
            break

        total += daily_sales.get(current_date, 0)
        days += 1
        current_date += timedelta(days=1)

    average = total / days
    week_end = current_date - timedelta(days=1)
    print( week_start, "to", week_end, ":", total, "units","| Average:", round(average, 1))