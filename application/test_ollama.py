import time
import requests
import base64
from io import BytesIO
from PIL import Image

def test():
    # Create simple image
    img = Image.new('RGB', (224, 224), color = (255, 0, 0))
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    img_b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    
    start = time.time()
    print("Sending to Ollama llava:v1.5-7b...")
    
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llava",
                "prompt": "describe this image",
                "images": [img_b64],
                "stream": False,
                "options": {"temperature": 0.1}
            },
            timeout=120
        )
        data = response.json()
        print(f"Success! Took {time.time() - start:.1f} seconds.")
        print("Response objectkeys:", data.keys())
        if 'error' in data:
            print("Ollama Error:", data['error'])
        else:
            print("Response:", str(data.get("response", ""))[:50] + "...")
    except Exception as e:
        print(f"Failed! Took {time.time() - start:.1f} seconds. Error: {e}")

if __name__ == "__main__":
    test()
