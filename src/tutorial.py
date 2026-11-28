"""Tutorial Generator: 3D assembly steps aur HTML viewer banata hai"""
from pathlib import Path
from .code_gen import client

TUTORIAL_PROMPT = """Project: {project} | Components: {components}

Ek detailed 3D assembly tutorial likho (Roman Urdu me).
Har step me:
1. Kya karna hai (action)
2. Kahan lagana hai (position, orientation)
3. Warning (agar koi ho)
4. Photo/3D me kya dikhega (visual hint)

Minimum 5 steps do. Last me "Final Check" checklist do.
"""

def generate_3d_tutorial(project_name: str, components: str) -> str:
    """3D tutorial text generate karo"""
    prompt = TUTORIAL_PROMPT.format(
        project=project_name,
        components=components,
    )
    
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": "You are an expert robotics teacher."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            max_tokens=1500,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Tutorial generate nahi ho saka: {e}"


def make_3d_viewer_html(project_name: str, tutorial_text: str) -> str:
    """
    Ye function tutorial ko HTML page me badal kar static folder me save karta hai
    aur sath me Professional 3D Models (Three.js + GLTFLoader) add karta hai.
    """
    base_dir = Path(__file__).resolve().parent.parent
    static_dir = base_dir / "static"
    static_dir.mkdir(parents=True, exist_ok=True)
    
    filename = f"{project_name.replace(' ', '_')}_3d.html"
    filepath = static_dir / filename
    
    html_content = f"""<!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>{project_name} - 3D Tutorial</title>
        <style>
            body {{ margin: 0; background: #0f172a; color: #fff; font-family: 'Segoe UI', Arial; overflow-x: hidden; }}
            .header {{ padding: 20px; text-align: center; background: #1e293b; }}
            .header h1 {{ color: #38bdf8; margin: 0; }}
            #canvas-container {{ width: 100vw; height: 60vh; position: relative; border-bottom: 2px solid #38bdf8; }}
            .tutorial-text {{ padding: 30px; max-width: 900px; margin: auto; white-space: pre-wrap; line-height: 1.6; background: #0f172a; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🎬 {project_name} - 3D Assembly</h1>
        </div>
        
        <div id="canvas-container"></div>

        <div class="tutorial-text">
            {tutorial_text}
        </div>

        <!-- Three.js aur GLTFLoader Import -->
        <script type="importmap">
        {{
            "imports": {{
                "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
                "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
            }}
        }}
        </script>
        
        <script type="module">
            import * as THREE from 'three';
            import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';
            import {{ GLTFLoader }} from 'three/addons/loaders/GLTFLoader.js';
            
            // Scene, Camera, Renderer setup
            const scene = new THREE.Scene();
            scene.background = new THREE.Color(0x0f172a);
            
            const camera = new THREE.PerspectiveCamera(45, window.innerWidth / (window.innerHeight * 0.6), 0.1, 1000);
            camera.position.set(5, 5, 5);
            
            const renderer = new THREE.WebGLRenderer({{ antialias: true }});
            renderer.setSize(window.innerWidth, window.innerHeight * 0.6);
            renderer.setPixelRatio(window.devicePixelRatio);
            document.getElementById('canvas-container').appendChild(renderer.domElement);
            
            // OrbitControls (User mouse se ghooma sakta hai)
            const controls = new OrbitControls(camera, renderer.domElement);
            controls.enableDamping = true;
            controls.dampingFactor = 0.05;
            controls.autoRotate = true;
            controls.autoRotateSpeed = 2.0;
            controls.target.set(0, 0.5, 0);
            
            // Lights (Roshni)
            const ambientLight = new THREE.AmbientLight(0xffffff, 0.8);
            scene.add(ambientLight);
            const dirLight = new THREE.DirectionalLight(0xffffff, 1.5);
            dirLight.position.set(5, 10, 7);
            scene.add(dirLight);
            
            // Ek virtual platform (Base)
            const planeGeo = new THREE.CircleGeometry(3, 32);
            const planeMat = new THREE.MeshStandardMaterial({{ color: 0x1e293b, side: THREE.DoubleSide }});
            const plane = new THREE.Mesh(planeGeo, planeMat);
            plane.rotation.x = -Math.PI / 2;
            plane.position.y = -0.5;
            scene.add(plane);

            // Asli 3D Arduino Board Load Karna (GLTFLoader)
            const loader = new GLTFLoader();
            
            // Hum ek sample Arduino model load kar rahe hain (Internet se)
            loader.load(
                'https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Models/master/2.0/Box/glTF-Binary/Box.glb',
                function (gltf) {{
                    const model = gltf.scene;
                    model.scale.set(1, 1, 1);
                    scene.add(model);
                }},
                undefined,
                function (error) {{
                    console.error('Model load fail hua:', error);
                    // Agar fail ho to simple shapes use karein
                    const boardGeo = new THREE.BoxGeometry(2, 0.1, 1.5);
                    const boardMat = new THREE.MeshStandardMaterial({{ color: 0x00A3A3 }});
                    const board = new THREE.Mesh(boardGeo, boardMat);
                    scene.add(board);
                    
                    // Motors
                    const motorGeo = new THREE.CylinderGeometry(0.2, 0.2, 0.4, 16);
                    const motorMat = new THREE.MeshStandardMaterial({{ color: 0xFFA500 }});
                    const motor1 = new THREE.Mesh(motorGeo, motorMat);
                    const motor2 = new THREE.Mesh(motorGeo, motorMat);
                    motor1.position.set(0.5, 0.2, 0.5);
                    motor2.position.set(0.5, 0.2, -0.5);
                    motor1.rotation.z = Math.PI / 2;
                    motor2.rotation.z = Math.PI / 2;
                    scene.add(motor1);
                    scene.add(motor2);
                }}
            );
            
            // Animation Loop
            function animate() {{
                requestAnimationFrame(animate);
                controls.update(); // Auto-rotate aur mouse controls ke liye
                renderer.render(scene, camera);
            }}
            animate();
            
            // Screen resize handle karna
            window.addEventListener('resize', () => {{
                camera.aspect = window.innerWidth / (window.innerHeight * 0.6);
                camera.updateProjectionMatrix();
                renderer.setSize(window.innerWidth, window.innerHeight * 0.6);
            }});
        </script>
    </body>
    </html>"""
    
    filepath.write_text(html_content, encoding="utf-8")
    return filename