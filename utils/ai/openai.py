from langchain_openai import ChatOpenAI

class OpenAIBackend:
    PROVIDER_KEY = "openai"

    # Example static model list (could also be fetched from OpenAI API)
    MODELS = {
        "gpt-4-turbo": {"model_name": "gpt-4-turbo"},
        "gpt-3.5-turbo": {"model_name": "gpt-3.5-turbo"},
    }

    def __init__(self, api_key):
        self.api_key = api_key

    def build_llm(self, model_name, prompt):
        return ChatOpenAI(model_name=model_name, api_key=self.api_key, max_tokens=4096)

    def list_models(self):
        return list(self.MODELS.keys())

    def get_model_info(self, model_name):
        return self.MODELS.get(model_name)
