# Research note: forecasting the canteen's demand

One page is enough. Replace the _italic_ text.

## 1. What I noticed in the data


My cleaned dataset contains 3,639 valid orders covering 63 days, from 6 July 2026 to 6 September 2026. Demand varies by weekday. Wednesday has the highest average daily demand at approximately 122.3 units, whereas Sunday has the lowest at approximately 31.1 units.The weekly average daily quantity increased from 68.1 units in the first week to 112.1 units in the last week. This indicates an overall upward demand trend.


## 2. The methods I compared

I hid my last 7 days (from 2026-08-31 to 2026-09-06), forecast them from the weeks before, and measured the error with `mae()`.

| Method | How it works, in one line | MAE on the hidden week |
| --- | --- | --- |
| Simple guess: last week's same day | Next Monday = last Monday | |
| Same-weekday average | Uses the average quantity sold on the same weekday across all training weeks | 3.15 |
| 14-day moving average | Uses the last 14 days' average, adjusted according to weekday demand | 3.20 |

## 3. What I chose and why

I chose the same-weekday average method because it achieved the lowest MAE of 3.15 compared with 3.82 for the simple baseline and 3.20 for the 14-day moving average.This method uses the average quantity sold on a particular weekday across previous weeks. For example, Monday's forecast is calculated using historical Monday sales. I selected this method because it performed best in my testing and is easy for the canteen manager to understand.


## 4. One number that shows it works

My selected method achieved an MAE of 3.15, compared with 3.82 for the simple baseline.This represents approximately 17.4% lower prediction error than the baseline on the hidden seven-day testing period.


## 5. What I would try next

With more time and additional data, I would improve the forecasting system by including:
1. College holidays and examination schedules, because student attendance can affect food demand.
2. Weather conditions, because hot and rainy days may change the demand for certain food items.
3. More historical order data, to improve forecasting accuracy across different seasons.