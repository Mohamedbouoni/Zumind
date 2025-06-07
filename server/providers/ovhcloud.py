# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import json
import logging
import os

# Emoji mapping for common use cases (expand as needed)
USECASE_EMOJIS = {
    "Large Language Models (LLM)": "📝",
    "Code LLM"                   : "💻",
    "Reasoning LLM"              : "🤔",
    "Natural Language Processing": "🔤",
    "Embeddings"                 : "🧩",
    "Audio Analysis"             : "🔊",
    "Computer vision"            : "🖼️",
    "Translation"                : "🌐",
    "Visual LLM"                 : "👁️",
    ""                           : "🤖"  # fallback
}


class OVHCloudProvider:
    """
    OVHCloudProvider handles model information and validation for OVHcloud LLMs.
    Loads from a local JSON file at `data/models_v2.json`.
    """
    PROVIDER_KEY = "ovhcloud"
    MODELS_JSON_PATH = os.path.join("resources", "ovhcloud_models.json")
    ENDPOINT_TEMPLATE = "https://{id}.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1"

    def __init__(self, db):
        self.db = db
        self.models = []
        self._load_models_from_file()

    def _load_models_from_file(self):
        try:
            with open(self.MODELS_JSON_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.models = []
                for item in data:
                    if not item.get("available"):
                        continue  # skip unavailable models
                    # Context size: search in the right place
                    ctx_size = None
                    # Try several places for context size
                    try:
                        if "metadata" in item and item["metadata"]:
                            meta = item["metadata"]
                            # New models: context in "context_size" or in model_specs
                            ctx_size = (
                                    meta.get("context_size") or
                                    meta.get("context") or
                                    (
                                        meta.get("model_specs", {})
                                        .get("model_parameters", {})
                                        .get("params", {})
                                        .get("context_size_k")
                                    )
                            )
                        if not ctx_size and "context_size" in item:
                            ctx_size = item["context_size"]
                    except Exception:
                        ctx_size = None
                    # Use case and emoji
                    usecase = (item.get("category") or {}).get("usecase", "")
                    emoji = USECASE_EMOJIS.get(usecase, "🤖")
                    endpoint = self.ENDPOINT_TEMPLATE.format(id=item["id"])
                    self.models.append({
                        "id"          : item["id"],
                        "name"        : item["name"],
                        "version"     : item.get("version", ""),
                        "description" : item.get("description", ""),
                        "context_size": ctx_size or "?",
                        "usecase"     : usecase,
                        "emoji"       : emoji,
                        "endpoint"    : endpoint,
                        "doc_url"     : item.get("documentation_url", ""),
                        "tags"        : item.get("tags", []),
                    })
                logging.info("[OVHCloudProvider] Loaded %d models from %s", len(self.models), self.MODELS_JSON_PATH)
        except Exception as e:
            logging.error("[OVHCloudProvider] Failed to load models: %s", e)
            self.models = []

    def list_models(self):
        if not self.models:
            return ["No OVHcloud models available (check data/models_v2.json)."]
        lines = []
        for idx, m in enumerate(self.models, 1):
            tags = ", ".join(m.get("tags") or [])
            tagstr = f" | {tags}" if tags else ""
            desc = f"\n    {m['description']}" if m.get("description") else ""
            doc_url = f"\n    [📖 Doc]({m['doc_url']})" if m['doc_url'] else ""
            lines.append(
                f"{idx}. {m['emoji']} **{m['name']}** ({m['version']}, ctx: {m['context_size']}) — {m['usecase']}{tagstr}{desc}{doc_url}"
            )
        return lines

    def is_model_valid(self, value):
        # Accept integer (index) or model name (case-insensitive)
        try:
            idx = int(value)
            return 1 <= idx <= len(self.models)
        except Exception:
            return any(model["name"].lower() == value.lower() for model in self.models)

    def get_model_by_value(self, value):
        try:
            idx = int(value) - 1
            if 0 <= idx < len(self.models):
                return self.models[idx]
        except Exception:
            pass
        # fallback: by name
        for model in self.models:
            if model["name"].lower() == value.lower():
                return model
        return None

    def get_model_info(self, value):
        return self.get_model_by_value(value)

    def build_llm(self, model_name_or_number, prompt):
        from langchain_mistralai import ChatMistralAI
        model = self.get_model_by_value(model_name_or_number)
        if not model:
            raise ValueError(f"Model not found: {model_name_or_number}")
        # Try to get context_size as integer (fallback to 4096)
        try:
            ctx = int(str(model["context_size"]).replace("k", "")) * 1000 if "k" in str(model["context_size"]) else int(
                model["context_size"])
        except Exception:
            ctx = 4096
        return ChatMistralAI(
            model=model["name"],
            api_key=os.environ.get("OVH_AI_ENDPOINTS_ACCESS_TOKEN"),
            endpoint=model["endpoint"],
            max_tokens=ctx
        )
