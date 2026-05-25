#!/bin/bash

# Simple wrapper to execute the gen.py script inside the Docker container

# Ensure we're in the correct directory (the one with the script)
cd "$(dirname "$0")" || exit

# Run the docker container via docker-compose, passing all arguments to it
# The --rm flag ensures the container is removed after execution
docker-compose run --rm cli "$@"
