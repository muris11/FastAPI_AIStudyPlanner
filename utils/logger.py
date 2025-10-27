import os, logging

def setup_logging():
    os.makedirs("logs", exist_ok=True)
    logger = logging.getLogger("planner")
    if logger.handlers:
        return
    logger.setLevel(logging.INFO)
    fh = logging.FileHandler("logs/ai_engine.log")
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
