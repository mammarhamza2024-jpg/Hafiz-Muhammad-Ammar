"""Code Generator: Groq se complete project generate karwao (100% Free)"""
import os
from groq import Groq
from .loader import get_project_context

# Groq Client setup
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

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

    print(f"⏳ Groq (GPT-OSS) se code generate ho raha hai...")
    
    try:
        # Groq API Call (Naya Free Model)
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b", # <-- Yahan naya model laga diya hai
            messages=[
                {"role": "system", "content": "You are an expert robotics engineer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=3000,
        )
        
        print(f"✅ Success! Groq ne code generate kar diya.")
        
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