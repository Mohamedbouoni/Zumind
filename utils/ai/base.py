class ProviderBase:
    def build_llm(self, model_name, prompt):
        raise NotImplementedError

    def list_models(self):
        raise NotImplementedError

    def get_model_info(self, model_name):
        raise NotImplementedError
