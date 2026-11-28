
import streamlit as st
from src.agent import run_agent
import json

# Page config
st.set_page_config(page_title="RoboMentor AI", page_icon="🤖", layout="wide")

# Custom CSS for Dark Theme
st.markdown("""
<style>
    .stApp { background-color: #0f172a; color: #e2e8f0; }
    h1, h2, h3 { color: #38bdf8 !important; }
    .stButton>button { background-color: #1e293b; color: #e2e8f0; border: 1px solid #334155; border-radius: 8px; }
    .stButton>button:hover { border-color: #38bdf8; color: #38bdf8; }
    .stTextInput>div>div>input { background-color: #1e293b; color: #fff; border: 1px solid #334155; }
    .stMarkdown { color: #e2e8f0; }
    .css-1d391kg { background-color: #111827; }
</style>
""", unsafe_allow_html=True)

st.title("🤖 RoboMentor AI")
st.markdown("Your AI-powered robotics learning assistant.")

# Sidebar for History
st.sidebar.title("⚙️ Menu")
if "history" not in st.session_state:
    st.session_state.history = []

if st.sidebar.button("🗑️ Clear History"):
    st.session_state.history = []
    st.rerun()

st.sidebar.markdown("### Recent Chats")
for item in st.session_state.history:
    if st.sidebar.button(f"💬 {item['project']}", key=f"hist_{item['project']}"):
        st.session_state.current_project = item['project']
        st.session_state.show_chat = True

# Board & Project Data
if "current_board" not in st.session_state:
    st.session_state.current_board = None
if "current_category" not in st.session_state:
    st.session_state.current_category = None
if "show_chat" not in st.session_state:
    st.session_state.show_chat = False
if "current_project" not in st.session_state:
    st.session_state.current_project = ""

projects_data = {
    "Arduino": {
        "LED & Basics": ["LED Blinking", "Traffic Light", "LED Chaser", "RGB LED"],
        "Sensors": ["Distance Meter", "Temperature Monitor", "Humidity Sensor", "Gas Detector"],
        "Robotics": ["Obstacle Robot", "Bluetooth Car", "Line Follower", "PID LFR"]
    },
    "ESP32": {
        "LED & Basics": ["ESP32 LED Blink", "WiFi LED", "BLE LED", "WS2812B Strip"],
        "Sensors": ["ESP32 Temp", "Distance Meter", "Water Level", "PIR Motion"],
        "Robotics": ["ESP32 Car", "Line Follower", "Robotic Arm", "GPS Nav"]
    },
    "ESP32-CAM": {
        "Camera": ["Photo Capture", "Live Video", "Time-Lapse", "Web Viewer"],
        "Security": ["Motion Cam", "Smart Doorbell", "Package Cam", "Visitor Capture"],
        "Vision AI": ["Face Detection", "Color Recognition", "QR Scanner", "Object Detection"]
    },
    "Raspberry Pi": {
        "GPIO Basics": ["LED Blink", "Traffic Light", "Push Button", "Buzzer Alarm"],
        "Sensors": ["Temp Monitor", "Humidity", "Soil Moisture", "Gas Sensor"],
        "Robotics": ["Pi Robot", "WiFi Car", "Bluetooth Bot", "Robotic Arm"]
    }
}

# If Chat is Active
if st.session_state.show_chat:
    if st.button("← Back to Home"):
        st.session_state.show_chat = False
        st.session_state.current_project = ""
        st.rerun()
    
    st.subheader(f"🛠️ {st.session_state.current_project}")
    
    with st.spinner("Generating Code..."):
        result = run_agent(st.session_state.current_project, verbose=False)
        
        if result.get("success"):
            st.markdown(result["code_and_guide"])
            
            col1, col2 = st.columns(2)
            with col1:
                if result.get("tutorial_3d"):
                    st.markdown(f"[🎬 Open 3D Tutorial](/{'static/' + result['tutorial_3d']})")
            with col2:
                st.download_button(
                    label="📥 Download Code",
                    data=result["code_and_guide"],
                    file_name=f"{st.session_state.current_project.replace(' ', '_')}_code.txt",
                    mime="text/plain"
                )
            
            # Save to history
            if not any(d['project'] == st.session_state.current_project for d in st.session_state.history):
                st.session_state.history.append({"project": st.session_state.current_project, "data": result})
        else:
            st.error(result.get("message"))
            
    st.stop()

# If No Board Selected (Home Page)
if not st.session_state.current_board:
    st.markdown("### Select Your Board")
    cols = st.columns(2)
    boards = list(projects_data.keys())
    
    for i, board in enumerate(boards):
        with cols[i % 2]:
            if st.button(f"🔌 {board} Projects", use_container_width=True):
                st.session_state.current_board = board
                st.session_state.current_category = list(projects_data[board].keys())[0]
                st.rerun()

# If Board Selected (Show Categories & Projects)
else:
    if st.button("← Back to Boards"):
        st.session_state.current_board = None
        st.session_state.current_category = None
        st.rerun()
    
    st.subheader(f"{st.session_state.current_board} Projects")
    
    # Categories
    categories = list(projects_data[st.session_state.current_board].keys())
    cat_cols = st.columns(len(categories))
    for i, cat in enumerate(categories):
        with cat_cols[i]:
            if st.button(cat, use_container_width=True):
                st.session_state.current_category = cat
                st.rerun()
                
    st.divider()
    
    # Projects Grid
    if st.session_state.current_category:
        proj_list = projects_data[st.session_state.current_board][st.session_state.current_category]
        proj_cols = st.columns(2)
        for i, proj in enumerate(proj_list):
            with proj_cols[i % 2]:
                if st.button(f"📦 {proj}", use_container_width=True):
                    st.session_state.current_project = proj
                    st.session_state.show_chat = True
                    st.rerun()
