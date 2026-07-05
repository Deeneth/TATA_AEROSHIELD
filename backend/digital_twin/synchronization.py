import sys
import os
from digital_twin.state_manager import StateManager
from digital_twin.twin import DigitalTwin
from sensors.sensor_manager import SensorManager
from storage.database import Database
from storage.logger import FileLogger

# Dynamically append edge_ai src directory to sys.path to enable import
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(project_root, "edge_ai", "src"))
from inference import InferencePipeline


class Synchronizer:
    """Coordinates one physics tick from sensors to SQLite."""

    def __init__(
        self,
        twin: DigitalTwin,
        sensor_mgr: SensorManager,
        db: Database,
        logger: FileLogger,
    ):
        self.twin = twin
        self.sensor_mgr = sensor_mgr
        self.db = db
        self.logger = logger
        self.state_mgr = StateManager()
        self.inference_pipeline = InferencePipeline()

    def sync_step(
        self,
        raw_sensors: dict,
        delta_seconds: float = 1.0,
        wear_multiplier: float = 1.0,
    ) -> dict:
        # 1. Run AI Inference pipeline first
        ai_result = self.inference_pipeline.predict(raw_sensors)
        health_score = ai_result["health_score"]
        predicted_rul = ai_result["rul_pred"]
        reconstruction_error = ai_result["reconstruction_error"]
        risk_level = ai_result["risk_level"]
        anomaly = ai_result["anomaly"]
        activate_dt = ai_result["activate_digital_twin"]
        anomaly_flags = ai_result["anomaly_flags"]

        # Adjust twin wear multiplier dynamically based on the risk level returned by AI
        if risk_level == "Low":
            dynamic_wear = wear_multiplier * 1.0
        elif risk_level == "Medium":
            dynamic_wear = wear_multiplier * 2.0
        elif risk_level == "High":
            dynamic_wear = wear_multiplier * 5.0
        else:  # Critical
            dynamic_wear = wear_multiplier * 10.0

        # 2. Run Digital Twin physics step with dynamic wear multiplier
        validated = self.sensor_mgr.validate_and_smooth(raw_sensors)
        self.twin.update(
            validated,
            delta_seconds=delta_seconds,
            wear_multiplier=dynamic_wear,
        )

        telemetry_state = self.twin.get_state()
        internal_metrics = self.twin.get_internal_metrics()
        
        # Append AI metrics to telemetry state
        telemetry_state["health_score"] = health_score
        telemetry_state["predicted_rul"] = predicted_rul
        telemetry_state["reconstruction_error"] = reconstruction_error
        telemetry_state["risk_level"] = risk_level
        telemetry_state["anomaly"] = anomaly
        telemetry_state["activate_digital_twin"] = activate_dt

        deltas, alerts = self.state_mgr.process_state_update(telemetry_state, internal_metrics)

        # Log telemetry (now includes AI columns)
        self.db.log_telemetry(telemetry_state)
        self.logger.log_telemetry(telemetry_state)

        # Log physical threshold alerts
        for alert in alerts:
            self.db.log_event(
                event_type=alert["event_type"],
                severity=alert["severity"],
                description=alert["description"],
            )
            self.logger.log_event(alert["severity"], alert["event_type"], alert["description"])

        # Log AI health warnings
        if risk_level in ("High", "Critical") or anomaly == 1:
            severity = "CRITICAL" if risk_level == "Critical" else "WARNING"
            description = (
                f"AI Monitor: Health is {health_score:.1f}% ({risk_level} Risk). "
                f"Predicted RUL: {predicted_rul:.1f} cycles. Anomaly: {'Yes' if anomaly else 'No'}."
            )
            if anomaly_flags:
                description += f" Outlier sensors: {', '.join(anomaly_flags)}"
            
            self.db.log_event(
                event_type="AI_HEALTH_ALERT",
                severity=severity,
                description=description,
            )
            self.logger.log_event(severity, "AI_HEALTH_ALERT", description)

        return {
            "state": telemetry_state,
            "internal_metrics": internal_metrics,
            "deltas": deltas,
            "alerts": alerts,
            "ai_result": ai_result,
        }

    def reset(self):
        self.state_mgr.previous_state = None
        self.inference_pipeline.reset()
