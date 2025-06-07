class OpenAIProvider:
    # Display Name: model_name (OpenAI does not require endpoint URL)
    _models = {
        "gpt-4-turbo": ("gpt-4-turbo", None),
        "gpt-3.5-turbo": ("gpt-3.5-turbo", None),
        # Add other OpenAI models here
    }

    def __init__(self, db):
        self.db = db

    def list_models(self):
        return list(self._models.keys())

    def is_model_valid(self, name):
        return name in self._models

    def get_model_info(self, name):
        return self._models.get(name)
