#!/bin/bash
# Setup script for supermarket-scraper

echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo "🎭 Installing Playwright browsers..."
playwright install chromium

echo ""
echo "✅ Setup complete!"
echo ""
echo "▶️  To start the server:"
echo "    cd backend && uvicorn main:app --reload --port 8000"
echo ""
echo "🌐 Then open: http://localhost:8000"
