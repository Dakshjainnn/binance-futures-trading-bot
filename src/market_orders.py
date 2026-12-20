# src/market_orders.py
import argparse
from binance.exceptions import BinanceAPIException
from config import client, initialize_futures_account
from logger_setup import logger

def place_market_order(symbol, side, quantity):
    """
    Places a market order on Binance Futures.

    :param symbol: str - The trading pair (e.g., 'BTCUSDT')
    :param side: str - 'BUY' or 'SELL'
    :param quantity: float - The amount to trade
    """
    try:
        logger.info(f"Attempting to place MARKER order: {side} {quantity} {symbol}")

        # Ensure account is initialized (e.g., set leverage)
        # You might want to make leverage an argument or a config setting
        initialize_futures_account(symbol=symbol, leverage=20)

        # Place the order
        order = client.futures_create_order(
            symbol=symbol,
            side=side,
            type='MARKET',
            quantity=quantity
        )

        logger.info(f"Market order placed successfully. Order ID: {order['orderId']}")
        logger.debug(f"Full order response: {order}")
        print(f"Success! Market {side} order for {quantity} {symbol} placed.")
        print(f"Order ID: {order['orderId']}")

    except BinanceAPIException as e:
        logger.error(f"API Error placing market order for {symbol}: {e}")
        print(f"Error: {e}")
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # --- Command-Line Interface (CLI) Setup ---
    parser = argparse.ArgumentParser(description='Place a Market Order on Binance Futures')

    parser.add_argument('symbol', type=str,
                        help='The trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', type=str, choices=['BUY', 'SELL'],
                        help="The order side ('BUY' or 'SELL')")
    parser.add_argument('quantity', type=float,
                        help='The quantity to trade')

    args = parser.parse_args()

    # --- Input Validation ---
    if args.quantity <= 0:
        print("Error: Quantity must be a positive number.")
        logger.warning(f"Invalid quantity provided: {args.quantity}")
    else:
        # Convert side to uppercase just in case
        args.side = args.side.upper()
        
        # Execute the order
        place_market_order(args.symbol, args.side, args.quantity)