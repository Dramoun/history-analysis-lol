import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_FILE = Path("logs") / "application.log"
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

handler = RotatingFileHandler(
    LOG_FILE,
    maxBytes=10_000,
    backupCount=1,
    encoding="utf-8"
)

handler.setFormatter(logging.Formatter(
    fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
))

logging.basicConfig(
    level=logging.INFO,
    handlers=[handler]
)

def getLogger(name: str):
    return logging.getLogger(name)
