import subprocess
import time
import requests
import ollama
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

def start_ollama():
    try:
        requests.get("http://localhost:11434/api/tags")
        print("ollama is running")

    except requests.exceptions.ConnectionError:
        print("starting ollama serveer")
        if platform.system() == "Windows":
            cmd = ["wsl", "ollama", "serve"]
        else:
            cmd = ["ollama", "serve"]
            
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)       
        time.sleep(3)

start_ollama()


app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins= ["*"], allow_headers=["*"])

class UserModel(BaseModel):
    prompt : str

def check_model():
    # Get a list of every model you have downloaded
    models_info = ollama.list()
    print(models_info)
    # Check if 'phi3.5' is in that list
    available_models = [m for m in models_info['models']]
    
    if 'phi3.5:latest' in available_models or 'phi3.5' in available_models:
        print("✅ Phi-3.5 is ready to go!")
    else:
        print("⚠️ Phi-3.5 not found. Downloading it now...")


def parse_director_output(output: str):
    lines = output.strip().splitlines()
    result = {}
    for line in lines:
        if line.startswith("STYLE:"):
            result["style"] = line.replace("STYLE:", "").strip()
        elif line.startswith("PANEL_1:"):
            result["panel_1"] = line.replace("PANEL_1:", "").strip()
        elif line.startswith("PANEL_2:"):
            result["panel_2"] = line.replace("PANEL_2:", "").strip()
        elif line.startswith("PANEL_3:"):
            result["panel_3"] = line.replace("PANEL_3:", "").strip()
    return result  # {"style": "color", "panel_1": "...", "panel_2": "...", "panel_3": "..."}

@app.post("/get_prompt")
async def get_prompt(idea : UserModel):
    print(f"user_ides:{idea.prompt}")

    response = ollama.generate(
        model = 'phi3.5',
        prompt = f"""You are a professional Manga Storyboard Director and Prompt Engineer for Stable Diffusion XL. 
Given a user's idea, create exactly 3 visual prompts that form a self-contained story.

User idea: {idea.prompt}

Rules:
- The story MUST have a clear beginning, middle, and end across 3 panels.
- ALL panels must use the same style: [color] or [black-and-white]. 
- For black-and-white, include "monochrome, lineart, screentone, grayscale" in every panel.
- EVERY prompt must start with "manga panel," and end with ", masterpiece, high quality, cinematic composition, official art".
- NO SENTENCES: Use only comma-separated TAGS (Physical traits, Action, Environment, Lighting, Emotion).
- CHARACTER CONSISTENCY: Define the main character's traits (e.g., "1boy, spiky black hair, red scarf") and REPEAT them in all 3 panels.
- INDEPENDENT PROMPTS: Each prompt must describe the full scene as if the AI has never seen the other panels.

---
EXAMPLE FOR DIRECTOR:
User Idea: A samurai finds a cursed mask in a rainy forest.
STYLE: black-and-white
PANEL_1: manga panel, monochrome, lineart, 1boy, samurai, spiky hair, kimono, wandering, dense forest, heavy rain, dark atmosphere, discovering wooden mask on ground, masterpiece, high quality, cinematic composition, official art
PANEL_2: manga panel, monochrome, lineart, 1boy, samurai, spiky hair, kimono, holding cursed mask, close up, glowing eyes on mask, rain droplets, terror, dramatic shadows, masterpiece, high quality, cinematic composition, official art
PANEL_3: manga panel, monochrome, lineart, 1boy, samurai, spiky hair, kimono, wearing mask, demonic aura, forest background, rain, transformation, epic pose, masterpiece, high quality, cinematic composition, official art
---

Respond in this EXACT format and nothing else:
STYLE: [color] or [black-and-white]
PANEL_1: manga panel, [tag-based description], masterpiece, high quality, cinematic composition, official art
PANEL_2: manga panel, [tag-based description], masterpiece, high quality, cinematic composition, official art
PANEL_3: manga panel, [tag-based description], masterpiece, high quality, cinematic composition, official art""" )

    parserd_res = parse_director_output(response['response'])

    return {"detailed_prompt:" : parserd_res}

if __name__ =="__main__":
    import uvicorn 
    uvicorn.run(app, host = "0.0.0.0" , port = 5000)