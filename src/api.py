from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles # <-- Naya import
import os
from src.agent import run_agent

app = FastAPI(title="RoboMentor AI")

# Static folder ko mount karein (jahan 3D HTML files save hoti hain)
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>RoboMentor AI</title>
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #0f172a; color: #fff; padding: 40px; max-width: 900px; margin: auto; }
            h1 { color: #38bdf8; text-align: center; }
            p { text-align: center; color: #94a3b8; }
            .input-group { display: flex; gap: 10px; margin-top: 30px; }
            input { flex: 1; padding: 15px; border-radius: 8px; border: none; font-size: 16px; outline: none; }
            button { padding: 15px 30px; background: #38bdf8; color: #0f172a; border: none; border-radius: 8px; font-size: 16px; font-weight: bold; cursor: pointer; transition: 0.3s; }
            button:hover { background: #0ea5e9; }
            #output { background: #1e293b; padding: 25px; border-radius: 8px; margin-top: 30px; white-space: pre-wrap; font-family: 'Courier New', Courier, monospace; line-height: 1.5; border-left: 5px solid #38bdf8; display: none; }
            .loader { display: none; text-align: center; margin-top: 20px; color: #38bdf8; font-weight: bold; }
            .btn-3d { display: inline-block; margin-top: 20px; padding: 12px 24px; background: #22c55e; color: white; text-decoration: none; border-radius: 6px; font-weight: bold; transition: 0.3s; }
            .btn-3d:hover { background: #16a34a; }
        </style>
    </head>
    <body>
        <h1>🤖 RoboMentor AI</h1>
        <p>Arduino, ESP32 aur Robotics projects ka code yahan se generate karein</p>
        
        <div class="input-group">
            <input type="text" id="projectName" placeholder="e.g. PID line follower ya 'Arduino kya hai?'" onkeypress="if(event.key === 'Enter') generate()">
            <button onclick="generate()">Generate Code</button>
        </div>
        
        <div id="loader" class="loader">⏳ AI aapka jawab likh raha hai, please wait...</div>
        <div id="output"></div>

        <script>
            async function generate() {
                const project = document.getElementById('projectName').value;
                const outputDiv = document.getElementById('output');
                const loader = document.getElementById('loader');
                
                if (!project) {
                    alert("Pehle project ka naam ya sawal likhein!");
                    return;
                }

                outputDiv.style.display = 'none';
                loader.style.display = 'block';

                try {
                    const response = await fetch('/api/generate?project=' + encodeURIComponent(project));
                    const data = await response.json();
                    
                    loader.style.display = 'none';
                    outputDiv.style.display = 'block';
                    
                    if (data.success) {
                        let extra_html = "";
                        // Agar 3D Tutorial banaya gaya hai to button show karein
                        if (data.tutorial_3d) {
                            extra_html = `<br><br><a href="/static/${data.tutorial_3d}" target="_blank" class="btn-3d">🎬 Open 3D Tutorial</a>`;
                        }

                        if (data.type === "general") {
                            outputDiv.innerHTML = "<h3 style='color:#38bdf8; margin-top:0;'>💬 RoboMentor AI</h3><br>" + data.code_and_guide;
                        } else {
                            outputDiv.innerHTML = "<h3 style='color:#38bdf8; margin-top:0;'>🛠️ " + data.project + "</h3><br>" + data.code_and_guide + extra_html;
                        }
                    } else {
                        outputDiv.textContent = "❌ Error: " + data.message;
                    }
                } catch (error) {
                    loader.style.display = 'none';
                    outputDiv.style.display = 'block';
                    outputDiv.textContent = "❌ Network Error: " + error;
                }
            }
        </script>
    </body>
    </html>
    """

@app.get("/api/generate")
async def generate(project: str):
    try:
        result = run_agent(project, verbose=False)
        return JSONResponse(result)
    except Exception as e:
        return JSONResponse({"success": False, "message": str(e)})