
from datetime import timedelta

from canteen.analysis import load_menu, load_orders, clean
from canteen.forecast import mae


# Load and clean the data
menu = load_menu("data/menu.csv")
orders = load_orders("data/orders.csv")
orders = clean(orders, menu)


# Calculate daily sales for each item
daily_sales = {}

for order in orders:
    date = order["ts"].date()
    item = order["item"]
    qty = order["qty"]

    if date not in daily_sales:
        daily_sales[date] = {}

    if item not in daily_sales[date]:
        daily_sales[date][item] = 0

    daily_sales[date][item] += qty


# Create a list of all dates
start_date = min(daily_sales)
end_date = max(daily_sales)

all_dates = []
current_date = start_date

while current_date <= end_date:
    all_dates.append(current_date)
    current_date += timedelta(days=1)


# Keep the last 7 days for testing
training_dates = all_dates[:-7]
test_dates = all_dates[-7:]


# Get items available in the training data
items = []

for date in training_dates:
    for item in daily_sales.get(date, {}):
        if item not in items:
            items.append(item)

items.sort()


# Store actual sales of the hidden 7 days
actual = {}

for date in test_dates:
    date_text = date.strftime("%Y-%m-%d")
    actual[date_text] = {}

    for item in items:
        qty = daily_sales.get(date, {}).get(item, 0)
        actual[date_text][item] = qty




baseline = {}

for date in test_dates:
    date_text = date.strftime("%Y-%m-%d")
    previous_date = date - timedelta(days=7)

    baseline[date_text] = {}

    for item in items:
        qty = daily_sales.get(previous_date, {}).get(item, 0)
        baseline[date_text][item] = qty


# METHOD 1: Average sales for the same weekday

same_weekday = {}

for date in test_dates:
    date_text = date.strftime("%Y-%m-%d")
    matching_dates = []

    for old_date in training_dates:
        if old_date.weekday() == date.weekday():
            matching_dates.append(old_date)

    same_weekday[date_text] = {}

    for item in items:
        total = 0

        for old_date in matching_dates:
            total += daily_sales.get(old_date, {}).get(item, 0)

        average = total / len(matching_dates)
        same_weekday[date_text][item] = max(0, int(round(average)))


# METHOD 2: 14-day moving average with weekday adjustment

moving_average = {}

# Take the last 14 days before the hidden week
recent_dates = training_dates[-14:]

for date in test_dates:
    date_text = date.strftime("%Y-%m-%d")

    matching_dates = []

    for old_date in training_dates:
        if old_date.weekday() == date.weekday():
            matching_dates.append(old_date)

    moving_average[date_text] = {}

    for item in items:

        # Average sales during the last 14 days
        recent_total = 0

        for old_date in recent_dates:
            recent_total += daily_sales.get(old_date, {}).get(item, 0)

        recent_avg = recent_total / len(recent_dates)

        # Average sales for this particular weekday
        weekday_total = 0

        for old_date in matching_dates:
            weekday_total += daily_sales.get(old_date, {}).get(item, 0)

        weekday_avg = weekday_total / len(matching_dates)

        # Average sales over all training days
        overall_total = 0

        for old_date in training_dates:
            overall_total += daily_sales.get(old_date, {}).get(item, 0)

        overall_avg = overall_total / len(training_dates)

        # Calculate weekday adjustment
        if overall_avg > 0:
            factor = weekday_avg / overall_avg
        else:
            factor = 1

        prediction = recent_avg * factor

        moving_average[date_text][item] = max(
            0, int(round(prediction))
        )

print("Hidden week:", test_dates[0], "to", test_dates[-1])
print("\nForecasting Results")
print("Baseline MAE:", format(mae(baseline, actual), ".2f")
)

print("Same weekday average MAE:",format(mae(same_weekday, actual), ".2f")
)

print("14-day moving average MAE:", format(mae(moving_average, actual), ".2f")
)