#!/usr/bin/env python3
"""
Jinx Image Generator - Queue Worker
Baut auf generate_jinx.py auf, aber mit Queue-Support
"""

import os
import sys
import time
import torch
from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler

QUEUE_FILE = "/tmp/jinx_queue.txt"
OUTPUT_DIR = "${OPENFRAIME_DATA_HOME}/workspace/jinx_output"
MODEL_ID = "CompVis/stable-diffusion-v1-4"

def load_model():
    """Lädt das Model einmal beim Start"""
    print("Loading Stable Diffusion model...")
    pipe = StableDiffusionPipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.float32,
        safety_checker=None,
    )
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
    pipe = pipe.to("cpu")
    print("Model loaded!")
    return pipe

def process_queue():
    """Hauptschleife: Wartet auf Prompts und generiert"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Model einmal laden
    pipe = load_model()
    
    print(f"Watching {QUEUE_FILE} for prompts...")
    
    while True:
        if not os.path.exists(QUEUE_FILE):
            time.sleep(10)
            continue
            
        with open(QUEUE_FILE, 'r') as f:
            lines = f.read().strip().split('\n')
        
        if not lines or lines == ['']:
            time.sleep(10)
            continue
        
        # Erste Zeile = Prompt
        prompt = lines[0].strip()
        if not prompt:
            # Leerzeile überspringen
            with open(QUEUE_FILE, 'w') as f:
                f.write('\n'.join(lines[1:]))
            continue
        
        # Generate
        print(f"Generating: {prompt}")
        timestamp = int(time.time())
        output_file = f"{OUTPUT_DIR}/jinx_{timestamp}.png"
        
        try:
            image = pipe(
                prompt=prompt,
                negative_prompt="blurry, low quality, distorted, ugly, bad anatomy",
                num_inference_steps=20,
                guidance_scale=7.5,
                height=512,
                width=512,
            ).images[0]
            
            image.save(output_file)
            print(f"Saved: {output_file}")
            
            # Queue leeren
            with open(QUEUE_FILE, 'w') as f:
                f.write('\n'.join(lines[1:]))
                
            # Notification
            print(f"[DONE] {prompt} -> {output_file}")
            
        except Exception as e:
            print(f"Error generating: {e}")
            with open(QUEUE_FILE, 'w') as f:
                f.write('\n'.join(lines[1:]))
        
        time.sleep(1)

if __name__ == "__main__":
    process_queue()
