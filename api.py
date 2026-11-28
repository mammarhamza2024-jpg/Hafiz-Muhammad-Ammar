from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
import os
from src.agent import run_agent

app = FastAPI(title="RoboMentor AI")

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
        <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #0f172a; color: #e2e8f0; display: flex; height: 100vh; overflow: hidden; }
            
            /* Sidebar */
            #sidebar { width: 260px; background: #111827; border-right: 1px solid #1f2937; display: flex; flex-direction: column; transition: 0.3s; }
            .sidebar-header { padding: 20px; border-bottom: 1px solid #1f2937; }
            .new-chat-btn { width: 100%; padding: 12px; background: #38bdf8; color: #0f172a; border: none; border-radius: 8px; font-weight: bold; cursor: pointer; font-size: 15px; transition: 0.3s; display: flex; align-items: center; justify-content: center; gap: 8px;}
            .new-chat-btn:hover { background: #0ea5e9; }
            #history-list { flex: 1; overflow-y: auto; padding: 10px; }
            .history-item { padding: 12px; margin-bottom: 5px; border-radius: 6px; cursor: pointer; font-size: 14px; color: #9ca3af; transition: 0.2s; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; display: flex; align-items: center; gap: 10px;}
            .history-item:hover { background: #1f2937; color: #fff; }
            .history-item.active { background: #1f2937; color: #38bdf8; border-left: 3px solid #38bdf8; }
            .clear-btn { background: transparent; color: #ef4444; border: none; padding: 10px; cursor: pointer; font-size: 13px; width: 100%; text-align: left;}
            .clear-btn:hover { color: #dc2626; }

            /* Main Chat Area */
            #main-chat { flex: 1; display: flex; flex-direction: column; position: relative; background: #0f172a; }
            .top-header { padding: 15px 30px; border-bottom: 1px solid #1f2937; background: rgba(15, 23, 42, 0.9); backdrop-filter: blur(10px); position: absolute; top: 0; width: 100%; z-index: 10; display: flex; justify-content: space-between; align-items: center;}
            .top-header h2 { color: #38bdf8; font-size: 18px; }
            
            /* Chat Container */
            #chat-container { flex: 1; overflow-y: auto; padding: 80px 20px 120px 20px; display: flex; flex-direction: column; gap: 20px; }
            
            .message { max-width: 800px; width: 100%; margin: 0 auto; display: flex; gap: 15px; }
            .avatar { width: 35px; height: 35px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 18px; flex-shrink: 0; }
            .avatar.user { background: #3b82f6; }
            .avatar.bot { background: #10b981; }
            
            .msg-content { background: #1e293b; padding: 15px 20px; border-radius: 12px; border-top-left-radius: 2px; flex: 1; overflow-x: auto; line-height: 1.6; }
            .message.user .msg-content { background: #1e293b; border-top-left-radius: 12px; border-top-right-radius: 2px; }
            
            /* Markdown Styling */
            .markdown-body h2 { color: #38bdf8; border-bottom: 1px solid #334155; padding-bottom: 5px; margin-top: 20px; }
            .markdown-body table { width: 100%; border-collapse: collapse; margin: 15px 0; background: #0f172a; border-radius: 8px; overflow: hidden; font-size: 14px;}
            .markdown-body th, .markdown-body td { padding: 10px; text-align: left; border-bottom: 1px solid #334155; }
            .markdown-body th { background: #1e293b; color: #38bdf8; }
            .markdown-body tr:hover { background: #334155; }
            
            .code-container { position: relative; background: #0b1120; border-radius: 8px; margin: 15px 0; border: 1px solid #334155; }
            .code-header { background: #1e293b; padding: 8px 15px; display: flex; justify-content: space-between; align-items: center; border-radius: 8px 8px 0 0; font-size: 12px; color: #94a3b8; }
            .copy-btn { background: #3b82f6; color: white; border: none; padding: 5px 10px; border-radius: 4px; cursor: pointer; font-size: 12px; font-weight: bold; transition: 0.2s; }
            .copy-btn:hover { background: #2563eb; }
            .copy-btn.copied { background: #22c55e; }
            pre { margin: 0; padding: 15px; overflow-x: auto; color: #a78bfa; font-family: 'Courier New', monospace; font-size: 14px; }
            
            .btn-3d { display: inline-block; margin-top: 10px; padding: 8px 16px; background: #22c55e; color: white; text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 14px; margin-right: 10px; }
            .btn-download { display: inline-block; margin-top: 10px; padding: 8px 16px; background: #3b82f6; color: white; text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 14px; }
            
            /* Welcome Screen */
            #welcome-screen { display: flex; flex-direction: column; align-items: center; justify-content: flex-start; height: 100%; text-align: center; overflow-y: auto; padding-top: 20px; padding-bottom: 30px;}
            #welcome-screen h1 { color: #38bdf8; font-size: 32px; margin-bottom: 10px; }
            #welcome-screen p { color: #94a3b8; font-size: 16px; margin-bottom: 20px;}

            /* Back Button */
            .back-btn { display: none; align-items: center; gap: 5px; background: transparent; color: #38bdf8; border: none; font-size: 14px; cursor: pointer; margin-bottom: 15px; font-weight: bold; }
            .back-btn:hover { text-decoration: underline; }

            /* Board Grid */
            .board-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 15px; width: 100%; max-width: 800px; padding: 0 20px; margin-bottom: 30px;}
            .board-card { background: #1e293b; padding: 20px; border-radius: 12px; cursor: pointer; transition: 0.2s; text-align: center; border: 1px solid #334155; }
            .board-card:hover { background: #334155; border-color: #38bdf8; transform: translateY(-2px); }
            .board-card .icon { font-size: 30px; margin-bottom: 10px; }
            .board-card h3 { color: #38bdf8; font-size: 16px; margin-bottom: 5px; }
            .board-card p { font-size: 12px; color: #94a3b8; margin: 0; }

            /* Category Buttons */
            .category-container { display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; max-width: 800px; margin-bottom: 20px; padding: 0 20px;}
            .cat-btn { padding: 8px 16px; background: #1e293b; color: #e2e8f0; border: 1px solid #334155; border-radius: 20px; cursor: pointer; font-size: 13px; font-weight: bold; transition: 0.3s; }
            .cat-btn:hover { background: #334155; border-color: #38bdf8; }
            .cat-btn.active { background: #38bdf8; color: #0f172a; border-color: #38bdf8; }

            /* Project Grid */
            .project-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 15px; width: 100%; max-width: 800px; padding: 0 20px; }
            .project-card { background: #1e293b; padding: 12px 15px; border-radius: 8px; cursor: pointer; transition: 0.2s; text-align: left; border: 1px solid #334155; display: flex; align-items: center; gap: 10px;}
            .project-card:hover { background: #334155; border-color: #38bdf8; transform: translateY(-2px); }
            .project-card .icon { font-size: 20px; }
            .project-card .text { display: flex; flex-direction: column;}
            .project-card h3 { color: #38bdf8; font-size: 14px; margin: 0; line-height: 1.2;}
            .project-card p { font-size: 11px; color: #94a3b8; margin: 0; }

            /* Input Area */
            #input-area { position: absolute; bottom: 0; width: 100%; padding: 20px; background: linear-gradient(to top, #0f172a 80%, transparent); }
            .input-wrapper { max-width: 800px; margin: 0 auto; display: flex; gap: 10px; background: #1e293b; padding: 10px; border-radius: 12px; border: 1px solid #334155; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
            input { flex: 1; background: transparent; border: none; color: #fff; font-size: 16px; padding: 10px; outline: none; }
            button.send-btn { background: #38bdf8; color: #0f172a; border: none; border-radius: 8px; padding: 10px 20px; font-weight: bold; cursor: pointer; transition: 0.3s; }
            button.send-btn:hover { background: #0ea5e9; }
            
            .loader-dots { display: none; margin: 0 auto; text-align: center; color: #38bdf8; font-weight: bold; margin-bottom: 15px;}
        </style>
    </head>
    <body>
        <!-- Sidebar -->
        <div id="sidebar">
            <div class="sidebar-header">
                <button class="new-chat-btn" onclick="startNewChat()">+ New Chat</button>
            </div>
            <div id="history-list"></div>
            <button class="clear-btn" onclick="clearAllHistory()">🗑️ Clear All History</button>
        </div>

        <!-- Main Chat -->
        <div id="main-chat">
            <div class="top-header">
                <h2 id="chat-title">🤖 RoboMentor AI</h2>
            </div>
            
            <div id="chat-container">
                <!-- Welcome Screen -->
                <div id="welcome-screen">
                    <h1>🤖 RoboMentor AI</h1>
                    <p>Select your board to explore projects.</p>
                    
                    <!-- 1. BOARD SELECTION -->
                    <div id="board-view">
                        <div class="board-grid">
                            <div class="board-card" onclick="openBoard('arduino')">
                                <div class="icon">🔌</div>
                                <h3>Arduino UNO / Nano</h3>
                                <p>Basic & Intermediate</p>
                            </div>
                            <div class="board-card" onclick="openBoard('esp32')">
                                <div class="icon">📶</div>
                                <h3>ESP32</h3>
                                <p>Wi-Fi, Bluetooth, AI</p>
                            </div>
                            <div class="board-card" onclick="openBoard('esp32cam')">
                                <div class="icon">📷</div>
                                <h3>ESP32-CAM</h3>
                                <p>Camera & Vision</p>
                            </div>
                            <div class="board-card" onclick="openBoard('raspberry')">
                                <div class="icon">🍓</div>
                                <h3>Raspberry Pi</h3>
                                <p>Python & AI Projects</p>
                            </div>
                        </div>
                    </div>

                    <!-- 2. CATEGORIES & PROJECTS (Hidden by default) -->
                    <div id="project-view" style="display: none; width: 100%; flex-direction: column; align-items: center;">
                        <button class="back-btn" onclick="goBackToBoards()">← Back to Boards</button>
                        <div class="category-container" id="category-container"></div>
                        <div class="project-grid" id="project-grid"></div>
                    </div>
                </div>
            </div>
            
            <div class="loader-dots" id="loader">RoboMentor is typing...</div>

            <div id="input-area">
                <div class="input-wrapper">
                    <input type="text" id="projectName" placeholder="Message RoboMentor AI..." onkeypress="if(event.key === 'Enter') generate()">
                    <button class="send-btn" onclick="generate()">Send</button>
                </div>
            </div>
        </div>

        <script>
            let currentChatId = Date.now().toString();
            let currentMessages = [];
            let currentBoard = '';
            let currentCategory = '';

            // --- PROJECTS DATA (20 Projects per Board) ---
            const projectsData = {
                arduino: {
                    part1: [
                        { name: "LED Blinking Project", icon: "💡" },
                        { name: "Traffic Light Controller", icon: "🚦" },
                        { name: "Automatic Street Light", icon: "🌃" },
                        { name: "LED Chaser", icon: "✨" },
                        { name: "RGB LED Color Controller", icon: "🌈" },
                        { name: "Police Light Simulator", icon: "🚨" },
                        { name: "Touch Sensor LED", icon: "👆" },
                        { name: "Sound Activated LED", icon: "🔊" },
                        { name: "7-Segment Display Counter", icon: "🔢" },
                        { name: "Digital Dice", icon: "🎲" }
                    ],
                    part2: [
                        { name: "Ultrasonic Distance Meter", icon: "📏" },
                        { name: "Digital Temperature Monitor", icon: "🌡️" },
                        { name: "Humidity Monitoring System", icon: "💧" },
                        { name: "Rain Detection System", icon: "🌧️" },
                        { name: "Soil Moisture Detector", icon: "🌱" },
                        { name: "Gas Leakage Detector", icon: "☁️" },
                        { name: "Flame Detection Alarm", icon: "🔥" },
                        { name: "Light Intensity Meter", icon: "☀️" },
                        { name: "IR Obstacle Detector", icon: "🚧" },
                        { name: "Water Level Indicator", icon: "🌊" }
                    ],
                    part3: [
                        { name: "Basic Obstacle Avoiding Robot", icon: "🤖" },
                        { name: "Bluetooth Controlled Robot", icon: "🚗" },
                        { name: "Line Following Robot", icon: "🏎️" },
                        { name: "PID Line Following Robot", icon: "⚡" },
                        { name: "Robotic Arm", icon: "🦾" },
                        { name: "Maze Solving Robot", icon: "🧩" },
                        { name: "Gesture Controlled Robot", icon: "👋" },
                        { name: "Voice Controlled Robot", icon: "🎙️" },
                        { name: "Smartphone Controlled Car", icon: "📱" },
                        { name: "Four-Wheel Robot", icon: "🚜" }
                    ],
                    part4: [
                        { name: "Bluetooth Home Automation", icon: "🏠" },
                        { name: "Wi-Fi Home Automation", icon: "🌐" },
                        { name: "Automatic Room Light", icon: "💡" },
                        { name: "RFID Door Access System", icon: "🔐" },
                        { name: "Password Based Door Lock", icon: "🔑" },
                        { name: "Smart Dustbin", icon: "🗑️" },
                        { name: "Automatic Plant Watering", icon: "🌱" },
                        { name: "Smart Irrigation System", icon: "🌾" },
                        { name: "Weather Monitoring Station", icon: "☁️" },
                        { name: "Air Quality Monitor", icon: "🌬️" }
                    ]
                },
                esp32: {
                    part1: [
                        { name: "ESP32 LED Blinking", icon: "💡" },
                        { name: "Wi-Fi Controlled LED", icon: "📶" },
                        { name: "Bluetooth LED Controller", icon: "📱" },
                        { name: "RGB LED Controller", icon: "🌈" },
                        { name: "WS2812B LED Strip", icon: "✨" },
                        { name: "Music Reactive LED", icon: "🎵" },
                        { name: "Touch Sensor LED", icon: "👆" },
                        { name: "PWM LED Brightness", icon: "🔆" },
                        { name: "Multiple LED Animation", icon: "🎬" },
                        { name: "OLED Display with ESP32", icon: "🖥️" }
                    ],
                    part2: [
                        { name: "ESP32 Temperature Monitor", icon: "🌡️" },
                        { name: "Humidity Monitoring", icon: "💧" },
                        { name: "Ultrasonic Distance Meter", icon: "📏" },
                        { name: "Water Level Monitoring", icon: "🌊" },
                        { name: "Soil Moisture Monitor", icon: "🌱" },
                        { name: "Rain Detection System", icon: "🌧️" },
                        { name: "Gas Detection Monitor", icon: "☁️" },
                        { name: "Air Quality Monitoring", icon: "🌬️" },
                        { name: "Light Intensity Monitor", icon: "☀️" },
                        { name: "PIR Motion Detection", icon: "🏃" }
                    ],
                    part3: [
                        { name: "ESP32 Obstacle Robot", icon: "🤖" },
                        { name: "ESP32 Bluetooth Robot Car", icon: "🚗" },
                        { name: "Wi-Fi Controlled Robot", icon: "🎮" },
                        { name: "ESP32 Line Following Robot", icon: "🏎️" },
                        { name: "PID Line Following Robot", icon: "⚡" },
                        { name: "ESP32 Gesture Controlled Robot", icon: "👋" },
                        { name: "ESP32 Voice Controlled Robot", icon: "🎙️" },
                        { name: "ESP32 Smart Robot Car", icon: "🚙" },
                        { name: "ESP32 Four-Wheel Robot", icon: "🚜" },
                        { name: "ESP32 Self-Balancing Robot", icon: "⚖️" }
                    ],
                    part4: [
                        { name: "ESP32 Web Server", icon: "🌐" },
                        { name: "ESP32 Home Automation", icon: "🏠" },
                        { name: "Smart Light Controller", icon: "💡" },
                        { name: "Smart Fan Controller", icon: "🌀" },
                        { name: "Wi-Fi Weather Station", icon: "☁️" },
                        { name: "Mobile App Controller", icon: "📱" },
                        { name: "ESP32 MQTT Smart Home", icon: "📡" },
                        { name: "Telegram Bot", icon: "💬" },
                        { name: "ESP32 IoT Dashboard", icon: "📊" },
                        { name: "Smart Energy Monitor", icon: "⚡" }
                    ]
                },
                esp32cam: {
                    part1: [
                        { name: "ESP32-CAM Photo Capture", icon: "📸" },
                        { name: "Wi-Fi Live Video Streaming", icon: "🎥" },
                        { name: "Time-Lapse Camera", icon: "⏱️" },
                        { name: "Motion Activated Photography", icon: "🏃" },
                        { name: "Web-Based Camera Viewer", icon: "🌐" },
                        { name: "Wireless Monitoring Camera", icon: "📡" },
                        { name: "Remote Camera Controller", icon: "🎮" },
                        { name: "Night Vision Camera", icon: "🌙" },
                        { name: "Interval Photography System", icon: "📷" },
                        { name: "Automatic Photo Capture", icon: "🤖" }
                    ],
                    part2: [
                        { name: "Motion Detection Camera", icon: "🚨" },
                        { name: "Smart Door Viewer", icon: "🚪" },
                        { name: "Smart Doorbell Camera", icon: "🔔" },
                        { name: "Remote Property Monitoring", icon: "🏠" },
                        { name: "Package Arrival Camera", icon: "📦" },
                        { name: "Workshop Monitoring Camera", icon: "🛠️" },
                        { name: "Garage Monitoring Camera", icon: "🚗" },
                        { name: "Window Activity Monitor", icon: "🪟" },
                        { name: "Visitor Photo Capture", icon: "👤" },
                        { name: "Wi-Fi Camera Notification", icon: "📱" }
                    ],
                    part3: [
                        { name: "Face Detection System", icon: "👤" },
                        { name: "Face Recognition Demo", icon: "🧑" },
                        { name: "Color Recognition System", icon: "🎨" },
                        { name: "QR Code Scanner", icon: "🔳" },
                        { name: "Object Detection Demo", icon: "🎯" },
                        { name: "Image Classification Demo", icon: "🖼️" },
                        { name: "Smile Detection Demo", icon: "😊" },
                        { name: "Eye Detection Demo", icon: "👁️" },
                        { name: "Barcode Scanner", icon: "📊" },
                        { name: "Shape Recognition System", icon: "🔺" }
                    ],
                    part4: [
                        { name: "ESP32-CAM Wi-Fi Robot Car", icon: "🚗" },
                        { name: "Color Following Robot", icon: "🌈" },
                        { name: "Object Tracking Robot", icon: "👀" },
                        { name: "Camera-Controlled Robotic Arm", icon: "🦾" },
                        { name: "QR Code Guided Robot", icon: "🔳" },
                        { name: "ESP32-CAM Smart Robot", icon: "🤖" },
                        { name: "Camera-Based Parking Robot", icon: "🅿️" },
                        { name: "Wireless Camera Rover", icon: "🚙" },
                        { name: "Gesture Recognition Robot", icon: "👋" },
                        { name: "Visual Target Tracking", icon: "🎯" }
                    ]
                },
                raspberry: {
                    part1: [
                        { name: "LED Blinking System", icon: "💡" },
                        { name: "Traffic Light Controller", icon: "🚦" },
                        { name: "Push Button LED Control", icon: "🔘" },
                        { name: "RGB LED Controller", icon: "🌈" },
                        { name: "Buzzer Alarm System", icon: "🔔" },
                        { name: "Motion Detection LED", icon: "🏃" },
                        { name: "PWM LED Brightness", icon: "🔆" },
                        { name: "Digital Counter", icon: "🔢" },
                        { name: "Temperature Monitor", icon: "🌡️" },
                        { name: "Smart Switch", icon: "🔌" }
                    ],
                    part2: [
                        { name: "Ultrasonic Distance Meter", icon: "📏" },
                        { name: "Digital Temperature Monitor", icon: "🌡️" },
                        { name: "Humidity Monitoring Station", icon: "💧" },
                        { name: "Soil Moisture Monitoring", icon: "🌱" },
                        { name: "Rain Detection System", icon: "🌧️" },
                        { name: "Gas Sensor Monitoring", icon: "☁️" },
                        { name: "Air Quality Monitor", icon: "🌬️" },
                        { name: "Water Level Monitoring", icon: "🌊" },
                        { name: "PIR Motion Detector", icon: "🏃" },
                        { name: "Light Intensity Monitor", icon: "☀️" }
                    ],
                    part3: [
                        { name: "Raspberry Pi Obstacle Robot", icon: "🤖" },
                        { name: "Wi-Fi Controlled Robot Car", icon: "🚗" },
                        { name: "Bluetooth Controlled Robot", icon: "📱" },
                        { name: "Line Following Robot", icon: "🏎️" },
                        { name: "Raspberry Pi Robotic Arm", icon: "🦾" },
                        { name: "Pick and Place Robot", icon: "🤏" },
                        { name: "Maze Solving Robot", icon: "🧩" },
                        { name: "Autonomous Navigation", icon: "🗺️" },
                        { name: "Smart Delivery Robot", icon: "🚚" },
                        { name: "Gesture Controlled Robot", icon: "👋" }
                    ],
                    part4: [
                        { name: "Face Detection System", icon: "👤" },
                        { name: "Object Recognition System", icon: "🎯" },
                        { name: "Color Detection Robot", icon: "🎨" },
                        { name: "Real-Time Object Tracking", icon: "👀" },
                        { name: "AI Voice Assistant", icon: "🎙️" },
                        { name: "Smart Vision Robot", icon: "🤖" },
                        { name: "Face Recognition Attendance", icon: "📋" },
                        { name: "Hand Gesture Recognition", icon: "✋" },
                        { name: "AI Camera Monitoring", icon: "📷" },
                        { name: "People Counting System", icon: "🔢" }
                    ]
                }
            };

            const categoriesData = {
                arduino: [
                    { key: "part1", name: "1. LED & Basics" },
                    { key: "part2", name: "2. Sensors" },
                    { key: "part3", name: "3. Robotics" },
                    { key: "part4", name: "4. Home Automation" }
                ],
                esp32: [
                    { key: "part1", name: "1. LED & Basics" },
                    { key: "part2", name: "2. Sensors" },
                    { key: "part3", name: "3. Robotics" },
                    { key: "part4", name: "4. Wi-Fi & IoT" }
                ],
                esp32cam: [
                    { key: "part1", name: "1. Camera & Photo" },
                    { key: "part2", name: "2. Security" },
                    { key: "part3", name: "3. Face & Vision" },
                    { key: "part4", name: "4. Robot Vision" }
                ],
                raspberry: [
                    { key: "part1", name: "1. Basic GPIO" },
                    { key: "part2", name: "2. Sensors" },
                    { key: "part3", name: "3. Robotics" },
                    { key: "part4", name: "4. AI & Vision" }
                ]
            };

            document.addEventListener("DOMContentLoaded", () => {
                loadHistory();
            });

            // --- NAVIGATION LOGIC ---
            function openBoard(board) {
                currentBoard = board;
                document.getElementById('board-view').style.display = 'none';
                document.getElementById('project-view').style.display = 'flex';

                const catContainer = document.getElementById('category-container');
                catContainer.innerHTML = "";
                
                categoriesData[board].forEach((cat, index) => {
                    const btn = document.createElement('button');
                    btn.className = "cat-btn" + (index === 0 ? " active" : "");
                    btn.innerText = cat.name;
                    btn.onclick = () => loadCategory(cat.key, btn);
                    catContainer.appendChild(btn);
                });

                loadCategory(categoriesData[board][0].key, document.querySelector('.cat-btn'));
            }

            function goBackToBoards() {
                document.getElementById('project-view').style.display = 'none';
                document.getElementById('board-view').style.display = 'block';
            }

            function loadCategory(partKey, btnElement) {
                currentCategory = partKey;
                document.querySelectorAll('.cat-btn').forEach(btn => btn.classList.remove('active'));
                if(btnElement) btnElement.classList.add('active');

                const grid = document.getElementById('project-grid');
                grid.innerHTML = "";
                
                let projects = projectsData[currentBoard][partKey] || [];
                projects.forEach(proj => {
                    const card = document.createElement('div');
                    card.className = 'project-card';
                    card.onclick = () => quickSearch(proj.name);
                    card.innerHTML = `
                        <div class="icon">${proj.icon}</div>
                        <div class="text">
                            <h3>${proj.name}</h3>
                            <p>${currentBoard.toUpperCase()} Project</p>
                        </div>
                    `;
                    grid.appendChild(card);
                });
            }

            // --- MARKDOWN & COPY LOGIC ---
            function formatMarkdown(text) {
                let html = marked.parse(text);
                html = html.replace(/<pre><code(.*?)>([\s\S]*?)<\/code><\/pre>/g, function(match, attrs, code) {
                    return `
                    <div class="code-container">
                        <div class="code-header">
                            <span>Code</span>
                            <button class="copy-btn" onclick="copyCode(this)">📋 Copy</button>
                        </div>
                        <pre><code${attrs}>${code}</code></pre>
                    </div>`;
                });
                return html;
            }

            function copyCode(btn) {
                const codeText = btn.closest('.code-container').querySelector('code').innerText;
                navigator.clipboard.writeText(codeText).then(() => {
                    btn.innerText = "✅ Copied!";
                    btn.classList.add('copied');
                    setTimeout(() => { btn.innerText = "📋 Copy"; btn.classList.remove('copied'); }, 2000);
                });
            }

            function quickSearch(projectName) {
                document.getElementById('projectName').value = projectName;
                generate();
            }

            // --- CHAT LOGIC ---
            async function generate() {
                const inputField = document.getElementById('projectName');
                const project = inputField.value.trim();
                const chatContainer = document.getElementById('chat-container');
                const loader = document.getElementById('loader');
                const welcome = document.getElementById('welcome-screen');
                
                if (!project) return;

                if (welcome) welcome.style.display = 'none';
                inputField.value = ''; 
                
                appendMessage('user', project);
                currentMessages.push({ sender: 'user', text: project });
                loader.style.display = 'block';
                chatContainer.scrollTop = chatContainer.scrollHeight;

                try {
                    const response = await fetch('/api/generate?project=' + encodeURIComponent(project));
                    const data = await response.json();
                    
                    loader.style.display = 'none';
                    
                    if (data.success) {
                        appendBotMessage(data);
                        currentMessages.push({ sender: 'bot', data: data });
                        
                        if(currentMessages.length === 2) {
                            document.getElementById("chat-title").innerText = "🤖 " + (data.project || project);
                        }
                        saveCurrentSession();
                    } else {
                        appendMessage('bot', "<h2>❌ Error</h2><p>" + data.message + "</p>");
                    }
                } catch (error) {
                    loader.style.display = 'none';
                    appendMessage('bot', "<h2>❌ Network Error</h2><p>" + error + "</p>");
                }
            }

            function appendMessage(sender, text) {
                const chatContainer = document.getElementById('chat-container');
                const msgDiv = document.createElement('div');
                msgDiv.className = `message ${sender}`;
                
                let avatar = sender === 'user' ? '👤' : '🤖';
                let formattedText = sender === 'bot' ? formatMarkdown(text) : text;
                
                msgDiv.innerHTML = `
                    <div class="avatar ${sender}">${avatar}</div>
                    <div class="msg-content markdown-body">${formattedText}</div>
                `;
                chatContainer.appendChild(msgDiv);
                chatContainer.scrollTop = chatContainer.scrollHeight;
            }

            function appendBotMessage(data) {
                const chatContainer = document.getElementById('chat-container');
                const msgDiv = document.createElement('div');
                msgDiv.className = `message bot`;
                
                let extra_html = "";
                if (data.tutorial_3d) {
                    extra_html += `<a href="/static/${data.tutorial_3d}" target="_blank" class="btn-3d">🎬 3D Tutorial</a> `;
                }
                if (data.type !== "general") {
                    let encodedCode = encodeURIComponent(data.code_and_guide);
                    let projectName = encodeURIComponent(data.project);
                    extra_html += `<a href="/api/download?project=${projectName}&code=${encodedCode}" class="btn-download">📥 Download Code</a>`;
                }

                let content = data.type === "general" 
                    ? formatMarkdown(data.code_and_guide) 
                    : formatMarkdown(data.code_and_guide) + "<br><br>" + extra_html;

                msgDiv.innerHTML = `
                    <div class="avatar bot">🤖</div>
                    <div class="msg-content markdown-body">${content}</div>
                `;
                chatContainer.appendChild(msgDiv);
                chatContainer.scrollTop = chatContainer.scrollHeight;
            }

            // --- HISTORY LOGIC ---
            function saveCurrentSession() {
                let allChats = JSON.parse(localStorage.getItem("roboAllChats")) || {};
                let title = "New Chat";
                if(currentMessages.length > 0) {
                    let firstMsg = currentMessages.find(m => m.sender === 'user');
                    if(firstMsg) title = firstMsg.text;
                }

                allChats[currentChatId] = {
                    id: currentChatId,
                    title: title,
                    messages: currentMessages,
                    timestamp: Date.now()
                };
                
                localStorage.setItem("roboAllChats", JSON.stringify(allChats));
                renderHistoryList();
            }

            function renderHistoryList() {
                const list = document.getElementById("history-list");
                list.innerHTML = "";
                let allChats = JSON.parse(localStorage.getItem("roboAllChats")) || {};
                let chatArray = Object.values(allChats).sort((a, b) => b.timestamp - a.timestamp);

                if (chatArray.length === 0) {
                    list.innerHTML = "<p style='text-align:center; font-size:12px; padding:10px; color:#6b7280;'>No history yet.</p>";
                    return;
                }

                chatArray.forEach((chat) => {
                    const div = document.createElement("div");
                    div.className = "history-item";
                    if(chat.id === currentChatId) div.classList.add("active");
                    div.innerHTML = `💬 <span style="overflow:hidden; text-overflow:ellipsis;">${chat.title}</span>`;
                    div.onclick = () => loadChatSession(chat.id);
                    list.appendChild(div);
                });
            }

            function startNewChat() {
                currentChatId = Date.now().toString();
                currentMessages = [];
                
                document.getElementById("chat-container").innerHTML = `
                    <div id="welcome-screen">
                        <h1>🤖 RoboMentor AI</h1>
                        <p>Select your board to explore projects.</p>
                        
                        <div id="board-view">
                            <div class="board-grid">
                                <div class="board-card" onclick="openBoard('arduino')">
                                    <div class="icon">🔌</div>
                                    <h3>Arduino UNO / Nano</h3>
                                    <p>Basic & Intermediate</p>
                                </div>
                                <div class="board-card" onclick="openBoard('esp32')">
                                    <div class="icon">📶</div>
                                    <h3>ESP32</h3>
                                    <p>Wi-Fi, Bluetooth, AI</p>
                                </div>
                                <div class="board-card" onclick="openBoard('esp32cam')">
                                    <div class="icon">📷</div>
                                    <h3>ESP32-CAM</h3>
                                    <p>Camera & Vision</p>
                                </div>
                                <div class="board-card" onclick="openBoard('raspberry')">
                                    <div class="icon">🍓</div>
                                    <h3>Raspberry Pi</h3>
                                    <p>Python & AI Projects</p>
                                </div>
                            </div>
                        </div>

                        <div id="project-view" style="display: none; width: 100%; flex-direction: column; align-items: center;">
                            <button class="back-btn" onclick="goBackToBoards()">← Back to Boards</button>
                            <div class="category-container" id="category-container"></div>
                            <div class="project-grid" id="project-grid"></div>
                        </div>
                    </div>
                `;
                
                document.getElementById("chat-title").innerText = "🤖 RoboMentor AI";
                document.getElementById("projectName").value = "";
                renderHistoryList();
            }

            function loadChatSession(chatId) {
                let allChats = JSON.parse(localStorage.getItem("roboAllChats")) || {};
                let chat = allChats[chatId];
                if(!chat) return;

                currentChatId = chatId;
                currentMessages = chat.messages;

                const container = document.getElementById("chat-container");
                container.innerHTML = ""; 
                document.getElementById("chat-title").innerText = "🤖 " + chat.title;

                chat.messages.forEach(msg => {
                    if(msg.sender === 'user') appendMessage('user', msg.text);
                    else if(msg.sender === 'bot') appendBotMessage(msg.data);
                });

                renderHistoryList();
            }

            function clearAllHistory() {
                if(confirm("Kya aap sach me saari history delete karna chahte hain?")) {
                    localStorage.removeItem("roboAllChats");
                    startNewChat();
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

@app.get("/api/download")
async def download_code(project: str, code: str):
    filename = f"{project.replace(' ', '_')}_code.txt"
    headers = {"Content-Disposition": f"attachment; filename={filename}"}
    return Response(content=code, media_type="text/plain", headers=headers)