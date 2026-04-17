import os
import requests
import docker
from datetime import datetime
from flask import Flask, render_template, jsonify, request

app = Flask(__name__, template_folder="templates")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:5000")
DOCKER_HOST = os.getenv("DOCKER_HOST", "unix:///var/run/docker.sock")

try:
    docker_client = docker.DockerClient(base_url=DOCKER_HOST)
    print("✅ Connected to Docker daemon")
except Exception as e:
    print(f"⚠️ Failed to connect to Docker: {e}")
    docker_client = None

injection_history = []

def get_container(name="system_immune_db"):
    if not docker_client: return None
    try:
        return docker_client.containers.get(name)
    except docker.errors.NotFound:
        return None

@app.route('/')
def dashboard():
    try:
        response = requests.get(f"{BACKEND_URL}/api/status", timeout=5)
        system_data = response.json() if response.status_code == 200 else {}
    except Exception as e:
        print(e)
        system_data = {"error": "Backend unreachable"}
    
    return render_template('dashboard.html', 
                         system_data=system_data,
                         history=injection_history[-10:])

@app.route('/inject/<failure_type>', methods=['POST'])
def inject_chaos(failure_type):
    try:
        container = get_container("system_immune_db")
        if not container:
            return jsonify({"error": "DB Container not found"}), 404
            
        if failure_type == "db_down":
            container.pause()
            msg = "DB Container Paused"
        elif failure_type == "high_latency":
            # For simplicity, we just pause it. Real network chaos would use toxiproxy.
            container.pause()
            msg = "DB Container Paused for Latency"
        else:
            container.pause()
            msg = "Chaos Injected"
            
        result = {"status": "injected", "message": msg}
        
        injection_history.append({
            "type": failure_type,
            "result": result,
            "timestamp": datetime.now().isoformat(),
            "action": "BREAK",
            "success": True
        })
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/recover', methods=['POST'])
def recover():
    try:
        container = get_container("system_immune_db")
        if not container:
            return jsonify({"error": "DB Container not found"}), 404
            
        if container.status == "paused":
            container.unpause()
            msg = "DB Container Unpaused"
        else:
            container.restart()
            msg = "DB Container Restarted"
            
        result = {"status": "recovered", "message": msg}
        
        injection_history.append({
            "type": "recovery",
            "result": result,
            "timestamp": datetime.now().isoformat(),
            "action": "FIX",
            "success": True
        })
        
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/status')
def status():
    try:
        response = requests.get(f"{BACKEND_URL}/api/status", timeout=3)
        return jsonify(response.json() if response.status_code == 200 else {"error": "Failed"})
    except:
        return jsonify({"error": "Cannot connect"})

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5001)