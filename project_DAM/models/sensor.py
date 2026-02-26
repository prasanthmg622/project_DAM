from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class WaterLevel(db.Model):
    __tablename__ = 'water_levels'
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    reservoir_level_m = db.Column(db.Float, nullable=False)
    tailwater_level_m = db.Column(db.Float, nullable=False)
    total_discharge_m3s = db.Column(db.Float, default=0.0)
    reservoir_percent = db.Column(db.Float)
    temperature_c = db.Column(db.Float)

    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'reservoir_level_m': self.reservoir_level_m,
            'tailwater_level_m': self.tailwater_level_m,
            'total_discharge_m3s': self.total_discharge_m3s,
            'reservoir_percent': self.reservoir_percent,
            'temperature_c': self.temperature_c
        }

class GateOperation(db.Model):
    __tablename__ = 'gate_operations'
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    gate_number = db.Column(db.Integer, nullable=False)
    position_percent = db.Column(db.Float, nullable=False)  # 0 to 100%
    flow_rate_m3s = db.Column(db.Float, nullable=False)
    operator_id = db.Column(db.String(50))

    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'gate_number': self.gate_number,
            'position_percent': self.position_percent,
            'flow_rate_m3s': self.flow_rate_m3s,
            'operator_id': self.operator_id
        }

class AlarmLog(db.Model):
    __tablename__ = 'alarm_logs'
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    severity = db.Column(db.String(20))  # INFO, WARNING, CRITICAL
    message = db.Column(db.String(255))
    resolved = db.Column(db.Boolean, default=False)
    resolved_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'severity': self.severity,
            'message': self.message,
            'resolved': self.resolved
        }
