import math
from config import Config

def calculate_discharge(gate_opening_percent, reservoir_level_m, tailwater_level_m):
    """
    Calculate water discharge using the Orifice Flow Equation:
    Q = Cd * A * sqrt(2 * g * h)
    
    Args:
        gate_opening_percent (float): 0 to 100
        reservoir_level_m (float): height of water in reservoir
        tailwater_level_m (float): height of water below the dam
        
    Returns:
        float: Discharge rate in m³/s
    """
    if gate_opening_percent <= 0:
        return 0.0
    
    # Constants
    Cd = Config.DISCHARGE_COEFF
    g = Config.GRAVITY
    gate_width = Config.GATE_WIDTH
    max_gate_height = Config.MAX_GATE_HEIGHT
    
    # Gate opening area (A)
    # Assumes a rectangular gate
    opening_height = (gate_opening_percent / 100.0) * max_gate_height
    A = gate_width * opening_height
    
    # Head (h)
    # Usually the difference between reservoir level and the center of the opening
    # Or reservoir level minus tailwater level depending on flow regime
    # Here we use reservoir level above the gate sill (assumed at 0) minus half opening
    h = reservoir_level_m - (opening_height / 2.0)
    
    if h <= 0:
        return 0.0
    
    # Orifice Equation calculation
    Q = Cd * A * math.sqrt(2 * g * h)
    
    return round(Q, 3)

def check_safety_violation(reservoir_level_m, total_discharge):
    """Check if current levels or discharge violate safety protocols."""
    percent_level = (reservoir_level_m / Config.MAX_RESERVOIR_HEIGHT) * 100
    
    violations = []
    
    if percent_level >= Config.CRITICAL_LEVEL:
        violations.append({
            'severity': 'CRITICAL',
            'message': f'RESERVOIR OVERFLOW DANGER: {percent_level:.1f}%'
        })
    elif percent_level >= Config.WARNING_LEVEL:
        violations.append({
            'severity': 'WARNING',
            'message': f'High water level warning: {percent_level:.1f}%'
        })
        
    if total_discharge > Config.MAX_DISCHARGE:
        violations.append({
            'severity': 'CRITICAL',
            'message': f'EXCESSIVE DISCHARGE: {total_discharge:.1f} m³/s'
        })
        
    return violations
