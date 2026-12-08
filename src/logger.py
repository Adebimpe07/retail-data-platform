import logging
from pathlib import Path

# logs/ folder next to src/, works from any folder you run in
LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_DIR / "pipeline.log", encoding="utf-8"),  # to the file
        logging.StreamHandler(),                                           # to the screen
    ],
)

log = logging.getLogger("pipeline")