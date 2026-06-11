import sys
import json
from datetime import datetime, timezone
from loguru import logger
from app.core.config import get_settings

settings = get_settings()


def serialize_record(record):
    log_entry = {
        "timestamp": datetime.fromtimestamp(record["time"].timestamp(), tz=timezone.utc).isoformat(),
        "level": record["level"].name,
        "logger": record["name"],
        "message": record["message"],
        "module": record["module"],
        "function": record["function"],
        "line": record["line"],
    }
    if record.get("exception"):
        log_entry["exception"] = str(record["exception"])
    return json.dumps(log_entry)


def setup_logging():
    logger.remove()

    log_format = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level:8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | <level>{message}</level>"

    logger.add(sys.stdout, format=log_format, level=settings.log_level, colorize=True)

    logger.add(
        "logs/app_{time:YYYY-MM-DD}.log",
        format=log_format,
        level=settings.log_level,
        rotation="1 day",
        retention="30 days",
        compression="gz",
    )

    return logger


def get_logger():
    return logger
