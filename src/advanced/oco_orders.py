# src/advanced/oco_orders.py
import argparse
# from binance.exceptions import BinanceAPIException  <-- OLD
from binance.error import ClientError  # <-- NEW
from src.config import client, initialize_futures_account
from src.logger_setup import logger

def place_oco_order_batch(symbol, side, quantity, price, stop_price, stop_limit_price):
    """
    Simulates an OCO (One-Cancels-the-Other) order using a Batch Order.
    This will place two orders simultaneously:
    1. A Limit order at 'price' (e.g., Take Profit)
    2. A Stop-Limit order at 'stop_price' (e.g., Stop Loss)
    """
    try:
        logger.info(f"Attempting OCO (via Batch) order: {side} {quantity} {symbol}")
        logger.info(f"  - Take Profit at: {price}")
        logger.info(f"  - Stop Loss at: {stop_price} (Trigger), {stop_limit_price} (Limit)")

        initialize_futures_account(symbol=symbol, leverage=20)

        # 1. Define the Take Profit (Limit) order
        take_profit_order = {
            'symbol': symbol,
            'side': side,
            'type': 'LIMIT',
            'quantity': quantity,
            'price': price,
            'timeInForce': 'GTC'
        }

        # 2. Define the Stop Loss (Stop-Limit) order
        stop_loss_order = {
            'symbol': symbol,
            'side': side,
            'type': 'STOP',
            'quantity': quantity,
            'price': stop_limit_price,  # The limit price for the stop order
            'stopPrice': stop_price,    # The trigger price
            'timeInForce': 'GTC'
        }

        # 3. Create the batch order list
        order_list = [take_profit_order, stop_loss_order]

        # --- THIS IS THE NEW FUNCTION NAME ---
        order_responses = client.new_batch_order(batchOrders=order_list)
        # -------------------------------------

        limit_order_id = order_responses[0]['orderId']
        stop_order_id = order_responses[1]['orderId']

        logger.info(f"OCO (Batch) order placed successfully.")
        logger.info(f"  - Limit (TP) Order ID: {limit_order_id}")
        logger.info(f"  - Stop (SL) Order ID: {stop_order_id}")
        print("Success! OCO (Batch) order placed.")
        print(f"  - Limit Order (TP): {limit_order_id} @ {price}")
        print(f"  - Stop Order (SL): {stop_order_id}, Trigger @ {stop_price}, Limit @ {stop_limit_price}")

    except ClientError as e:  # <-- NEW
        logger.error(f"API Error placing OCO (Batch) order: {e.error_message}")
        print(f"Error: {e.error_message}")
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Place an OCO Order (Take Profit and Stop Loss)')
    parser.add_argument('symbol', type=str, help='e.g., BTCUSDT')
    parser.add_argument('side', type=str, choices=['BUY', 'SELL'], help="'BUY' or 'SELL'")
    parser.add_argument('quantity', type=float, help='Quantity for both orders')
    parser.add_argument('price', type=float, help='The Take Profit (Limit) price')
    parser.add_argument('stop_price', type=float, help='The Stop Loss (Trigger) price')
    parser.add_argument('stop_limit_price', type=float, help='The Stop Loss (Limit) price')

    args = parser.parse_args()

    # Basic validation
    if args.quantity <= 0 or args.price <= 0 or args.stop_price <= 0 or args.stop_limit_price <= 0:
        print("Error: All price and quantity values must be positive.")
        logger.warning("Invalid inputs for OCO order.")
    else:
        args.side = args.side.upper()
        place_oco_order_batch(args.symbol, args.side, args.quantity, args.price, args.stop_price, args.stop_limit_price)