import MetaTrader5 as mt5
from datetime import datetime, timedelta

if not mt5.initialize():
    print("Connection Failed")
    quit()

to_date = datetime.now()
from_date = to_date - timedelta(days=30)

deals = mt5.history_deals_get(from_date, to_date)

if deals is None:
    print("No history found")
else:
    print("Total Trades Found:", len(deals))

    for deal in deals[:10]:
        print(
            "Symbol:", deal.symbol,
            "Profit:", deal.profit
        )

mt5.shutdown()

input("Press Enter to exit...")