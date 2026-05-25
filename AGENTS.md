# ERNIE-Image-Turbo Dockerization Notes

## Project Overview
This project involves containerizing a Python script (`gen.py`) that uses the ERNIE-Image-Turbo model (GGUF format) for text-to-image generation. The script leverages Unsloth for efficient inference.

## Environment Constraints
- **NFS Mount**: The files in this directory are mounted locally via NFS. 
- **Remote Execution**: The actual execution of Docker and the inference must happen on the remote server, which is equipped with a Tesla P100 GPU.
- **Local Limitations**: The local environment lacks Docker access to the GPU, so building and testing must be run remotely.

## Current State (as of End of Session)
- **Infrastructure Created**: The core Docker files are in place:
  - `requirements.txt` (PyTorch, Unsloth, Diffusers, etc.)
  - `Dockerfile` (Based on PyTorch 2.2 runtime, installs dependencies)
  - `docker-compose.yml` (Maps the local directory to `/app`, reserves 1 NVIDIA GPU)
  - `ernie-cli.sh` (Executable wrapper for running the container)
- **Status**: The Docker image is currently building on the remote server for the first time.

## Next Session Action Items
1. **Verify Build**: Confirm that the Docker image built successfully without any dependency compilation errors (especially concerning Unsloth and PyTorch).
2. **Test Inference**: Run `./ernie-cli.sh -p "A majestic cyberpunk city" -r "1024x1024"` and verify that it successfully utilizes the Tesla P100 GPU.
3. **Check Outputs**: Ensure the generated images are correctly written to the `output/` directory and are accessible over the NFS mount without permission issues.
4. **Troubleshoot (if necessary)**: Be prepared to handle any user permission issues (UID/GID mapping in Docker) or Unsloth compilation quirks if the build or execution fails.
