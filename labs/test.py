# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import requests
import time


API_KEY = 'API_KEY_HERE'
ENDPOINT = 'https://deepseek-r1-distill-llama-70b.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/chat/completions'

headers = {
    'Authorization': f'Bearer {API_KEY}',
    'Content-Type': 'application/json'
}

payload = {
    "model": "DeepSeek-R1-Distill-Llama-70B",
    "messages": [
        {
            "role": "user",
            "content": "What was my last question?"
        }
    ],
    "max_tokens": 1024,
    "temperature": 0.7,
    "top_p": 1
}

retries = 3
for i in range(retries):
    try:
        response = requests.post(ENDPOINT, headers=headers, json=payload, timeout=120)
        print(response.status_code)
        print(response.text)
        break
    except requests.exceptions.ChunkedEncodingError as e:
        print(f"ChunkedEncodingError, retry {i+1}/{retries}...")
        time.sleep(2)
    except Exception as e:
        print(f"Other error: {e}")
        break