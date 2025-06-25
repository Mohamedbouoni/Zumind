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
    "Text to Image"              : "🎨",
    "Conversational"             : "💬",
    "Instruction Tuning"         : "🎯",
    ""                           : "🤖"  # fallback
}


class OVHCloudProvider:
    """
    OVHCloudProvider handles model information and validation for OVHcloud LLMs.
    Loads from a local JSON file at `resources/ovhcloud_models.json`.
    """
    PROVIDER_KEY = "ovhcloud"
    MODELS_JSON_PATH = os.path.join("resources", "ovhcloud_models.json")
    ENDPOINT_TEMPLATE = "https://{id}.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1"

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.models = []
        self._load_models_from_file()

    def _parse_context_size(self, ctx_size):
        """
        Normalizes context size, accepting int, string with k, or None.
        """
        if ctx_size is None:
            return "?"
        try:
            if isinstance(ctx_size, int):
                if ctx_size >= 1000:
                    # Show as "131k" if appropriate
                    return f"{int(ctx_size / 1000)}k"
                return str(ctx_size)
            ctx_str = str(ctx_size).strip().lower()
            if ctx_str.endswith("k"):
                return ctx_str
            elif ctx_str.isdigit():
                # if > 4096 show in k
                n = int(ctx_str)
                return f"{int(n / 1000)}k" if n >= 10000 else ctx_str
            else:
                return ctx_str
        except Exception:
            return "?"

    def _load_models_from_file(self):
        try:
            with open(self.MODELS_JSON_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.models = []
                for item in data:
                    if not item.get("available"):
                        continue  # skip unavailable models
                    # Context size
                    ctx_size = None
                    try:
                        meta = item.get("metadata", {})
                        # Try OVH context_size field or in nested metadata
                        ctx_size = (
                                meta.get("context_size")
                                or meta.get("context")
                                or (meta.get("model_specs", {})
                                    .get("model_parameters", {})
                                    .get("params", {})
                                    .get("context_size_k"))
                        )
                        if not ctx_size and "context_size" in item:
                            ctx_size = item["context_size"]
                    except Exception:
                        ctx_size = None
                    ctx_str = self._parse_context_size(ctx_size)
                    # Use case and emoji
                    usecase = (item.get("category") or {}).get("usecase", "")
                    emoji = USECASE_EMOJIS.get(usecase, "🤖")
                    endpoint = self.ENDPOINT_TEMPLATE.format(id=item["id"])
                    self.models.append({
                        "id"          : item["id"],
                        "name"        : item["name"],
                        "version"     : item.get("version", ""),
                        "description" : item.get("description", ""),
                        "context_size": ctx_str,
                        "usecase"     : usecase,
                        "emoji"       : emoji,
                        "endpoint"    : endpoint,
                        "doc_url"     : item.get("documentation_url", ""),
                        "tags"        : item.get("tags", []),
                    })
                self.logger.info("Loaded %d models from %s", len(self.models), self.MODELS_JSON_PATH)
        except Exception as e:
            self.logger.error("Failed to load models: %s", e)
            self.models = []

    def list_models(self):
        if not self.models:
            return ["No OVHcloud models available (check resources/ovhcloud_models.json)."]
        lines = []
        for idx, m in enumerate(self.models, 1):
            # Use a short description if available
            doc_url = f"\n  [Docs]({m['doc_url']})" if m['doc_url'] else ""
            tagstr = " | " + ", ".join(m.get("tags") or []) if m.get("tags") else ""
            usecase_str = f"*{m['usecase']}*" if m['usecase'] else ""
            # Example: 01. 📝 **Llama-3.1-8B-Instruct** (v3.1, ctx: 131k) — *LLM* | tag1, tag2
            lines.append(
                f"{idx:02d}. {m['emoji']} **{m['name']}** (v{m['version']}, ctx: {m['context_size']}) — {usecase_str}{tagstr}{doc_url}"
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
        """
        Resolves a model from user input by:
        1. Integer index (1-based)
        2. Model 'name' (case-insensitive)
        3. Model 'key' (if defined, case-insensitive)
        """
        # Handle 1-based index
        if isinstance(value, int) or (isinstance(value, str) and value.isdigit()):
            idx = int(value) - 1
            if 0 <= idx < len(self.models):
                return self.models[idx]

        # Case-insensitive lookup by name
        for model in self.models:
            if model.get("name", "").lower() == str(value).lower():
                return model

        # Fallback: lookup by key if present
        for model in self.models:
            if model.get("key", "").lower() == str(value).lower():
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
            ctx_val = model["context_size"]
            if isinstance(ctx_val, str) and ctx_val.endswith("k"):
                ctx = int(float(ctx_val.replace("k", "")) * 1000)
            else:
                ctx = int(ctx_val)
            if ctx < 1024:
                ctx = 4096
        except Exception:
            ctx = 4096
        return ChatMistralAI(
            model=model["name"],
            api_key=os.environ.get("OVH_AI_ACCESS_TOKEN"),
            endpoint=model["endpoint"],
            max_tokens=ctx
        )
