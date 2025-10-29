from typing import Optional
import logging

class ModelError(Exception):
    def __init__(self, message: str, original_error: Optional[Exception] = None):
        super().__init__(message)
        self.original_error = original_error

class ErrorHandler:
    @staticmethod
    def handle_model_error(error: Exception) -> dict:
        logging.error(f"Model error occurred: {str(error)}")
        return {
            "status": "error",
            "message": "An error occurred with the AI model. Using fallback model.",
            "details": str(error)
        }
