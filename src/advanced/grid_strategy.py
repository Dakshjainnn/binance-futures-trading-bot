# src/advanced/grid_strategy.py
import argparse
import numpy as np
from binance.exceptions import BinanceAPIException
from config import client, initialize_futures_account
from logger_setup import logger

def setup_grid_orders(symbol, lower_price, upper_price, num_grids, total_quantity):
    """
    Sets up an initial grid of limit orders.
    
    This script places 'num_grids' / 2 BUY orders below the current price
    and 'num_grids' / 2 SELL orders above the current price.
    
    A real grid bot would need to monitor these orders and place
    corresponding SELLs when BUYs fill, and vice-versa.
    """
    try:
        if num_grids % 2 != 0:
            print("Error: Number of grids must be an even number.")
            logger.error("Grid setup failed: num_grids must be even.")
            return

        # 1. Get current market price
        avg_price_info = client.futures_mark_price(symbol=symbol)
        current_price = float(avg_price_info['markPrice'])
        logger.info(f"Setting up grid for {symbol}. Current Mark Price: {current_price}")

        # 2. Define grid levels
        # We will place half the grids below and half above
        num_buy_grids = int(num_grids / 2)
        num_sell_grids = int(num_grids / 2)

        # Create price levels. Use np.linspace for even spacing
        buy_prices = np.linspace(lower_price, current_price, num_buy_grids, endpoint=False)
        sell_prices = np.linspace(current_price, upper_price, num_sell_grids, endpoint=False)

        # 3. Calculate quantity per grid
        quantity_per_grid = round(total_quantity / num_grids, 8) # Adjust precision as needed
        if quantity_per_grid == 0:
            logger.error("Quantity per grid is too small. Increase total_quantity or decrease num_grids.")
            print("Error: Quantity per grid is 0. Increase total quantity or decrease grid count.")
            return
            
        logger.info(f"Grid Params: {num_grids} grids, {quantity_per_grid} per grid.")
        print(f"--- Setting up {num_grids} Grid Orders for {symbol} ---")
        print(f"Range: {lower_price} - {upper_price} | Qty per grid: {quantity_per_grid}")

        initialize_futures_account(symbol=symbol, leverage=20)
        
        # 4. Place BUY orders
        print("\nPlacing BUY Grids (below current price):")
        for price in buy_prices:
            # Round price to the correct precision for the symbol
            rounded_price = round(price, 2) # Adjust precision (e.g., 2 for BTCUSDT)
            try:
                order = client.futures_create_order(
                    symbol=symbol, side='BUY', type='LIMIT', timeInForce='GTC',
                    quantity=quantity_per_grid, price=rounded_price
                )
                logger.info(f"Placed GRID BUY order @ {rounded_price}, ID: {order['orderId']}")
                print(f"  > Placed BUY @ {rounded_price}")
            except Exception as e:
                logger.error(f"Failed to place GRID BUY @ {rounded_price}: {e}")
                print(f"  > FAILED to place BUY @ {rounded_price}: {e}")

        # 5. Place SELL orders
        print("\nPlacing SELL Grids (above current price):")
        for price in sell_prices[1:]: # Skip the first one as it's the current price
            rounded_price = round(price, 2) # Adjust precision
            try:
                order = client.futures_create_order(
                    symbol=symbol, side='SELL', type='LIMIT', timeInForce='GTC',
                    quantity=quantity_per_grid, price=rounded_price
                )
                logger.info(f"Placed GRID SELL order @ {rounded_price}, ID: {order['orderId']}")
                print(f"  > Placed SELL @ {rounded_price}")
            except Exception as e:
                logger.error(f"Failed to place GRID SELL @ {rounded_price}: {e}")
                print(f"  > FAILED to place SELL @ {rounded_price}: {e}")
        
        print("\n--- Grid Setup Complete ---")
        logger.info("Initial grid setup complete.")

    except BinanceAPIException as e:
        logger.error(f"API Error setting up grid: {e}")
        print(f"Error: {e}")
    except Exception as e:
        logger.error(f"An unexpected error occurred during grid setup: {e}")
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Setup an initial Grid Strategy')
    parser.add_argument('symbol', type=str, help='e.g., BTCUSDT')
    parser.add_argument('lower_price', type=float, help='The bottom price of the grid')
    parser.add_argument('upper_price', type=float, help='The top price of the grid')
    parser.add_argument('num_grids', type=int, help='Total number of grid lines (must be even)')
    parser.add_argument('total_quantity', type=float, help='Total quantity to be distributed across all grids')

    args = parser.parse_args()
    
    if args.lower_price >= args.upper_price:
        print("Error: lower_price must be less than upper_price.")
    elif args.num_grids <= 0 or args.total_quantity <= 0:
        print("Error: num_grids and total_quantity must be positive.")
    else:
        setup_grid_orders(args.symbol, args.lower_price, args.upper_price, args.num_grids, args.total_quantity)