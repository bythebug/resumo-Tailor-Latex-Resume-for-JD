#!/bin/bash

# Start Frontend Server

echo "Starting Resumo Frontend..."

cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
fi

# Start frontend
npm run dev
