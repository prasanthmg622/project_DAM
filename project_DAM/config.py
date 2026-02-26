import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dam-safety-secret-key-2026'
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'dam_system.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # InfluxDB (Time-series)
    INFLUXDB_URL = os.environ.get('INFLUXDB_URL') or 'http://localhost:8086'
    INFLUXDB_TOKEN = os.environ.get('INFLUXDB_TOKEN') or 'default-token'
    INFLUXDB_ORG = os.environ.get('INFLUXDB_ORG') or 'dam-org'
    INFLUXDB_BUCKET = os.environ.get('INFLUXDB_BUCKET') or 'dam-data'
    
    # Dam Safety Thresholds
    CRITICAL_LEVEL = 95.0  # % of max capacity
    WARNING_LEVEL = 85.0   # %
    MIN_LEVEL = 20.0       # %
    MAX_DISCHARGE = 50.0   # m³/s limit
    
    # Dam Physical Constants
    GRAVITY = 9.81         # m/s²
    DISCHARGE_COEFF = 0.85 # Cd
    GATE_WIDTH = 5.0       # meters
    MAX_GATE_HEIGHT = 10.0 # meters
    MAX_RESERVOIR_HEIGHT = 50.0 # meters
    
    # Simulation Mode
    SIMULATION_MODE = os.environ.get('SIMULATION_MODE', 'True').lower() == 'true'
