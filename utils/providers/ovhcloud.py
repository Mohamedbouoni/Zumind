class OVHCloudProvider:
    # You can expand this with API/metadata if needed
    _models = {
        # Display Name: (model_name, endpoint_url)
        "DeepSeek-R1-Distill-Llama-70B": (
            "DeepSeek-R1-Distill-Llama-70B",
            "https://deepseek-r1-distill-llama-70b.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1"
        ),
        "Llama-3.1-70B-Instruct": (
            "Llama-3.1-70B-Instruct",
            "https://llama-3-1-70b-instruct.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1"
        )
        # Add other models here
    }

    def __init__(self, db):
        self.db = db

    def list_models(self):
        return [f"{k}" for k in self._models]

    def is_model_valid(self, name):
        return name in self._models

    def get_model_info(self, name):
        return self._models.get(name)
