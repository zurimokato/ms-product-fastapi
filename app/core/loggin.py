import logging
import sys

FORMAT="%(asctime)s - %(name)s - %(levelname)s - %(message)s"

def configure_logging(level: int = logging.INFO) -> None:
    """
    Configures the logging settings for the application.

    Args:
        level (int): The logging level. Default is logging.INFO.
    """
    logging.basicConfig(
        level=level,
        format=FORMAT,
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )