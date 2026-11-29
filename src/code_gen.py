"""Code Generator: Groq (Free) se complete project generate karwao"""
import os
import streamlit as st
from groq import Groq
from .loader import get_project_context

# --- API KEY FIX ---
# Pehle Streamlit Secrets se key uthao (agar cloud par hain to)
try:
    if "GROQ_API_KEY" in st.secrets:
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

# Phir key check karo aur client banao
api_key = os.environ.get("GROQ_API_KEY")
if not api_key:
    # Agar local PC par chal rahe hain, to .env se key load karo
    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.environ.get("GROQ_API_KEY")

if not api_key:
    # Agar phir bhi na mile to error do
    raise ValueError("❌ GROQ_API_KEY missing! .env ya Streamlit Secrets check karein.")

client = Groq(api_key=api_key)

CODE_PROMPT = """Tum ek expert robotics engineer ho. Project: "{project}"
Board: {board} | Components: {components} | Libraries: {libraries}

PDF se extra details:
{pdf_details}

Ye 5 cheezein do (Roman Urdu comments me):

## 1. COMPONENTS (table: Item | Qty | Price PKR)
## 2. PIN CONNECTIONS (table: Board Pin | Component | Wire Color)
## 3. COMPLETE CODE (Arduino/C++ code)
## 4. LIBRARY INSTALL (step-by-step)
## 5. TROUBLESHOOTING (5 common errors + fix)
"""

def generate_full_project(project_name: str) -> dict:
    ctx = get_project_context(project_name)
    if not ctx["found"]:
        return {
            "success": False,
            "message": f"Project nahi mila. Available: {ctx['available'][:5]}",
        }

    prompt = CODE_PROMPT.format(
        project=ctx["project"],
        board=ctx["board"],
        components=ctx["components"],
        libraries=ctx["libraries"],
        pdf_details=ctx["pdf_details"][:3000],
    )

    print(f"⏳ Groq se code generate ho raha hai...")
    
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": "You are an expert robotics engineer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=3000,
        )
        
        print(f"✅ Success! Code generate ho gaya.")
        
        return {
            "success": True,
            "project": ctx["project"],
            "id": ctx["id"],
            "board": ctx["board"],
            "full_response": response.choices[0].message.content,
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"❌ Groq API Error: {e}"
        }
