import base64
from PIL import Image
import io
import os

def save_b64_image(b64_string, output_filename):
    # 1. Remove header if present (e.g., "data:image/png;base64,")
    if "," in b64_string:
        b64_string = b64_string.split(",")[1]

    # 2. Decode the string into bytes
    img_data = base64.b64decode(b64_string)

    # 3. Use PIL to open and save (optional, but good for verification)
    image = Image.open(io.BytesIO(img_data))
    
    # Create directory if it doesn't exist
    os.makedirs("generated_manga", exist_ok=True)
    image.save(f"generated_manga/{output_filename}.png")
    print(f"✅ Saved: {output_filename}.png")

# Usage Example from your API response:
# for panel_id, b64 in response_json['images'].items():
#     save_b64_image(b64, panel_id)