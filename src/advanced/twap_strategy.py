# src/advanced/twap_strategy.py
import argparse
import time
from binance.exceptions import BinanceAPIException
from config import client, initialize_futures_account
from logger_setup import logger

def execute_twap_strategy(symbol, side, total_quantity, duration_minutes):
    """
    Executes a Time-Weighted Average Price (TWAP) strategy.
    This splits a large order into smaller chunks and executes them
    at regular intervals over a specified duration.
    
    This example uses Market Orders for simplicity.
    """
    try:
        # We will split the order into 20 smaller chunks
        num_chunks = 20
        chunk_quantity = round(total_quantity / num_chunks, 8) # Round to valid precision
        interval_seconds = (duration_minutes * 60) / num_chunks

        if chunk_quantity == 0:
            logger.error(f"Total quantity {total_quantity} is too small to be split into {num_chunks} chunks.")
            print("Error: Total quantity is too small. Try a larger quantity.")
            return

        logger.info(f"Starting TWAP Strategy: {side} {total_quantity} {symbol} over {duration_minutes} mins.")
        logger.info(f"Executing {num_chunks} chunks of {chunk_quantity} {symbol} every {interval_seconds:.2f} seconds.")
        print(f"--- Starting TWAP Strategy ---")
        print(f"Total Order: {side} {total_quantity} {symbol}")
        print(f"Duration: {duration_minutes} minutes")
        print(f"Chunks: {num_chunks} x {chunk_quantity} {symbol}")
        print(f"Interval: {interval_seconds:.2f} seconds")
        print("-------------------------------")

        initialize_futures_account(symbol=symbol, leverage=20)
        
        total_filled = 0
        for i in range(num_chunks):
            try:
                logger.info(f"TWAP Chunk {i+1}/{num_chunks}: Placing MARKET {side} order for {chunk_quantity} {symbol}")
                
                order = client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type='MARKET',
                    quantity=chunk_quantity
                )
                
                total_filled += chunk_quantity
                logger.info(f"TWAP Chunk {i+1} filled. Order ID: {order['orderId']}. Total filled: {total_filled}")
                print(f"[{i+1}/{num_chunks}] Placed {side} order for {chunk_quantity}. Total filled: {total_filled:.8f}")

            except BinanceAPIException as e:
                logger.error(f"TWAP Chunk {i+1} failed: {e}")
                print(f"[{i+1}/{num_chunks}] Error placing chunk order: {e}")
                # Decide whether to continue or stop on error
                # For this example, we'll log and continue
            
            # Wait for the next interval, unless it's the last chunk
            if i < num_chunks - 1:
                time.sleep(interval_seconds)

        logger.info(f"TWAP Strategy finished. Total filled: {total_filled} / {total_quantity}")
        print(f"--- TWAP Strategy Finished ---")
        print(f"Total requested: {total_quantity}")
        print(f"Total filled: {total_filled}")

    except Exception as e:
        logger.error(f"An unexpected error occurred during TWAP execution: {e}")
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Execute a TWAP Strategy')
    parser.add_argument('symbol', type=str, help='e.g., BTCUSDT')
    parser.add_argument('side', type=str, choices=['BUY', 'SELL'], help="'BUY' or 'SELL'")
    parser.add_argument('total_quantity', type=float, help='Total quantity to trade')
    parser.add_argument('duration_minutes', type=int, help='Total duration in minutes to spread the order')

    args = parser.parse_args()

    if args.total_quantity <= 0 or args.duration_minutes <= 0:
        print("Error: Quantity and Duration must be positive.")
        logger.warning("Invalid inputs for TWAP strategy.")
    else:
        args.side = args.side.upper()
        execute_twap_strategy(args.symbol, args.side, args.total_quantity, args.duration_minutes)