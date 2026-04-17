import os
import time
from datetime import datetime
from flask import Flask, render_template, jsonify
from flask_cors import CORS
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import OperationalError

app = Flask(__name__, template_folder="templates")
CORS(app)

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://admin:password@localhost:5432/immune_db")
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args={'connect_timeout': 3})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# In-memory metrics tracking for the ML agent
state = {
    "was_healthy": True,
    "failure_count": 0,
    "recovery_count": 0,
    "last_error": None
}

def get_db_metrics():
    start_time = time.time()
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        latency_ms = int((time.time() - start_time) * 1000)
        
        # State transitions
        if not state["was_healthy"]:
            state["recovery_count"] += 1
            state["was_healthy"] = True
            
        return {
            "healthy": True,
            "latency": latency_ms,
            "error_rate": 0,
            "recovery_in_progress": False,
            "failure_count": state["failure_count"],
            "recovery_count": state["recovery_count"]
        }
    except Exception as e:
        latency_ms = int((time.time() - start_time) * 1000)
        
        # State transitions
        if state["was_healthy"]:
            state["failure_count"] += 1
            state["was_healthy"] = False
            state["last_error"] = str(e)
            
        return {
            "healthy": False,
            "latency": latency_ms,
            "error_rate": 100,
            "recovery_in_progress": False,
            "failure_count": state["failure_count"],
            "recovery_count": state["recovery_count"]
        }

@app.route('/')
def index():
    try:
        db = SessionLocal()
        result = db.execute(text("SELECT name, wait_time, status FROM services")).fetchall()
        services = [{"name": r[0], "wait_time": r[1], "status": r[2]} for r in result]
        return render_template('index.html', services=services, status=True, error=None)
    except Exception as e:
        return render_template('index.html', services=[], status=False, error=str(e))

@app.route('/services')
def services():
    try:
        db = SessionLocal()
        result = db.execute(text("SELECT name, wait_time, status FROM services")).fetchall()
        services = [{"name": r[0], "wait_time": r[1], "status": r[2]} for r in result]
        return render_template('services.html', services=services, status=True, error=None)
    except Exception as e:
        services = [
            {"name": "License Renewal", "wait_time": "Unknown", "status": "UNAVAILABLE"},
            {"name": "Permit Application", "wait_time": "Unknown", "status": "UNAVAILABLE"},
            {"name": "Birth Certificate", "wait_time": "Unknown", "status": "UNAVAILABLE"}
        ]
        return render_template('services.html', services=services, status=False, error=str(e))

@app.route('/data')
def data():
    try:
        db = SessionLocal()
        result = db.execute(text("SELECT id, name, service_requested, application_status FROM citizens")).fetchall()
        records = [{"id": r[0], "name": r[1], "service": r[2], "status": r[3]} for r in result]
        return render_template('data.html', records=records, status=True, error=None)
    except Exception as e:
        return render_template('data.html', records=[], status=False, error=str(e))

@app.route('/api/status')
def status():
    metrics = get_db_metrics()
    return jsonify({
        "database": metrics,
        "time": datetime.now().isoformat()
    })

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)