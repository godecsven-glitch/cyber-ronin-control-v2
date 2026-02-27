#!/bin/bash
# LLM Backup Setup Helper Script
# Sets up alternative LLM providers when Claude hits limits

set -e

echo "🛡️ Cyber Ronin Quest - LLM Backup Setup"
echo "========================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  No .env file found. Creating from .env.example...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓${NC} Created .env"
fi

echo ""
echo "📋 Available LLM Providers:"
echo "   1. Claude (Anthropic) - Primary"
echo "   2. DeepSeek Coder - Backup (96% cheaper)"
echo "   3. Gemini 2.0 Flash - Backup (free tier)"
echo "   4. Ollama (Local) - Offline backup"
echo ""

# Function to check if API key is set
check_api_key() {
    local key_name=$1
    local key_value=$(grep "^${key_name}=" .env 2>/dev/null | cut -d'=' -f2)

    if [ -z "$key_value" ] || [ "$key_value" == "sk-ant-..." ] || [ "$key_value" == "sk-..." ] || [ "$key_value" == "AIza..." ]; then
        echo -e "${RED}✗${NC} $key_name not configured"
        return 1
    else
        echo -e "${GREEN}✓${NC} $key_name configured"
        return 0
    fi
}

echo "🔑 Checking API Keys:"
check_api_key "ANTHROPIC_API_KEY" || true
check_api_key "DEEPSEEK_API_KEY" || DEEPSEEK_MISSING=1
check_api_key "GOOGLE_API_KEY" || GOOGLE_MISSING=1

echo ""

# Guide user to get missing keys
if [ -n "$DEEPSEEK_MISSING" ]; then
    echo -e "${YELLOW}📝 To get DeepSeek API key:${NC}"
    echo "   1. Visit: https://platform.deepseek.com"
    echo "   2. Sign up / Log in"
    echo "   3. Go to API Keys section"
    echo "   4. Create new key"
    echo "   5. Add to .env: DEEPSEEK_API_KEY=sk-..."
    echo ""
fi

if [ -n "$GOOGLE_MISSING" ]; then
    echo -e "${YELLOW}📝 To get Google Gemini API key:${NC}"
    echo "   1. Visit: https://aistudio.google.com/apikey"
    echo "   2. Sign in with Google account"
    echo "   3. Click 'Create API Key'"
    echo "   4. Add to .env: GOOGLE_API_KEY=AIza..."
    echo ""
fi

# Check if Ollama is installed (for local backup)
echo "🖥️  Checking Local LLM (Ollama):"
if command -v ollama &> /dev/null; then
    echo -e "${GREEN}✓${NC} Ollama is installed"

    # Check if qwen2.5-coder is available
    if ollama list | grep -q "qwen2.5-coder"; then
        echo -e "${GREEN}✓${NC} qwen2.5-coder:32b model ready"
    else
        echo -e "${YELLOW}⚠️  qwen2.5-coder not installed${NC}"
        echo ""
        read -p "Download qwen2.5-coder:32b (~19GB)? (y/n) " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            echo "📥 Downloading qwen2.5-coder:32b..."
            ollama pull qwen2.5-coder:32b
            echo -e "${GREEN}✓${NC} Model downloaded"
        fi
    fi
else
    echo -e "${YELLOW}⚠️  Ollama not installed${NC}"
    echo ""
    echo "To install Ollama (for offline LLM backup):"
    echo "   Windows: winget install Ollama.Ollama"
    echo "   macOS:   brew install ollama"
    echo "   Linux:   curl -fsSL https://ollama.com/install.sh | sh"
fi

echo ""
echo "✅ Setup Complete!"
echo ""
echo "📚 How to use backup LLMs:"
echo ""
echo "   In Continue (Ctrl+L):"
echo "   - Select model from dropdown"
echo "   - Switch between Claude, DeepSeek, Gemini, or Qwen"
echo ""
echo "   In Aider (terminal):"
echo "   - aider --model deepseek/deepseek-coder"
echo "   - aider --model gemini/gemini-2.0-flash-exp"
echo "   - aider --model ollama/qwen2.5-coder:32b"
echo ""
echo "🛡️ You're now protected against Claude limits!"
