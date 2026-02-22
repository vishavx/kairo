import logging
from pathlib import Path

LOG_PATH = Path("app/logs/kairo.log")
LOG_PATH.parent.mkdir(exist_ok=True)
# /Users/vishavgarg/Desktop/kairoAi/p1Kairo/app/logs/kairo.log
logging.basicConfig(
    filename=LOG_PATH,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger("kairo")
