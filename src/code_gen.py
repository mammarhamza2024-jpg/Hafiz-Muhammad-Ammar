"""Code Generator: Groq (Free) se complete project generate karwao"""
import os
import streamlit as st
from groq import Groq
from .loader import get_project_context

# --- API KEY FIX ---
try:
    if "GROQ_API_KEY" in st.secrets:
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

api_key = os.environ.get("GROQ_API_KEY")
if not api_key:
    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.environ.get("GROQ_API_KEY")

if not api_key:
    raise ValueError("❌ GROQ_API_KEY missing! .env ya Streamlit Secrets check karein.")

client = Groq(api_key=api_key)

# --- STRICT PROMPT ---
CODE_PROMPT = """Tum ek expert robotics engineer ho. User ne ye project maanga hai: "{project}"
Board: {board} | Components: {components} | Libraries: {libraries}

**ZAROORI HIDAYAT (STRICT RULES):**
1. User ne jo bhi likha hai, usko ek **ROBOTICS PROJECT** hi samjho. 
2. Agar "LFR" likha hai to iska matlab **Line Following Robot** hai. Isko kabhi bhi Linear Fractional Representation mat samjhna.
3. **Sirf Project ka Code, Components, Pin Connections, aur Troubleshooting do.** Koi theory, maths, ya advanced control system ki baatein mat likho.
4. Code me Roman Urdu comments zaroor likhein.

PDF se extra details:
{pdf_details}

Ye 5 cheezein do (Roman Urdu me):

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
                {"role": "system", "content": "You are an expert robotics engineer. You only provide robotics project code and components. You NEVER write theoretical math or control theory unless specifically asked. 'LFR' always means Line Following Robot."},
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
