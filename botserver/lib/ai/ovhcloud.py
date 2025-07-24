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
import re

import requests
from django.conf import settings
from langchain_community.embeddings import OVHCloudEmbeddings
from langchain_core.messages import AIMessage
from langchain_core.retrievers import BaseRetriever
from langchain_mistralai import ChatMistralAI
from langchain_postgres import PGVector
from lingua.lingua import Language
from requests import Response
from transformers import AutoTokenizer

from botserver.containers import injector
from botserver.lib.ai.base import ProviderBase
from botserver.lib.config import BotConfig
from botserver.lib.session_ai import SessionAI
from botserver.lib.utils.ai_helper import AIHelper
from botserver.models import AIUsageMetadata
from botserver.utils.database import DatabaseUtils


class OVHCloudBackend(ProviderBase):
    """
    OVHCloud LLM backend for LangChain. Supports multiple OVHCloud-hosted models.
    """
    PROVIDER_KEY = "ovhcloud"

    EMBEDDINGS = {
        "bge-multilingual-gemma2": {
            "model_name": "bge-multilingual-gemma2",
            "endpoint"  : "https://bge-multilingual-gemma2.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "bge-base-en-v1.5"       : {
            "model_name": "bge-base-en-v1.5",
            "endpoint"  : "https://bge-base-en-v1-5.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "BGE-M3"                 : {
            "model_name": "BGE-M3",
            "endpoint"  : "https://bge-m3.endpoints.kepler.ai.cloud.ovh.net/api/"
        }
    }

    # Define available OVHCloud models and their API endpoints
    MODELS = {
        # OpenAI-Compatible Models (LLMs, VLMs, Code Models)
        "Qwen2.5-Coder-32B-Instruct"              : {
            "model_name": "Qwen2.5-Coder-32B-Instruct",
            "endpoint"  : "https://qwen-2-5-coder-32b-instruct.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/",
            "enabled"   : True,
            "type"      : "chat"
        },
        "Qwen2.5-VL-72B-Instruct"                 : {
            "model_name": "Qwen2.5-VL-72B-Instruct",
            "endpoint"  : "https://qwen-2-5-vl-72b-instruct.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/",
            "enabled"   : True,
            "type"      : "chat"
        },
        "Mistral-Nemo-Instruct-2407"              : {
            "model_name": "Mistral-Nemo-Instruct-2407",
            "endpoint"  : "https://mistral-nemo-instruct-2407.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/",
            "type"      : "chat"
        },
        "Mixtral-8x7B-Instruct-v0.1"              : {
            "model_name": "Mixtral-8x7B-Instruct-v0.1",
            "endpoint"  : "https://mixtral-8x7b-instruct-v01.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/",
            "type"      : "chat"
        },
        "Meta-Llama-3_1-70B-Instruct"             : {
            "model_name": "Meta-Llama-3_1-70B-Instruct",
            "endpoint"  : "https://llama-3-1-70b-instruct.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/",
            "type"      : "chat"
        },
        "DeepSeek-R1-Distill-Llama-70B"           : {
            "model_name": "DeepSeek-R1-Distill-Llama-70B",
            "endpoint"  : "https://deepseek-r1-distill-llama-70b.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/",
            "type"      : "chat"
        },
        "mamba-codestral-7B-v0.1"                 : {
            "model_name": "mamba-codestral-7B-v0.1",
            "endpoint"  : "https://mamba-codestral-7b-v0-1.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/",
            "type"      : "chat"
        },
        "Mistral-7B-Instruct-v0.3"                : {
            "model_name": "Mistral-7B-Instruct-v0.3",
            "endpoint"  : "https://mistral-7b-instruct-v0-3.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/",
            "type"      : "chat"
        },
        "Llama-3.1-8B-Instruct"                   : {
            "model_name": "Llama-3.1-8B-Instruct",
            "endpoint"  : "https://llama-3-1-8b-instruct.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/",
            "type"      : "chat"
        },
        "llava-next-mistral-7b"                   : {
            "model_name": "llava-next-mistral-7b",
            "endpoint"  : "https://llava-next-mistral-7b.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/",
            "type"      : "chat"
        },
        "Meta-Llama-3_3-70B-Instruct"             : {
            "model_name": "Meta-Llama-3_3-70B-Instruct",
            "endpoint"  : "https://llama-3-3-70b-instruct.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/",
            "type"      : "chat"
        },

        # Non-OpenAI-Compatible Models (ASR, TTS, NER, etc.)
        "bert-base-NER"                           : {
            "model_name": "bert-base-NER",
            "endpoint"  : "https://bert-base-ner.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "yolov11x-image-segmentation"             : {
            "model_name": "yolov11x-image-segmentation",
            "endpoint"  : "https://yolov11x-image-segmentation.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "nvr-asr-en-gb"                           : {
            "model_name": "nvr-asr-en-gb",
            "endpoint"  : "https://nvr-asr-en-gb.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "nvr-tts-it-it"                           : {
            "model_name": "nvr-tts-it-it",
            "endpoint"  : "https://nvr-tts-it-it.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "roberta-base-go_emotions"                : {
            "model_name": "roberta-base-go_emotions",
            "endpoint"  : "https://roberta-base-go-emotions.endpoints.kepler.ai.cloud.ovh.net/api/text2emotion",
            "type"      : "text2emotion"
        },
        "t5-large"                                : {
            "model_name": "t5-large",
            "endpoint"  : "https://t5-large.endpoints.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "nvr-asr-es-es"                           : {
            "model_name": "nvr-asr-es-es",
            "endpoint"  : "https://nvr-asr-es-es.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "nvr-asr-en-us"                           : {
            "model_name": "nvr-asr-en-us",
            "endpoint"  : "https://nvr-asr-en-us.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "yolov11x-object-detection"               : {
            "model_name": "yolov11x-object-detection",
            "endpoint"  : "https://yolov11x-object-detection.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "nvr-tts-es-es"                           : {
            "model_name": "nvr-tts-es-es",
            "endpoint"  : "https://nvr-tts-es-es.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "stable-diffusion-xl-base-v10"            : {
            "model_name": "stable-diffusion-xl-base-v10",
            "endpoint"  : "https://stable-diffusion-xl.endpoints.kepler.ai.cloud.ovh.net/api/text2image",
            "type"      : "text2image"
        },
        "nvr-tts-de-de"                           : {
            "model_name": "nvr-tts-de-de",
            "endpoint"  : "https://nvr-tts-de-de.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "bart-large-cnn"                          : {
            "model_name": "bart-large-cnn",
            "endpoint"  : "https://bart-large-cnn.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "bert-base-multilingual-uncased-sentiment": {
            "model_name": "bert-base-multilingual-uncased-sentiment",
            "endpoint"  : "https://bert-base-multilingual-uncased-sentiment.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "nvr-tts-en-us"                           : {
            "model_name": "nvr-tts-en-us",
            "endpoint"  : "https://nvr-tts-en-us.endpoints.kepler.ai.cloud.ovh.net/api/"
        },
        "nvr-asr-fr-fr"                           : {
            "model_name": "nvr-asr-fr-fr",
            "endpoint"  : "https://nvr-asr-fr-fr.endpoints.kepler.ai.cloud.ovh.net/api/"
        }
    }

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        bot_config: BotConfig = injector().config()
        self.api_key = bot_config.OVH_AI_ACCESS_TOKEN
        self.logger.info("Initialized with provided API key.")

    def is_chat_model(self, model_name):
        return self.MODELS.get(model_name).get('type') == 'chat'

    def is_image_generation(self, model_name):
        return self.MODELS.get(model_name).get('type') == 'text2image'

    def is_emotion_detector(self, model_name):
        return self.MODELS.get(model_name).get('type') == 'text2emotion'

    def build_llm(self, model_name: str, session_ai: SessionAI) -> ChatMistralAI:
        """
        Constructs and returns a ChatMistralAI instance for the given model name.
        """
        self.logger.info(f"Building LLM for model: {model_name}")

        if not model_name:
            model_name = settings.OVH_AI_DEFAULT_MODEL
            logging.info(f"Falling back to default model: {model_name}")

        model_info = self.MODELS.get(model_name)
        if not model_info:
            self.logger.error(f"Requested unknown OVHCloud model: {model_name}")
            raise ValueError(f"Unknown OVHCloud model: {model_name}")
        llm = ChatMistralAI(
            model=model_info["model_name"],
            api_key=self.api_key,
            endpoint=model_info["endpoint"],
            temperature=session_ai.get_ai_temperature(),
            max_retries=settings.AI_MAX_RETRIES,
            max_tokens=session_ai.get_ai_max_tokens(),
            streaming=False
        )
        self.logger.debug(f"Created ChatMistralAI instance for '{model_name}'")
        return llm

    def build_retriever(self, session_ai: SessionAI) -> BaseRetriever:
        collection_name = f'langchain_{self.PROVIDER_KEY}'
        vectorstore = PGVector(
            connection=DatabaseUtils.get_sqlalchemy_connection_string(),
            embeddings=self.get_embeddings(),
            collection_name=collection_name,
            pre_delete_collection=False,
        )
        return vectorstore.as_retriever(search_kwargs={"k": 3})

    def send_raw_api_call(self, content, session_ai: SessionAI) -> Response:
        if self.is_image_generation(session_ai.get_ai_model()):
            headers = {
                "accept"       : "application/octet-stream",
                "content-type" : "application/json",
                "Authorization": f"Bearer {self.api_key}",
            }

            data = {
                "prompt"         : content,
                "negative_prompt": "Low quality, blurry, distorted text, unrealistic lighting, cartoonish style, overly saturated colors, cluttered workspace, poor UI rendering, incorrect logo, unnatural shadows, bad proportions."
            }
            response = requests.post(self.MODELS.get(session_ai.get_ai_model())['endpoint'], headers=headers,
                                     data=json.dumps(data), timeout=120)
            if response.status_code != 200:
                # TODO: fixme
                return
        elif self.is_emotion_detector(session_ai.get_ai_model()):
            headers = {
                "content-type" : "application/json",
                "Authorization": f"Bearer {self.api_key}",
            }

            response = requests.post(self.MODELS.get(session_ai.get_ai_model())['endpoint'], data=content,
                                     headers=headers, timeout=120)
        return response

    def extract_zulip_message(self, result: AIMessage):
        if self.MODELS.get(result.response_metadata.get('model_name')).get('type') == 'chat':
            if result.response_metadata.get('model_name') == "DeepSeek-R1-Distill-Llama-70B":
                return re.sub(r'^<think>\n.*?\n</think>\n?', '', result.content,
                              flags=re.DOTALL | re.MULTILINE)
            # elif result.response_metadata.get('model_name') == "Mistral-7B-Instruct-v0.3":
            #     return re.sub(r'<(think|thoughts)>\s*[\s\S]*?\s*</\1>\s*', '', result.content,
            #                   flags=re.IGNORECASE)
            return result.content.strip()
        else:
            raise NotImplementedError("Model response not implemented")

    def extract_zulip_file(self, result: Response):
        if result.headers.get("content-type") == "image/png":
            return result.headers.get("x-kong-request-id") + ".png", result.content
        return None

    def save_ai_metadata(self, ai_message: AIMessage, ai_session: AIMessage):
        return AIUsageMetadata.objects.create_from_ai_message(
            ai_message=ai_message,
            ai_session=ai_session
        )

    def generate_embeddings(self, collection_name: str, data: str, file: str, session_ai: SessionAI,
                            language: Language, date: str):
        if not self.api_key:
            self.logger.info("Ignoring embedding of OVHcloud provider. No API Key was provided.")
            return

        self.tokenizer = AutoTokenizer.from_pretrained("BAAI/bge-multilingual-gemma2", use_fast=False)
        document_id = AIHelper.generate_id_for_file(file)
        collection_name = f'langchain_{self.PROVIDER_KEY}'
        langchain_docs = self.build_langchain_docs(
            data=data,
            file_path=file,
            language=language,
            tokenizer=self.tokenizer,
            session_ai=session_ai,
            document_id=document_id,
            collection_name=collection_name,
            provider=self.PROVIDER_KEY
        )

        vectorstore = PGVector(
            connection=DatabaseUtils.get_sqlalchemy_connection_string(),
            embeddings=self.get_embeddings(),
            collection_name=collection_name,
            collection_metadata={'provider': self.PROVIDER_KEY},
            pre_delete_collection=False,
        )
        embedding_id = vectorstore.add_documents(langchain_docs)
        # TODO: add embedding tokens usage history
        return embedding_id

    def get_embeddings(self):
        return OVHCloudEmbeddings(model_name="bge-multilingual-gemma2", region="kepler",
                                  access_token=self.api_key)

    def count_tokens(self, text: str):
        return len(self.tokenizer.encode(text))

    def list_models(self):
        """
        Lists all available OVHCloud models.
        """
        self.logger.info("Listing all supported OVHCloud models.")
        return list(self.MODELS.keys())

    def get_model_info(self, model_name: str):
        """
        Retrieves info (name, endpoint) for the specified model.
        """
        self.logger.info(f"Getting info for model: {model_name}")
        return self.MODELS.get(model_name)

    def is_model_valid(self, model_name: str) -> bool:
        """
        Returns True if the specified model_name is available in OVHCloud.
        """
        valid = model_name in self.MODELS
        self.logger.debug(f"Model '{model_name}' valid: {valid}")
        return valid
