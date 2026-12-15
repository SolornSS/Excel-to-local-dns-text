import logging

LOG_FILE = "excel_to_windns.log"

def setup_logging() -> None:
    """Initializes the logging configuration."""
    # Use 'a' (append) if you want to keep logs from previous runs
    logging.basicConfig(
        filename=LOG_FILE,
        encoding="utf-8",
        filemode="w",  # Changed from "w" to "a" (append) for better debugging
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        force=True
    )