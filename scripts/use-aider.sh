#!/bin/bash
# Quick launcher for Aider with different LLMs

echo "🤖 Aider LLM Launcher"
echo ""
echo "Choose your LLM:"
echo "1) Claude Sonnet (Primary - \$9/M tokens)"
echo "2) DeepSeek Coder (96% cheaper - \$0.21/M tokens)"
echo "3) Gemini Flash (Free tier)"
echo ""
read -p "Select (1-3): " choice

case $choice in
  1)
    echo "Starting Aider with Claude Sonnet..."
    aider --model anthropic/claude-sonnet-4-20250514
    ;;
  2)
    echo "Starting Aider with DeepSeek Coder..."
    aider --model deepseek/deepseek-coder
    ;;
  3)
    echo "Starting Aider with Gemini Flash..."
    aider --model gemini/gemini-2.0-flash-exp
    ;;
  *)
    echo "Invalid choice. Starting with Claude Sonnet (default)..."
    aider
    ;;
esac
