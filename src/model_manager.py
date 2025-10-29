from .model_config import ModelConfig
from .error_handler import ModelError, ErrorHandler
import logging

class ModelManager:
    def __init__(self):
        self.available_models = ModelConfig.get_available_models()
        self.current_model = self.available_models[0]
    
    def switch_to_fallback_model(self):
        self.current_model = ModelConfig.get_fallback_model()
        logging.info(f"Switched to fallback model: {self.current_model}")
    
    def handle_model_not_found(self):
        self.switch_to_fallback_model()
        return ErrorHandler.handle_model_error(
            ModelError("Primary model not found, using fallback model")
        )
