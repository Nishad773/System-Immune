# System Immune: AI Self-Healing Chaos Engineering Platform

This platform provides a real-world demonstration of an AI-driven "self-healing" system. It consists of a multi-service architecture that can detect, inject, and fix chaos in real-time.

## 🚀 Quick Start (Single-Click)

On Windows, you can start the entire system with one click:

1.  **Ensure Docker Desktop is running.**
2.  Double-click on **`start.bat`** in the project root.
3.  The platform will automatically build the images, start the containers, and launch the dashboard in your browser.

To stop the system, double-click on **`stop.bat`**.

---

## 🛠 Services & URLs

Once started, the following services are available:

- **Dashboard**: [http://localhost:5001](http://localhost:5001) (Main user interface)
- **Backend API**: [http://localhost:5000](http://localhost:5000)
- **Database**: PostgreSQL on `localhost:5432`

---

## 🏗 Project Architecture

- **`backend/`**: Python Flask API handling the core logic and database interactions.
- **`dashboard/`**: Frontend interface for monitoring and injecting chaos.
- **`ml_agent/`**: The AI/ML Reinforcement Learning model (Q-Learning) that learns to heal the system.
- **`database/`**: PostgreSQL initialization scripts.
- **`frontend/`**: (If applicable) Additional UI components.

---

## 📋 Prerequisites

- **Docker Desktop**: [Download and Install](https://docs.docker.com/desktop/install/windows/)
- **Git** (Optional): If you are cloning from GitHub.

## ⚙️ Manual Deployment (CLI)

If you prefer using the command line:

```bash
# Start all services
docker-compose up -d --build

# Stop all services
docker-compose down
```

---

## 🧪 How it Works

1.  **Monitoring**: The system monitors the health of simulated "government services."
2.  **Chaos Injection**: Through the dashboard, you can "kill" services or inject latency.
3.  **Healing**: The `ml_agent` detects the failure and executes healing actions (e.g., restarting containers) to restore service availability.

---

### 📝 Note
This project is designed as an educational tool for exploring AI-driven resilience in microservices architecture.
