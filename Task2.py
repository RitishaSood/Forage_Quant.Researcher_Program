import pandas as pd

# Load and clean data
nat_gas_df = pd.read_csv("/Nat_Gas.csv")
nat_gas_df['Dates'] = pd.to_datetime(nat_gas_df['Dates'])
nat_gas_df.set_index('Dates', inplace=True)

def price_storage_contract(injection_dates, withdrawal_dates, prices_df,
                           inj_rate, withd_rate, max_volume, storage_cost_per_day):
    """
    Prototype pricing model for a gas storage contract.

    Args:
        injection_dates (list): Dates when gas is injected.
        withdrawal_dates (list): Dates when gas is withdrawn.
        prices_df (pd.DataFrame): DataFrame with daily prices.
        inj_rate (float): Injection rate per day.
        withd_rate (float): Withdrawal rate per day.
        max_volume (float): Maximum storage capacity.
        storage_cost_per_day (float): Daily cost per unit gas stored.

    Returns:
        total_value (float): The net value of the contract.
        cashflows (pd.DataFrame): Detailed breakdown of cash flows.
    """
    # Ensure inputs are datetime
    injection_dates = pd.to_datetime(injection_dates)
    withdrawal_dates = pd.to_datetime(withdrawal_dates)

    # Initialize tracking variables
    volume = 0.0
    total_cost = 0.0
    total_revenue = 0.0
    storage_cost_total = 0.0

    cashflows = []

    # Sort all relevant dates
    all_dates = sorted(set(injection_dates) | set(withdrawal_dates))
    
    for i, date in enumerate(all_dates):
        if date not in prices_df.index:
            continue  # skip missing price dates
        
        price = prices_df.loc[date, 'Prices']
        action = None
        cashflow = 0.0

        if date in injection_dates:
            injected = min(inj_rate, max_volume - volume)
            cost = injected * price
            total_cost += cost
            volume += injected
            action = f"Inject {injected:.1f}"
            cashflow = -cost

        elif date in withdrawal_dates:
            withdrawn = min(withd_rate, volume)
            revenue = withdrawn * price
            total_revenue += revenue
            volume -= withdrawn
            action = f"Withdraw {withdrawn:.1f}"
            cashflow = revenue

        # Storage cost applies to whatever is stored after the day's operations
        storage_cost = volume * storage_cost_per_day
        storage_cost_total += storage_cost
        cashflow -= storage_cost

        cashflows.append({
            'Date': date,
            'Action': action or 'Hold',
            'Price': price,
            'Volume': volume,
            'StorageCost': storage_cost,
            'DailyCashflow': cashflow
        })

    total_value = total_revenue - total_cost - storage_cost_total
    cashflows_df = pd.DataFrame(cashflows)
    return total_value, cashflows_df


# === Example test ===
injection_dates = ["2020-10-31", "2020-11-30", "2020-12-31"]
withdrawal_dates = ["2021-01-31", "2021-02-28", "2021-03-31"]

contract_value, cashflow_details = price_storage_contract(
    injection_dates=injection_dates,
    withdrawal_dates=withdrawal_dates,
    prices_df=nat_gas_df,
    inj_rate=1000,            # units/day
    withd_rate=1000,
    max_volume=3000,
    storage_cost_per_day=0.01
)

print("Estimated contract value: ", round(contract_value, 2))
print(cashflow_details)
