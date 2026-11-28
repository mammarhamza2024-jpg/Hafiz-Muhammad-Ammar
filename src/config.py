"""Config: API keys, paths, settings"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
DIAGRAM_DIR = OUTPUT_DIR / "diagrams"
TUTORIAL_DIR = OUTPUT_DIR / "tutorials"

for folder in [OUTPUT_DIR, DIAGRAM_DIR, TUTORIAL_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# Paths define karna zaroori hai
CSV_PATH = DATA_DIR / "Arduino_ESP32_Projects_List.csv"
PDF_PATH = DATA_DIR / "Arduino_ESP32_Projects_List.pdf"

def check_config():
    # Ab hum Groq check kar rahe hain
    if not os.getenv("GROQ_API_KEY"):
        raise ValueError("❌ GROQ_API_KEY missing! .env file me apni Groq key daalein.")
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"❌ CSV nahi mili: {CSV_PATH}")
    print("✅ Config OK (Groq Ready)")