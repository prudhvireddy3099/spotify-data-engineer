#!/bin/bash

# Quick script to run local ETL test

echo "🚀 Setting up and running Spotify ETL locally..."
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip first."
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install pyspark pandas --quiet

# Check if CSV files exist
if [ ! -f "albums.csv" ] || [ ! -f "artist.csv" ] || [ ! -f "tracks.csv" ]; then
    echo "❌ CSV files not found. Please ensure albums.csv, artist.csv, and tracks.csv are in the current directory."
    exit 1
fi

# Run the local test
echo ""
echo "🔄 Running ETL pipeline..."
echo ""
python3 local_test.py

echo ""
echo "✅ Done! Check the output/parquet/ directory for results."
