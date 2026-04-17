import os
import time
import requests
import docker
import numpy as np
import pickle
import threading

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:5000")
DOCKER_HOST = os.getenv("DOCKER_HOST", "unix:///var/run/docker.sock")

print("🤖 ML Agent Initializing...")

try:
    docker_client = docker.DockerClient(base_url=DOCKER_HOST)
    print("✅ connected to Docker daemon")
except Exception as e:
    print(f"⚠️ Failed to connect to Docker: {e}")
    docker_client = None

ACTIONS = ["do_nothing", "heal_db", "restart_backend"]
STATES = ["HEALTHY", "DB_DOWN"]

q_file = "q_table.pkl"
if os.path.exists(q_file):
    with open(q_file, 'rb') as f:
        q_table = pickle.load(f)
    print("🧠 Loaded existing Q-table")
else:
    q_table = np.zeros((len(STATES), len(ACTIONS)))
    print("👶 Starting with fresh Q-table")

alpha = 0.1
gamma = 0.9
epsilon = 0.2

def get_state():
    try:
        res = requests.get(f"{BACKEND_URL}/api/status", timeout=2)
        if res.status_code == 200:
            data = res.json()
            # state is 0 if healthy, 1 if DB is down.
            if data["database"]["healthy"]:
                return 0
            return 1
    except:
        pass
    return 1 # Cannot connect to backend, imply backend/DB down

def execute_action(action_idx):
    action = ACTIONS[action_idx]
    if action == "do_nothing":
        pass
    elif action == "heal_db":
        try:
            container = docker_client.containers.get("system_immune_db")
            if container.status == "paused":
                container.unpause()
                print("💉 ML Agent: Unpaused database container")
            else:
                container.restart()
                print("💉 ML Agent: Restarted database container")
        except Exception as e:
            print(f"❌ Failed to heal DB: {e}")
    elif action == "restart_backend":
        try:
            container = docker_client.containers.get("system_immune_backend")
            container.restart()
            print("💉 ML Agent: Restarted backend container")
        except Exception as e:
            print(f"❌ Failed to restart backend: {e}")
            
    if action != "do_nothing":
        # Give system time to recover before making next decision
        time.sleep(3)

def get_reward(old_state, new_state):
    if old_state == 1 and new_state == 0:
        return 10  # Successfully healed
    if old_state == 1 and new_state == 1:
        return -1  # Action didn't help
    return 0

def q_learning_loop():
    global q_table
    print("🚀 Q-Learning loop started")
    while True:
        state = get_state()
        
        if state == 0:
            # Healthy, wait before checking again
            time.sleep(2)
            continue
            
        print(f"\n⚠️ Anomaly detected! Current state: {STATES[state]}")
        print("🤖 [ML AGENT] Analyzing best recovery path...")
        
        # Epsilon-greedy exploration
        if np.random.uniform(0, 1) < epsilon:
            action_idx = np.random.randint(len(ACTIONS))
            print(f"🎲 ML Agent: Exploring random strategy -> {ACTIONS[action_idx]}")
        else:
            action_idx = np.argmax(q_table[state])
            print(f"🧠 ML Agent: Determined best action -> {ACTIONS[action_idx]}")
            
        print(f"⏸️ [HOLD] Automatic fix disabled. Please click 'RECOVER' on dashboard to execute: {ACTIONS[action_idx]}")
        
        # Wait for the system to become healthy (manual recovery)
        # We loop here until get_state() == 0, then we can update the Q-table
        while get_state() != 0:
            time.sleep(2)
            
        new_state = 0
        reward = 10 # Since we are here, a recovery happened!
        
        # New Q value update (learning from the recovery)
        max_future_q = np.max(q_table[new_state])
        current_q = q_table[state, action_idx]
        new_q = current_q + alpha * (reward + gamma * max_future_q - current_q)
        q_table[state, action_idx] = new_q
        
        print(f"✅ Recovery Detected! | Action validated: {ACTIONS[action_idx]} | New Q-Value: {new_q:.2f}")
        
        # Save Q-table
        try:
            with open(q_file, 'wb') as f:
                pickle.dump(q_table, f)
        except:
            pass
            
        time.sleep(2)

if __name__ == "__main__":
    q_learning_loop()
