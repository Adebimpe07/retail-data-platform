import time
from sqlalchemy import create_engine
from config import build_url
from logger import log


def get_engine(config, prefix):
    # prefix is "SOURCE" or "WAREHOUSE"
    return create_engine(build_url(config, prefix))


def connect_with_retry(engine, name):
    for attempt in range(1, 4):          # attempts 1, 2, 3
        try:
            engine.connect().close()     # open a connection and close it again
            log.info(f"Connected to {name}")
            return
        except Exception:
            log.warning(f"{name} connection failed (attempt {attempt} of 3)")
            if attempt == 3:
                raise                    # give up
            time.sleep(5)                # wait 5 seconds, try again