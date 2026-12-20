# src/config.py
import os
from binance.um_futures import UMFutures  # <-- This is the NEW import
from dotenv import load_dotenv
from binance.error import ClientError   # <-- This is the NEW exception import

# Load environment variables from .env file
load_dotenv()

API_KEY = os.getenv('BINANCE_API_KEY')
SECRET_KEY = os.getenv('BINANCE_SECRET_KEY')

if not API_KEY or not SECRET_KEY:
    raise ValueError("API_KEY and SECRET_KEY must be set in the .env file")

# --- THIS IS THE NEW CLIENT SETUP ---
# We now use the official UMFutures client and point to the testnet URL
client = UMFutures(
    key=API_KEY,
    secret=SECRET_KEY,
    base_url="https://testnet.binancefuture.com"  # <-- Explicitly set testnet URL
)
# ------------------------------------

def initialize_futures_account(symbol, leverage):
    """
    Initializes futures account by setting margin type and leverage.
    """
    try:
        # Function name changed from futures_change_margin_type
        client.change_margin_type(symbol=symbol, marginType='ISOLATED')
        print(f"Margin type for {symbol} set to ISOLATED.")
    except ClientError as e:
        if "No need to change margin type" in e.error_message:
            print(f"Margin type for {symbol} is already ISOLATED.")
        else:
            print(f"Warning: Could not set margin type for {symbol}: {e.error_message}")

    try:
        # Function name changed from futures_change_leverage
        client.change_leverage(symbol=symbol, leverage=leverage)
        print(f"Leverage for {symbol} set to {leverage}x.")
    except ClientError as e:
        print(f"Error setting leverage for {symbol}: {e.error_message}")
        raise

if __name__ == '__main__':
    # A simple test to verify connection
    try:
        # 1. Test connection (function name changed)
        client.ping()
        print("Ping successful. Connection to Binance established.")

        # 2. Get account info (function name changed)
        account_info = client.account()
        print("Successfully fetched futures account information.")

    except ClientError as e:
        print(f"Error connecting to Binance or initializing account: {e.error_message}")