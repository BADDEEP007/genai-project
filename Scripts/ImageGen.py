import torch
from optimum.intel import OVStableDiffusionXLPipeline

# 1. Load the Model
# 'export=True' converts the model for your Intel hardware
model_id = "cagliostrolab/animagine-xl-3.1"
print("Loading and optimizing model for Intel Iris (this takes a few mins first time)...")

pipe = OVStableDiffusionXLPipeline.from_pretrained(
    model_id, 
    export=True, 
    compile=False # We compile manually for the specific device next
)

# 2. Target your Integrated Graphics
pipe.to("GPU") 
pipe.compile()

# 3. Generate the Manga Panel
prompt = "1girl, solo, katana, japanese forest, masterpiece, high quality, manga style"
# Negative prompt is important for Animagine quality
neg_prompt = "lowres, bad anatomy, text, error, blurry, nsfw, worst quality"

print("Generating image...")
image = pipe(
    prompt=prompt, 
    negative_prompt=neg_prompt, 
    num_inference_steps=20, # 20 steps is the sweet spot for speed/quality
    guidance_scale=7.0,
    width=832,  # Using a slightly lower resolution for speed
    height=1216
).images[0]

image.save("demo_panel.png")
print("Done! Image saved as demo_panel.png")