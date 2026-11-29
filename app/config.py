from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "model"

DB_PATH = DATA_DIR / "app.db"
MODEL_PATH = MODEL_DIR / "model.joblib"

SESSION_TTL_HOURS = 12
MAX_INPUT_CHARS = 50000