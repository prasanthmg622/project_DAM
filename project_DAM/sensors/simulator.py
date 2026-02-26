import time
import requests
import random

# Base URL of the Flask app
BASE_URL = "http://localhost:5000"

def simulate_sensor_data():
    """
    Independent script to simulate external sensor data 
    being pushed to the system if Modbus/MQTT is unavailable.
    """
    print("Starting Sensor Simulator...")
    while True:
        try:
            # Simulate a slow rise in reservoir level
            # In a real scenario, this would come from an MQTT broker or MODBUS PLC
            sim_data = {
                "reservoir_level": round(random.uniform(30.0, 45.0), 2),
                "tailwater_level": round(random.uniform(4.0, 6.0), 2),
                "temperature": round(random.uniform(22.0, 28.0), 2)
            }
            # Note: In this architecture, the app.py handles simulation internally if SIMULATION_MODE=True
            # This script serves as a placeholder for external integration demonstrations.
            # print(f"Sensor Push: {sim_data}")
            
        except Exception as e:
            print(f"Error in push: {e}")
        
        time.sleep(5)

if __name__ == "__main__":
    simulate_sensor_data()
