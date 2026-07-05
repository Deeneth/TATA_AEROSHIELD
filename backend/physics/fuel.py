class FuelModel:
    @staticmethod
    def calculate_fuel_flow(throttle: float, Nc: float, efficiency: float, demand_factor: float = 1.0) -> float:
        max_fuel_flow = 4.5
        throttle_fraction = throttle / 100.0
        nc_factor = Nc / 15000.0
        efficiency_penalty = max(0.0, 1.0 - efficiency)
        flow = (
            throttle_fraction * max_fuel_flow * 0.78
            + nc_factor * max_fuel_flow * 0.22
            + efficiency_penalty * 0.55
        ) * demand_factor
        return max(0.0, flow)

    @staticmethod
    def calculate_far(fuel_flow: float, air_flow: float) -> float:
        return max(0.01, min(0.08, fuel_flow / max(20.0, air_flow)))
