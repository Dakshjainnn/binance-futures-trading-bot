# src/advanced/stop_limit_orders.py
import argparse
from binance.exceptions import BinanceAPIException
from src.config import client, initialize_futures_account
from src.logger_setup import logger

def place_stop_limit_order(symbol, side, quantity, price, stop_price):
    """
    Places a STOP-LIMIT order.
    This order is triggered when the 'stop_price' is reached,
    and it then places a 'LIMIT' order at the specified 'price'.
    
    Example:
    - Side: SELL (Stop-Loss for a LONG position)
    - Current Price: 60000
    - stop_price: 59000 (Trigger price)
    - price: 58950 (Limit price, to ensure it fills)
    """
    try:
        logger.info(f"Attempting STOP-LIMIT order: {side} {quantity} {symbol} @ {price}, Stop: {stop_price}")

        initialize_futures_account(symbol=symbol, leverage=20)

        order = client.futures_create_order(
            symbol=symbol,
            side=side,
            type='STOP',  # Note: For Stop-Limit, the type is 'STOP'
            timeInForce='GTC',
            quantity=quantity,
            price=price,        # The limit price
            stopPrice=stop_price  # The trigger price
        )

        logger.info(f"Stop-Limit order placed successfully. Order ID: {order['orderId']}")
        print(f"Success! Stop-Limit {side} order for {quantity} {symbol} placed.")
        print(f"Trigger at {stop_price}, Limit price {price}. Order ID: {order['orderId']}")

    except BinanceAPIException as e:
        logger.error(f"API Error placing Stop-Limit order: {e}")
        print(f"Error: {e}")
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Place a Stop-Limit Order')
    parser.add_argument('symbol', type=str, help='e.g., BTCUSDT')
    parser.add_argument('side', type=str, choices=['BUY', 'SELL'], help="'BUY' or 'SELL'")
    parser.add_argument('quantity', type=float, help='Quantity to trade')
    parser.add_argument('price', type=float, help='The Limit price (price to buy/sell at)')
    parser.add_argument('stop_price', type=float, help='The Stop price (trigger price)')

    args = parser.parse_args()

    if args.quantity <= 0 or args.price <= 0 or args.stop_price <= 0:
        print("Error: Quantity, Price, and Stop Price must be positive.")
        logger.warning("Invalid inputs for stop-limit order.")
    else:
        args.side = args.side.upper()
        place_stop_limit_order(args.symbol, args.side, args.quantity, args.price, args.stop_price)