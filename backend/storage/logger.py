import os
import logging

from config import TELEMETRY_COLUMNS

BASE_LOG_DIR = os.path.abspath("logs")

class FileLogger:
    def __init__(self, log_dir: str = "logs", log_file: str = "engine.log"):
        """
        Implements standard logging to a local text file.
        """
        # Sanitize log_dir and log_file to prevent path traversal
        safe_log_dir = os.path.abspath(log_dir)
        if not safe_log_dir.startswith(BASE_LOG_DIR):
            safe_log_dir = BASE_LOG_DIR

        safe_log_file = os.path.basename(log_file)
        if not safe_log_file:
            safe_log_file = "engine.log"

        self.log_dir = safe_log_dir
        self.log_path = os.path.join(safe_log_dir, safe_log_file)
        
        # Ensure log folder exists
        os.makedirs(log_dir, exist_ok=True)
        
        # Set up python standard logger
        self.logger = logging.getLogger("DigitalTwinLogger")
        self.logger.setLevel(logging.INFO)
        
        # Clean any existing handlers to avoid duplicates
        if self.logger.hasHandlers():
            self.logger.handlers.clear()

        # File Handler
        fh = logging.FileHandler(self.log_path)
        fh.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        self.logger.addHandler(fh)

    def log_event(self, severity: str, event_type: str, description: str):
        message = f"[{event_type}] {description}"
        if severity.upper() == "CRITICAL":
            self.logger.error(message)
        elif severity.upper() == "WARNING":
            self.logger.warning(message)
        else:
            self.logger.info(message)

    def log_telemetry(self, state: dict):
        parts = []
        for column in TELEMETRY_COLUMNS:
            value = state.get(column, "")
            parts.append(f"{column}={value}")
        self.logger.info("TELEMETRY | " + " | ".join(parts))

    def log_info(self, message: str):
        self.logger.info(message)
