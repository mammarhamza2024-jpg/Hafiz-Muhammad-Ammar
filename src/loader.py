"""Loader: CSV aur PDF se project data nikaalo (Advanced Smart Search)"""
import pandas as pd
from pypdf import PdfReader
from rapidfuzz import process, fuzz
from .config import CSV_PATH, PDF_PATH

# --- SHORT FORMS AUR ALIASES KA DICTIONARY ---
# Aap yahan jitne chahein short forms add kar sakte hain
ALIASES = {
    "lfr": "line follower robot",
    "ovc": "obstacle avoiding robot car",
    "pir": "pir motion detector alarm",
    "rfid": "rfid door lock",
    "dht": "temperature & humidity monitor",
    "dht11": "temperature & humidity monitor",
    "hc05": "bluetooth controlled car",
    "espnow": "esp-now joystick rc car",
    "pid": "pid line follower robot",
    "gps": "gps waypoint navigation rover",
    "fpv": "wifi fpv camera rover",
    "arm": "robotic arm",
    "iot": "mqtt sensor publisher",
    "cam": "esp32-cam live video streaming",
    "weather": "wifi weather station",
    "smart lock": "smart door lock",
    "traffic": "traffic light controller"
}

def load_projects():
    """CSV file se saare projects load karo"""
    df = pd.read_csv(CSV_PATH, encoding="utf-8-sig")
    df.columns = df.columns.str.strip()
    return df

def load_pdf_text():
    """PDF ka text nikaalo"""
    if not PDF_PATH.exists():
        return ""
    reader = PdfReader(str(PDF_PATH))
    return "\n".join(p.extract_text() or "" for p in reader.pages)

def get_project_context(project_name: str) -> dict:
    """
    User query se matching project dhundo (Smart Search + Abbreviations + Fuzzy Logic)
    """
    df = load_projects()
    pdf_text = load_pdf_text()
    
    # 1. Query ko lowercase karein
    query = project_name.lower().strip()
    
    # 2. Agar user ne koi Short Form likha hai (jaise LFR), to usko pura naam banayein
    if query in ALIASES:
        query = ALIASES[query]
    
    # 3. Exact match ya word-by-word match try karein
    search_words = query.split()
    mask = df["Project"].apply(
        lambda x: all(word in str(x).lower() for word in search_words)
    )
    matches = df[mask]

    # 4. Agar ID se dhundh rahe hain (jaise R1, A5)
    if matches.empty:
        id_mask = df["ID"].str.upper() == project_name.upper()
        matches = df[id_mask]

    # 5. Agar phir bhi nahi mila, to Fuzzy Matching (Spelling mistake maaf karein)
    if matches.empty:
        project_list = df["Project"].tolist()
        # Sabse qareebi match dhundho (60% se zyada milta ho)
        best_match = process.extractOne(query, project_list, scorer=fuzz.token_set_ratio)
        
        if best_match and best_match[1] >= 60: # 60% similarity threshold
            matches = df[df["Project"] == best_match[0]]

    # 6. Agar sab fail ho jaye
    if matches.empty:
        return {"found": False, "available": df["Project"].tolist()}

    proj = matches.iloc[0]

    # PDF se extra details nikaalna
    pdf_section = ""
    marker = f"{proj['ID']}."
    if marker in pdf_text:
        start = pdf_text.find(marker)
        pdf_section = pdf_text[start:start + 4000]

    return {
        "found": True,
        "id": proj["ID"],
        "project": proj["Project"],
        "board": proj["Board"],
        "level": proj.get("Level", "Beginner") if pd.notna(proj.get("Level")) else "Beginner",
        "components": proj["Components"],
        "libraries": proj["Libraries"] if pd.notna(proj["Libraries"]) else "None",
        "page": proj["Page"],
        "pdf_details": pdf_section,
    }