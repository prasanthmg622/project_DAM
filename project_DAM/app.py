from datetime import datetime
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from config import Config
from models.sensor import db, WaterLevel, GateOperation, AlarmLog
from utils.hydraulics import calculate_discharge, check_safety_violation
import random
import threading
import time

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Global state to track current values
current_system_state = {
    'reservoir_level': 35.0, # meters
    'tailwater_level': 5.0,  # meters
    'gates': [0.0] * 8,      # percentage 0-100 for 8 gates
    'total_discharge': 0.0,
    'temperature': 25.0,
    'siren_active': False,
    'siren_mode': 'normal',
    'auto_spillway_active': False,
    'safety_timer_start': None
}

@app.route('/')
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/controls')
def controls():
    return render_template('controls.html')

@app.route('/reports')
def reports():
    return render_template('reports.html')

@app.route('/api/state')
def get_state():
    return jsonify(current_system_state)

@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {request.sid}')
    history = []
    try:
        # Fetch last 30 water levels for chart initialization
        with app.app_context():
            levels = WaterLevel.query.order_by(WaterLevel.timestamp.desc()).limit(30).all()
            history = [l.to_dict() for l in reversed(levels)]
    except Exception as e:
        print(f"Error fetching history (likely schema mismatch): {e}")
        # Send empty history if DB is out of sync, still send current state!
        history = []
        
    emit('system_init', {
        'current': current_system_state,
        'history': history
    })

@socketio.on('update_gate')
def handle_gate_update(data):
    try:
        # data format: {'gate_id': 0-7, 'position': 0-100}
        gate_id = int(data['gate_id'])
        position = float(data['position'])
        
        print(f"Gate Update Received: Gate {gate_id} -> {position}%")
        
        if 0 <= gate_id < 8 and 0 <= position <= 100:
            current_system_state['gates'][gate_id] = position
            update_discharge()
            
            # Log to DB
            with app.app_context():
                op = GateOperation(
                    gate_number=gate_id + 1,
                    position_percent=position,
                    flow_rate_m3s=calculate_discharge(position, current_system_state['reservoir_level'], current_system_state['tailwater_level'])
                )
                db.session.add(op)
                db.session.commit()
                
            emit('system_update', current_system_state, broadcast=True)
    except Exception as e:
        print(f"Error updating gate: {e}")

@socketio.on('toggle_siren')
def handle_siren_toggle(data):
    current_system_state['siren_active'] = data.get('active', False)
    current_system_state['siren_mode'] = data.get('mode', 'normal')
    emit('system_update', current_system_state, broadcast=True)

def update_discharge():
    total = 0.0
    for pos in current_system_state['gates']:
        total += calculate_discharge(pos, current_system_state['reservoir_level'], current_system_state['tailwater_level'])
    current_system_state['total_discharge'] = round(total, 3)

def sensor_simulation_loop():
    """Background thread to simulate sensor readings and safety checks."""
    while True:
        with app.app_context():
            # Balanced inflow/discharge physics
            inflow = 60.0 # m3/s 
            diff = inflow - current_system_state['total_discharge']
            
            # Balanced inflow/discharge physics
            inflow = 60.0 # m3/s 
            diff = inflow - current_system_state['total_discharge']
            
            # Filling (0.01) and ultra-slow emptying (0.0005) for maximum observability
            multiplier = 0.01 if diff > 0 else 0.0005 
            net_change = diff * multiplier
            current_system_state['reservoir_level'] += net_change
            
            # Keep within sane bounds
            current_system_state['reservoir_level'] = max(0, min(50, current_system_state['reservoir_level']))
            current_system_state['temperature'] += random.uniform(-0.1, 0.1)
            
            # Check safety
            violations = check_safety_violation(
                current_system_state['reservoir_level'], 
                current_system_state['total_discharge']
            )
            
            # --- Auto-Spillway Proportional Logic ---
            res_level = current_system_state['reservoir_level']
            # Capacity percentage
            cap_percent = (res_level / Config.MAX_RESERVOIR_HEIGHT) * 100
            
            # Trigger: 75% (37.5m)
            if cap_percent >= 75.0 and not current_system_state['auto_spillway_active']:
                current_system_state['auto_spillway_active'] = True
                current_system_state['siren_active'] = True
                current_system_state['siren_mode'] = 'normal'
                current_system_state['safety_timer_start'] = time.time()
                violations.append({
                    'severity': 'WARNING',
                    'message': 'AUTO-SPILLWAY ACTIVATED: Level reached 75%. Initializing proportional release.'
                })

            # Check Safety Timer and Scaling
            if current_system_state['auto_spillway_active']:
                # Ensure siren is on if level is high
                if cap_percent >= 75.0:
                    current_system_state['siren_active'] = True
                
                # If timer expired or was already cleared, update proportional position
                if current_system_state['safety_timer_start']:
                    if time.time() - current_system_state['safety_timer_start'] >= 10:
                        current_system_state['safety_timer_start'] = None
                        print("AUTO-SPILLWAY: Initial 10s safety delay expired. Starting release.")
                
                if current_system_state['safety_timer_start'] is None:
                    # Calculate proportional gate position
                    # 75% -> 10%, 95% -> 100%
                    if cap_percent <= 75.0:
                        target_pos = 10.0
                    elif cap_percent >= 95.0:
                        target_pos = 100.0
                    else:
                        # Linear interpolation: target = 10 + (cap - 75) * ((100-10)/(95-75))
                        target_pos = 10.0 + (cap_percent - 75.0) * 4.5
                    
                    # Apply to all gates
                    current_system_state['gates'] = [round(target_pos, 1)] * 8
                    update_discharge()

            # Reset/Closure logic
            if cap_percent <= 50.0 and current_system_state['auto_spillway_active']:
                print("AUTO-SPILLWAY: Safe level reached (50%). Closing all gates.")
                current_system_state['auto_spillway_active'] = False
                current_system_state['siren_active'] = False
                current_system_state['gates'] = [0.0] * 8
                update_discharge()
                violations.append({
                    'severity': 'INFO',
                    'message': 'AUTO-SPILLWAY: Reservoir stabilized (50%). Gates closed successfully.'
                })
            
            # Stop siren if level falls below 70% but before full closure
            elif cap_percent < 70.0 and current_system_state['siren_active'] and current_system_state['auto_spillway_active']:
                current_system_state['siren_active'] = False
            # ---------------------------------------

            for v in violations:
                socketio.emit('alarm', v)
                # Log alarm to DB
                try:
                    alarm_log = AlarmLog(severity=v['severity'], message=v['message'])
                    db.session.add(alarm_log)
                    db.session.commit()
                except:
                    pass

            # Log water level periodically
            now = datetime.utcnow()
            level_log = WaterLevel(
                reservoir_level_m=current_system_state['reservoir_level'],
                tailwater_level_m=current_system_state['tailwater_level'],
                total_discharge_m3s=current_system_state['total_discharge'],
                reservoir_percent=(current_system_state['reservoir_level'] / Config.MAX_RESERVOIR_HEIGHT) * 100,
                temperature_c=current_system_state['temperature']
            )
            db.session.add(level_log)
            db.session.commit()
            
            socketio.emit('system_update', current_system_state)
            
            # Broadcast to all clients to keep charts in sync even if not active
            # (already covered by line above, but ensuring it's clear)

            
        time.sleep(2) # Speed up simulation loop slightly (was 5s)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    # Start simulation thread
    if Config.SIMULATION_MODE:
        thread = threading.Thread(target=sensor_simulation_loop)
        thread.daemon = True
        thread.start()
        
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
