from typing import List

class ModelConfig:
    DEFAULT_MODELS = ['gpt-4', 'gpt-3.5-turbo']
    
    @staticmethod
    def get_available_models() -> List[str]:
        return ModelConfig.DEFAULT_MODELS
    
    @staticmethod
    def get_fallback_model() -> str:
        return ModelConfig.DEFAULT_MODELS[1]
