import os
from dotenv import load_dotenv

load_dotenv()

# ---------- BASE PATHS ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------- DATASET PATHS ----------
ALLO_PATH = os.path.join(BASE_DIR, "data", "A_Z_medicines_dataset_of_India.csv")
ALLO_EXT_PATH = os.path.join(BASE_DIR, "data", "Extensive_A_Z_medicines_dataset_of_India.csv")
AYUR_PATH = os.path.join(BASE_DIR, "data", "AyurGenixAI_Dataset.csv")

# ---------- UPLOAD SETTINGS ----------
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------- GEMINI SETTINGS ----------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

if GEMINI_API_KEY:
    masked_key = f"{GEMINI_API_KEY[:6]}...{GEMINI_API_KEY[-4:]}"
    print(f"✅ Loaded GEMINI_API_KEY: {masked_key}")
else:
    print("⚠️ GEMINI_API_KEY not found in environment or .env file")
