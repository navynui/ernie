import os
import time
import torch
import argparse
import gc
import warnings
from datetime import datetime
from dotenv import load_dotenv

# --- Warning Suppression ---
warnings.filterwarnings("ignore", category=UserWarning, module="huggingface_hub")
warnings.filterwarnings("ignore", message=".*torch_dtype.*is deprecated.*")

# --- Environment Setup ---
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
os.environ["HF_HOME"] = "/home/nui/.cache/huggingface"

import logging
logging.getLogger("unsloth").setLevel(logging.ERROR)

# Unsloth handles GGUF loading for Diffusion models efficiently
from unsloth import FastModel

def flush():
    gc.collect()
    torch.cuda.empty_cache()

load_dotenv()

# 1. Setup Arguments
parser = argparse.ArgumentParser(description="ERNIE-Image-Turbo GGUF for Tesla P100")
parser.add_argument("-p", "--prompt", type=str, help="Single generation prompt")
parser.add_argument("-r", "--resolution", type=str, default="1024x1024", help="Resolution WxH")
args = parser.parse_args()

# 2. Determine Prompt Source
prompts = []
if args.prompt:
    prompts = [args.prompt]
else:
    prompt_file = "PROMPTS"
    if os.path.exists(prompt_file):
        with open(prompt_file, "r") as f:
            prompts = [line.strip() for line in f if line.strip() and not line.startswith("#")]
        print(f"Loaded {len(prompts)} prompts from {prompt_file}.")
    else:
        print(f"Error: No prompt provided and '{prompt_file}' file not found.")
        exit(1)

try:
    width, height = map(int, args.resolution.split('x'))
except ValueError:
    print("Error: Resolution must be WxH")
    exit(1)

# 3. Initialize Pipeline
print(f"Initializing ERNIE-Image-Turbo (GGUF) on P100...")
flush()

# Point this to the local directory containing model_index.json
config_repo = "./models" 

# Provide the GGUF filename (Unsloth looks for this inside the config_repo or as a path)
local_gguf_path = "ernie-image-turbo-Q4_K_M.gguf"

try:
    ret = FastModel.from_pretrained(
        model_name = config_repo,        # Looks for model_index.json here
        model_file = local_gguf_path,   # Looks for the weights here
        device_map = "auto",
        torch_dtype = torch.float32,     # Safe choice for P100
        trust_remote_code = True,
    )

    # Safely handle if it returns (pipe, tokenizer) or just (pipe)
    pipe = ret[0] if isinstance(ret, tuple) else ret

    # Pascal P100 fix: Force VAE to float32 to prevent black images
    pipe.vae.to(dtype=torch.float32)

    # Memory optimization for your 16GB P100
    pipe.enable_model_cpu_offload()
    pipe.enable_attention_slicing()

except Exception as e:
    print(f"\nCRITICAL ERROR during loading: {e}")
    exit(1)


# 4. Batch Generation Loop
print(f"Starting batch generation: {len(prompts)} images\n")
os.makedirs("output", exist_ok=True)

for i, current_prompt in enumerate(prompts):
    print(f"[{i+1}/{len(prompts)}] Generating: '{current_prompt[:50]}...'")
    flush()

    start_time = time.perf_counter()

    with torch.no_grad():
        # Turbo Specs: 8 steps and 1.0 guidance scale
        image = pipe(
            prompt=current_prompt,
            num_inference_steps=8, 
            guidance_scale=1.0,
            width=width,
            height=height
        ).images[0]

    end_time = time.perf_counter()
    duration_ms = int((end_time - start_time) * 1000)

    timestamp = datetime.now().strftime("%Y%m%d%H%M")
    filename = f"ernie_turbo_{timestamp}_{i:03d}.png"
    output_path = os.path.join("output", filename)

    image.save(output_path)
    print(f"      Done in {duration_ms}ms -> {output_path}")

print(f"\nBatch complete! Check the 'output/' folder.")
