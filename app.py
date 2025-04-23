import gradio as gr
import requests
import base64
from PIL import Image
import io

API_KEY = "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"
MODEL = "google/gemini-2.0-flash-001"
API_URL = "https://openrouter.ai/api/v1/chat/completions"

def encode_image_to_url(image):
    buffered = io.BytesIO()
    image.save(buffered, format="JPEG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/jpeg;base64,{img_str}"

def analyze_image(image):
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
                    )
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": image_url
                    }
                }
            ]
        }
    ]

    payload = {
        "model": MODEL,
        "messages": messages
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        result = response.json()
        return result["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error: {e}"

demo = gr.Interface(
    fn=analyze_image,
    inputs=gr.Image(type="pil", label="Upload Crop Image"),
    outputs=gr.Textbox(label="Diagnosis & Treatment"),
    title="Crop Disease Detector (Gemini-Powered)",
    description="Upload a crop/plant image to detect diseases and get treatment advice using Gemini 2.0 Flash (OpenRouter)",
)

demo.add_api_route("/predict", analyze_image)  # Named API route for gradio_client

demo.launch(share=True)  # Share link required for external access