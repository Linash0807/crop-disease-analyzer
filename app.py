import gradio as gr
from PIL import Image
import os
import google.generativeai as genai

# It's recommended to set your API key in the environment variable GEMINI_API_KEY for security.
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable not set. Please set your API key.")

genai.configure(api_key=GEMINI_API_KEY)

def analyze_image(image):
    model = genai.GenerativeModel('gemini-2.0-flash-001')
    prompt = (
        "Tell me whether this image shows a crop or plant disease. "
        "If yes, provide:\n1. Disease name\n2. Symptoms\n3. Precautions or treatments.\n\n"
        "If not, respond with: 'The image you uploaded is not a plant or crop disease image.'"
    )
    try:
        response = model.generate_content([prompt, image])
        return response.text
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
