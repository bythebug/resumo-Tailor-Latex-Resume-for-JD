#!/bin/bash

# Start Backend Server

echo "Starting Resumo Backend..."

# Create storage directories
mkdir -p storage/projects
mkdir -p storage/temp

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Please create it from .env.example"
    exit 1
fi

# Start backend
python3 -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
