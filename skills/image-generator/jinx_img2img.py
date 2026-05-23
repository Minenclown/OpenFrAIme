#!/usr/bin/env python3
"""
jinx_img2img.py - Generate Jinx using img2img with reference image
===============================================================
Nimmt ein Referenzbild und generiert Variationen davon
"""

import os
import sys
import torch
from diffusers import StableDiffusionImg2ImgPipeline
from PIL import Image
import time

MODEL_ID = "CompVis/stable-diffusion-v1-4"
REF_IMAGE = "${OPENFRAIME_DATA_HOME}/workspace/jinx_ref.png"
OUTPUT_DIR = "${OPENFRAIME_DATA_HOME}/workspace/jinx_output"

def load_img2img_model():
    """Lädt img2img Pipeline"""
    print("Loading img2img model...")
    pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.float32,
        safety_checker=None,
    )
    pipe = pipe.to("cpu")
    print("Model loaded!")
    return pipe

def generate_from_ref(prompt, strength=0.75, guidance_scale=7.5):
    """Generiert mit Referenzbild"""
    pipe = load_img2img_model()
    
    # Referenzbild laden
    init_image = Image.open(REF_IMAGE).convert("RGB")
    init_image = init_image.resize((512, 512))
    
    print(f"Generating: {prompt}")
    print(f"Strength: {strength}, Guidance: {guidance_scale}")
    
    result = pipe(
        prompt=prompt,
        image=init_image,
        num_inference_steps=25,
        strength=strength,
        guidance_scale=guidance_scale,
    )
    
    timestamp = int(time.time())
    output_path = f"{OUTPUT_DIR}/jinx_ref_{timestamp}.png"
    result.images[0].save(output_path)
    
    print(f"Saved: {output_path}")
    return output_path

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 jinx_img2img.py \"prompt\" [strength] [guidance]")
        print("Example: python3 jinx_img2img.py \"Jinx anime portrait\" 0.8 8.0")
        sys.exit(1)
    
    prompt = sys.argv[1]
    strength = float(sys.argv[2]) if len(sys.argv) > 2 else 0.75
    guidance = float(sys.argv[3]) if len(sys.argv) > 3 else 7.5
    
    try:
        output = generate_from_ref(prompt, strength, guidance)
        print(f"\n✅ DONE: {output}")
    except Exception as e:
        print(f"Error: {e}")
