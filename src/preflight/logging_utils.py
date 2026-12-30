"""Structured logging: JSON lines to a run log + short console messages."""
import json
import logging
import time
from pathlib import Path


class _JsonLines(logging.Handler):
    def __init__(self, path):
        super().__init__()
        self.path = Path(path)

    def emit(self, record):
        entry = {"ts": round(time.time(), 3), "level": record.levelname, "msg": record.getMessage()}
        entry.update(getattr(record, "fields", {}))
        with self.path.open("a") as f:
            f.write(json.dumps(entry) + "\n")


def get_logger(run_dir=None, name="preflight"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
    logger.addHandler(console)
    if run_dir is not None:
        Path(run_dir).mkdir(parents=True, exist_ok=True)
        logger.addHandler(_JsonLines(Path(run_dir) / "log.jsonl"))
    return logger


def log(logger, msg, **fields):
    logger.info(msg, extra={"fields": fields})
