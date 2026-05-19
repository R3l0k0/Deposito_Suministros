import os
import sys

if getattr(sys, "frozen", False):
    APP_DIR = sys._MEIPASS
    DATA_DIR = os.path.join(os.environ["APPDATA"], "DepositoSuministros")
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = APP_DIR

os.makedirs(DATA_DIR, exist_ok=True)

ASSETS_DIR = os.path.join(APP_DIR, "assets")
ICONS_DIR = os.path.join(ASSETS_DIR, "iconos")

DATABASE_NAME = "deposito_suministros.db"
DATABASE_PATH = os.path.join(DATA_DIR, DATABASE_NAME)

LOG_DIR = os.path.join(DATA_DIR, "logs")
LOG_FILE = "deposito_suministros.log"
LOG_MAX_BYTES = 5 * 1024 * 1024
LOG_BACKUP_COUNT = 3

WINDOW_MIN_WIDTH = 1024
WINDOW_MIN_HEIGHT = 600

ICON_SIZE_SMALL = 16
ICON_SIZE_MEDIUM = 18
ICON_SIZE_LARGE = 24

SQLITE_TIMEOUT = 10
