# task1_natgas_forecast.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from datetime import datetime

# 1️⃣ Load data
df = pd.read_csv("Nat_Gas.csv")
df.columns = df.columns.str.strip()  # remove accidental spaces
print(df.head())

# ✅ Use correct column names
df['Dates'] = pd.to_datetime(df['Dates'])
df = df.sort_values('Dates')

# 2️⃣ Visualize the data
plt.figure(figsize=(10, 5))
plt.plot(df['Dates'], df['Prices'], marker='o', label='Historical Prices')
plt.title('Monthly Natural Gas Prices (Oct 2020 – Sep 2024)')
plt.xlabel('Date')
plt.ylabel('Price ($/unit)')
plt.legend()
plt.grid(True)
plt.show()

# 3️⃣ Feature engineering for regression
df['TimeIndex'] = np.arange(len(df))

# 4️⃣ Train simple regression model
X = df[['TimeIndex']]
y = df['Prices']
model = LinearRegression().fit(X, y)

# 5️⃣ Extrapolate one year ahead (12 months)
future_months = 12
last_index = df['TimeIndex'].iloc[-1]
future_index = np.arange(last_index + 1, last_index + future_months + 1)
future_dates = pd.date_range(df['Dates'].iloc[-1] + pd.offsets.MonthEnd(), periods=future_months, freq='M')
future_prices = model.predict(future_index.reshape(-1, 1))

future_df = pd.DataFrame({'Dates': future_dates, 'Predicted Price': future_prices})

# 6️⃣ Visualize historical + forecast
plt.figure(figsize=(10, 5))
plt.plot(df['Dates'], df['Prices'], label='Historical Prices', marker='o')
plt.plot(future_df['Dates'], future_df['Predicted Price'], label='Forecast (Next 12 Months)', marker='x', linestyle='--')
plt.title('Natural Gas Price Forecast')
plt.xlabel('Date')
plt.ylabel('Price ($/unit)')
plt.legend()
plt.grid(True)
plt.show()

# 7️⃣ Function to estimate price for any date
def estimate_price(date_str):
    """
    Returns estimated price for a given date (past or future).
    date_str: 'YYYY-MM-DD'
    """
    date = pd.to_datetime(date_str)
    # If within known data range
    if df['Dates'].min() <= date <= df['Dates'].max():
        # Interpolate for known data range
        return np.interp(
            date.timestamp(),
            df['Dates'].apply(lambda x: x.timestamp()),
            df['Prices']
        )
    else:
        # Extrapolate for future/past using regression
        months_diff = (date.year - df['Dates'].iloc[0].year) * 12 + (date.month - df['Dates'].iloc[0].month)
        return float(model.predict(np.array([[months_diff]])))

# Example usage
print("\nEstimated price for 2025-06-30:", round(estimate_price("2025-06-30"), 2))
