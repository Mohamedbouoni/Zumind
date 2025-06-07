from langchain_mistralai import ChatMistralAI

class OVHCloudBackend:
    PROVIDER_KEY = "ovhcloud"

    # List your models and endpoints here
    MODELS = {
        "DeepSeek-R1-Distill-Llama-70B": {
            "model_name": "DeepSeek-R1-Distill-Llama-70B",
            "endpoint": "https://deepseek-r1-distill-llama-70b.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1"
        },
        "Llama-3.1-8B-Instruct": {
            "model_name": "Llama-3.1-8B-Instruct",
            "endpoint": "https://llama-3-1-8b-instruct.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1"
        }
    }

    def __init__(self, api_key):
        self.api_key = api_key

    def build_llm(self, model_name, prompt):
        model_info = self.MODELS.get(model_name)
        if not model_info:
            raise ValueError(f"Unknown OVHCloud model: {model_name}")
        return ChatMistralAI(
            model=model_info["model_name"],
            api_key=self.api_key,
            endpoint=model_info["endpoint"],
            max_tokens=4096
        )

    def list_models(self):
        return list(self.MODELS.keys())

    def get_model_info(self, model_name):
        return self.MODELS.get(model_name)
