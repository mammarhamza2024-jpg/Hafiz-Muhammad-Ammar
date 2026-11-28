"""Agent: Projects + General Chat (Hybrid AI with Auto-Language)"""
from .code_gen import client, CODE_PROMPT
from .diagram import make_pin_diagram, parse_connections_from_ai
from .tutorial import generate_3d_tutorial, make_3d_viewer_html
from .loader import get_project_context

def run_agent(query: str, verbose=True) -> dict:
    if verbose: 
        print(f"\n🤖 Agent: '{query}' pe kaam shuru...")
    
    # 1. Pehle check karein ke kya ye koi project hai?
    ctx = get_project_context(query)
    
    # --- SCENARIO A: PROJECT MIL GAYA ---
    if ctx["found"]:
        if verbose: print(f"   🎯 Project mil gaya: {ctx['project']}")
        
        from .code_gen import generate_full_project
        result = generate_full_project(query)
        if not result["success"]: 
            return result

        ai_text = result["full_response"]
        
        diagram_path = None
        html_path = None
        tutorial_text = ""
        
        try:
            tutorial_text = generate_3d_tutorial(result["project"], result.get("components", ""))
            html_path = make_3d_viewer_html(result["project"], tutorial_text)
            if html_path == "":
                html_path = None
        except Exception as e:
            if verbose: print(f"   ⚠️ 3D Tutorial skip: {e}")

        return {
            "success": True,
            "type": "project",
            "project": result["project"],
            "id": result["id"],
            "board": result["board"],
            "code_and_guide": ai_text,
            "diagram": diagram_path,
            "tutorial_3d": html_path
        }
        
    # --- SCENARIO B: GENERAL SAWAL HAI ---
    else:
        if verbose: print(f"   💬 General sawal lag raha hai. AI se pooch rahe hain...")
        
        # Yahan AI ko strict rules diye ja rahe hain
        general_prompt = f"""User ka sawal: "{query}"

**Sakht Hidayat (Strict Rules):**
1. Sirf sawal ka seedha jawab do. Koi bhookumat (jaise "Answer in English" ya "Example:") mat lagao.
2. Jawab aasan alfaz mein aur points mein do.
3. Zaban khud pehchano: Agar sawal English mein hai to English mein jawab do. Agar Roman Urdu mein hai to Roman Urdu mein jawab do. Jawab ke andar zaban ka naam mat likho.
4. Agar koi tumhara naam ya creator pooche, to batao ke tum **RoboMentor AI** ho aur tumhe **Hafiz Muhammad Ammar** ne banaya hai. Tum ChatGPT ya OpenAI nahi ho."""
        
        try:
            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {"role": "system", "content": "You are RoboMentor AI, a robotics teacher created by Hafiz Muhammad Ammar. Answer exactly what is asked without any extra fluff. Detect language automatically. Never say 'Answer in English/Urdu'."},
                    {"role": "user", "content": general_prompt}
                ],
                temperature=0.3, # Temperature kam kar diya hai taake AI apni marzi se extra na bole
                max_tokens=1500,
            )
            
            return {
                "success": True,
                "type": "general",
                "project": "General Chat",
                "code_and_guide": response.choices[0].message.content,
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"❌ AI Error: {e}"
            } 