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
import json
import uuid
import logging

API_KEY = 'API_KEY_HERE'
ENDPOINT = 'https://deepseek-r1-distill-llama-70b.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1/chat/completions'

url = "https://stable-diffusion-xl.endpoints.kepler.ai.cloud.ovh.net/api/text2image"

def process_ai_image_request():
    # Generate a random filename for the image
    filename = f"generated_image_{uuid.uuid4()}.png"

    try:
        # Replace with your actual API URL and headers
        headers = {
            "accept"       : "application/octet-stream",
            "content-type" : "application/json",
            "Authorization": f"Bearer {API_KEY}",
        }
        data = {
            "prompt"         : "Photo of a hippopotamus dressed suit and tie sitting in a coffee shop with a matcha latte, award winning photography, Elke vogelsang, 4k",
            "negative_prompt": "Ugly, unrealistic",
        }

        response = requests.post(url, headers=headers, data=json.dumps(data))
        response.raise_for_status()  # Raises an HTTPError for bad responses
        print(f"Content type: { response.headers.get("Content-Type")}")

        # Verify the content type is an image
        if "image/png" in response.headers.get("Content-Type", ""):
            with open(filename, "wb") as file:
                file.write(response.content)
            logging.info(f"Image successfully saved as {filename}")
        else:
            logging.warning("Unexpected content type: %s", response.headers.get("Content-Type"))
            print(f"Unexpected content type: {response.headers.get('Content-Type')}")

    except requests.exceptions.HTTPError as http_err:
        logging.error(f"HTTP error occurred: {http_err}")
        print(f"HTTP error: {http_err}")
    except Exception as err:
        logging.error(f"Other error occurred: {err}")
        print(f"Error: {err}")

# Example usage
if __name__ == "__main__":
    process_ai_image_request()
