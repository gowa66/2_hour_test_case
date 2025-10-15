import logging

LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
DATEFMT = "%Y-%m-%d %H:%M:%S"

def configure_root_logger(level=logging.INFO):
    logging.basicConfig(level=level, format=LOG_FORMAT, datefmt=DATEFMT)
