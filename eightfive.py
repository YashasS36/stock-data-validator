import yfinance as yf
import pandas as pd
from sqlalchemy import create_engine
import urllib

# 1. Define your 10 tickers
ticker_list = ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "BRK-B", "JPM", "V"]

# 2. Download historical data (e.g., last 1 month)
# group_by='ticker' ensures data is organized by symbol
raw_data = yf.download(ticker_list, period="1mo", group_by='ticker')

# 3. Reshape data (Multi-index columns to rows)
# beginners often find 'long' format easier for SQL tables
df = raw_data.stack(level=0).reset_index()
df.rename(columns={'level_1': 'Ticker'}, inplace=True)

# 4. Set up SQL Server Connection
server = r'localhost\SQLEXPRESS'  # Replace with result from SELECT @@SERVERNAME
database = 'yfinance10'       # Replace with your DB name

# Use Windows Authentication (Trusted_Connection)
connection_string = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;'
quoted_conn = urllib.parse.quote_plus(connection_string)
engine = create_engine(f"mssql+pyodbc:///?odbc_connect={quoted_conn}")

# 5. Direct Ingestion to SQL (No CSV needed)
# 'StockHistory' is the table name; it will be created if it doesn't exist
df.to_sql('StockHistory', engine, if_exists='append', index=False)

print("Ingestion Complete!")