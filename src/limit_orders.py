# src/limit_orders.py
import argparse
from binance.exceptions import BinanceAPIException
from config import client, initialize_futures_account
from logger_setup import logger

def place_limit_order(symbol, side, quantity, price):
    """
    Places a limit order on Binance Futures.

    :param symbol: str - The trading pair (e.g., 'BTCUSDT')
    :param side: str - 'BUY' or 'SELL'
    :param quantity: float - The amount to trade
    :param price: float - The price to set the limit order at
    """
    try:
        logger.info(f"Attempting to place LIMIT order: {side} {quantity} {symbol} @ {price}")

        # Ensure account is initialized
        initialize_futures_account(symbol=symbol, leverage=20)

        # Place the order
        # timeInForce='GTC' (Good 'Til Canceled) is common for limit orders
        order = client.futures_create_order(
            symbol=symbol,
            side=side,
            type='LIMIT',
            timeInForce='GTC',
            quantity=quantity,
            price=price
        )

        logger.info(f"Limit order placed successfully. Order ID: {order['orderId']}")
        logger.debug(f"Full order response: {order}")
        print(f"Success! Limit {side} order for {quantity} {symbol} @ {price} placed.")
        print(f"Order ID: {order['orderId']}")

    except BinanceAPIException as e:
        logger.error(f"API Error placing limit order for {symbol}: {e}")
        print(f"Error: {e}")
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    # --- Command-Line Interface (CLI) Setup ---
    parser = argparse.ArgumentParser(description='Place a Limit Order on Binance Futures')

    parser.add_argument('symbol', type=str,
                        help='The trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', type=str, choices=['BUY', 'SELL'],
                        help="The order side ('BUY' or 'SELL')")
    parser.add_argument('quantity', type=float,
                        help='The quantity to trade')
    parser.add_argument('price', type=float,
                        help='The limit price for the order')

    args = parser.parse_args()

    # --- Input Validation ---
    if args.quantity <= 0 or args.price <= 0:
        print("Error: Quantity and Price must be positive numbers.")
        logger.warning(f"Invalid inputs: Qty={args.quantity}, Price={args.price}")
    else:
        args.side = args.side.upper()
        place_limit_order(args.symbol, args.side, args.quantity, args.price)