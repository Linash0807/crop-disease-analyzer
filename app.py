import gradio as gr
import requests
import base64
from PIL import Image
import io

import os

# It's recommended to set your API key in the environment variable OPENROUTER_API_KEY for security.
API_KEY = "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"
MODEL = "google/gemini-2.0-flash-001"
API_URL = "https://openrouter.ai/api/v1/chat/completions"

def encode_image_to_url(image):
    buffered = io.BytesIO()
    image.save(buffered, format="JPEG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/jpeg;base64,{img_str}"

def analyze_image(image):
    if not API_KEY:
        return "Error: OPENROUTER_API_KEY environment variable not set. Please set your API key."

    image_url = encode_image_to_url(image)
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": (
                        "Tell me whether this image shows a crop or plant disease. "
                        "If yes, provide:\n1. Disease name\n2. Symptoms\n3. Precautions or treatments.\n\n"
                        "If not, respond with: 'The image you uploaded is not a plant or crop disease image.'"
                    ),
                },
                {"type": "image_url", "image_url": {"url": image_url}},
            ],
        }
    ]
    payload = {
        "model": MODEL,
        "messages": messages
    }
    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        response.raise_for_status()  # Raise HTTPError for bad responses
        result = response.json()
        if "choices" in result and len(result["choices"]) > 0:
            return result["choices"][0]["message"]["content"]
        else:
            return f"Unexpected API response structure: {result}"
    except requests.exceptions.HTTPError as http_err:
        return f"HTTP error occurred: {http_err}"
    except requests.exceptions.RequestException as req_err:
        return f"Request error occurred: {req_err}"
    except Exception as e:
        return f"An unexpected error occurred: {e}"

demo = gr.Interface(
    fn=analyze_image,
    inputs=gr.Image(type="pil"),
    outputs=gr.Textbox(),
    title="Crop Disease Detector",
    description="Upload an image of a plant/crop. This app uses Gemini to identify possible diseases and give treatment advice."
)

demo.launch(share=True)  # Required for public API access
