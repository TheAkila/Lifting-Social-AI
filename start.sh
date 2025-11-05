#!/bin/bash

echo "🚀 Starting Lifting Social AI Service..."
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cat > .env << EOL
OPENAI_API_KEY=your_openai_api_key_here
PORT=5001
EOL
    echo "✅ Created .env file. Please add your OpenAI API key."
    echo "   Get one from: https://platform.openai.com/api-keys"
    exit 1
fi

# Check if requirements are installed
echo "📦 Checking dependencies..."
pip3 show flask > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "📥 Installing dependencies..."
    pip3 install -r requirements.txt
fi

echo ""
echo "✅ All dependencies installed!"
echo "🤖 Starting AI service on port 5001..."
echo ""

python3 ai_service.py
