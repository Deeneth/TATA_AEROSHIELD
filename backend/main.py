import time
import sys
from config import DEFAULT_SYNC_INTERVAL
from digital_twin.twin import DigitalTwin
from sensors.sensor_manager import SensorManager
from sensors.simulator import SensorSimulator
from storage.database import Database
from storage.logger import FileLogger
from digital_twin.synchronization import Synchronizer

def main():
    print("==============================================")
    print("   Aerospace Digital Twin Synchronizer Loop   ")
    print("==============================================")
    
    # Initialize components
    db = Database()
    logger = FileLogger()
    twin = DigitalTwin()
    sensor_mgr = SensorManager()
    simulator = SensorSimulator()
    
    # Optional: clear old simulation runs from DB
    db.clear_data()
    logger.log_info("Digital twin database cleared and initialized.")
    
    # Create the coordinator
    synchronizer = Synchronizer(
        twin=twin,
        sensor_mgr=sensor_mgr,
        db=db,
        logger=logger
    )

    print("Sync loop started. Press Ctrl+C to terminate...")
    print(f"Sampling frequency: 1 Hz (interval: {DEFAULT_SYNC_INTERVAL} sec)")
    print("-" * 125)
    print(f"{'Timestamp':<22} | {'cycle':<6} | {'Nc (RPM)':<10} | {'T30 (degR)':<10} | {'P30 (psia)':<10} | {'hrs':<8} | {'AI Health':<10} | {'AI RUL':<8} | {'Risk':<8}")
    print("-" * 125)

    try:
        while True:
            raw_sensors = simulator.get_raw_readings(twin.engine.running_hours)
            step_result = synchronizer.sync_step(raw_sensors, delta_seconds=DEFAULT_SYNC_INTERVAL)
            state = step_result["state"]

            print(
                f"{state['timestamp']:<22} | "
                f"{int(state['cycle']):<6} | "
                f"{state['Nc']:<10.1f} | "
                f"{state['T30']:<10.1f} | "
                f"{state['P30']:<10.1f} | "
                f"{state['running_hours']:<8.4f} | "
                f"{state['health_score']:<10.1f}% | "
                f"{state['predicted_rul']:<8.1f} | "
                f"{state['risk_level']:<8}"
            )
            sys.stdout.flush()
            time.sleep(DEFAULT_SYNC_INTERVAL)
            
    except KeyboardInterrupt:
        print("\nSync loop stopped by user. Graceful exit.")
        logger.log_info("Digital Twin controller loop stopped manually.")

if __name__ == "__main__":
    main()
