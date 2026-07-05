from config import THRESHOLDS


class StateManager:
    def __init__(self):
        self.previous_state = None
        # Edge-trigger flags: True means the alert is currently active (value is in breach).
        # An alert is only emitted on the LOW->HIGH (or HIGH->LOW) transition, not every tick.
        self._alert_active = {
            "T30_TEMPERATURE_HIGH": False,
            "T50_TEMPERATURE_HIGH": False,
            "P30_PRESSURE_LOW": False,
            "OIL_PRESSURE_LOW": False,
            "VIBRATION_HIGH": False,
            "COMPRESSOR_DEGRADATION": False,
        }

    def _edge_trigger(self, key: str, condition: bool, alerts: list, event_type: str, severity: str, description: str):
        """
        Emit an alert only on the rising edge of a threshold breach.
        Reset the flag when the condition clears so a future breach fires again.
        """
        if condition and not self._alert_active[key]:
            self._alert_active[key] = True
            alerts.append({"event_type": event_type, "severity": severity, "description": description})
        elif not condition:
            self._alert_active[key] = False

    def process_state_update(self, current_state: dict, internal_metrics: dict | None = None) -> tuple[dict, list[dict]]:
        deltas = {}
        alerts = []

        if self.previous_state:
            for key, value in current_state.items():
                if isinstance(value, (int, float)) and key in self.previous_state:
                    deltas[f"{key}_delta"] = value - self.previous_state[key]
        else:
            for key, value in current_state.items():
                if isinstance(value, (int, float)):
                    deltas[f"{key}_delta"] = 0.0

        self._edge_trigger(
            "T30_TEMPERATURE_HIGH",
            current_state.get("T30", 0.0) > THRESHOLDS["T30_high"],
            alerts,
            "T30_TEMPERATURE_HIGH",
            "CRITICAL",
            f"HPC temperature high: {current_state.get('T30', 0.0):.1f} degR",
        )

        self._edge_trigger(
            "T50_TEMPERATURE_HIGH",
            current_state.get("T50", 0.0) > THRESHOLDS["T50_high"],
            alerts,
            "T50_TEMPERATURE_HIGH",
            "CRITICAL",
            f"LPT temperature high: {current_state.get('T50', 0.0):.1f} degR",
        )

        self._edge_trigger(
            "P30_PRESSURE_LOW",
            current_state.get("P30", 999.0) < THRESHOLDS["P30_low"],
            alerts,
            "P30_PRESSURE_LOW",
            "WARNING",
            f"Compressor outlet pressure low: {current_state.get('P30', 0.0):.1f} psia",
        )

        if internal_metrics:
            # oil_pressure is a derived internal metric (Ps30 * 1.18), NOT raw Ps30.
            self._edge_trigger(
                "OIL_PRESSURE_LOW",
                internal_metrics.get("oil_pressure", 999.0) < THRESHOLDS["oil_pressure_low"],
                alerts,
                "OIL_PRESSURE_LOW",
                "CRITICAL",
                f"Oil pressure low: {internal_metrics.get('oil_pressure', 0.0):.1f} psi",
            )

            self._edge_trigger(
                "VIBRATION_HIGH",
                internal_metrics.get("bearing_vibration", 0.0) > THRESHOLDS["vibration_high"],
                alerts,
                "VIBRATION_HIGH",
                "WARNING",
                f"Bearing vibration elevated: {internal_metrics.get('bearing_vibration', 0.0):.2f} mm/s",
            )

            self._edge_trigger(
                "COMPRESSOR_DEGRADATION",
                internal_metrics.get("compressor_efficiency", 1.0) < THRESHOLDS["compressor_efficiency_low"],
                alerts,
                "COMPRESSOR_DEGRADATION",
                "WARNING",
                f"Compressor efficiency degraded: {internal_metrics.get('compressor_efficiency', 0.0):.2f}",
            )

        self.previous_state = current_state.copy()
        return deltas, alerts
