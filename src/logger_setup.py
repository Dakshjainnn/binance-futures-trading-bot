# src/logger_setup.py
import logging
import sys

def setup_logger():
    """
    Configures and returns a logger that writes to both
    'bot.log' and the console.
    """
    # Create logger
    logger = logging.getLogger('BinanceBot')
    logger.setLevel(logging.DEBUG)  # Set base level to debug

    # Prevent logs from propagating to the root logger
    logger.propagate = False

    # Check if handlers are already added
    if logger.hasHandlers():
        return logger

    # 1. File Handler (writes to bot.log)
    # This handler writes all logs (DEBUG and above) to the file
    file_handler = logging.FileHandler('bot.log', mode='a') # 'a' for append
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(module)s - %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # 2. Console Handler (writes to stdout)
    # This handler writes INFO and above logs to the console
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO) # Only show INFO and higher in console
    console_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    return logger

# Create a single logger instance to be imported by other modules
logger = setup_logger()

if __name__ == '__main__':
    # Test the logger
    logger.debug("This is a debug message (only in file).")
    logger.info("This is an info message (in file and console).")
    logger.warning("This is a warning message.")
    logger.error("This is an error message.")
    logger.critical("This is a critical message.")