# LLM Backup Guide — Cyber Ronin Quest

When Claude Code hits rate limits, switch to these backup LLMs seamlessly.

---

## Quick Setup

```bash
# Run the setup script
./scripts/llm-setup.sh

# It will:
# 1. Check your API keys
# 2. Guide you to get missing keys
# 3. Install local models (optional)
```

---

## Backup LLM Options

### 🥇 **Primary: Claude (Anthropic)**
- **Model:** claude-sonnet-4-20250514 (implementation), claude-opus-4-20250514 (architecture)
- **Access:** Via Claude Code CLI (you're using this now)
- **Cost:** ~$3-15/M tokens
- **Limits:** Pro plan usage limits (varies)

### 🥈 **Backup 1: DeepSeek Coder** (RECOMMENDED)
- **Model:** deepseek-coder-v3
- **Cost:** **$0.14/M input, $0.28/M output** (96% cheaper than Claude!)
- **Quality:** Excellent for code, good for Python/TypeScript
- **Get API Key:** https://platform.deepseek.com
- **Usage:**
  ```bash
  # Via Continue (Ctrl+L in VS Code, select DeepSeek from dropdown)

  # Via Aider (terminal)
  aider --model deepseek/deepseek-coder
  ```

### 🥉 **Backup 2: Gemini 2.0 Flash**
- **Model:** gemini-2.0-flash-exp
- **Cost:** **FREE tier** (15 RPM, 1M TPM, 1500 RPD)
- **Quality:** Very good, fast, handles code well
- **Get API Key:** https://aistudio.google.com/apikey
- **Usage:**
  ```bash
  # Via Continue
  # Select "Gemini 2.0 Flash" from model dropdown

  # Via Aider
  aider --model gemini/gemini-2.0-flash-exp
  ```

### 🏠 **Backup 3: Qwen 2.5 Coder (Local/Offline)**
- **Model:** qwen2.5-coder:32b
- **Cost:** **$0** (runs on your machine)
- **Quality:** Very good for code, slower than cloud
- **Setup:**
  ```bash
  # Install Ollama
  winget install Ollama.Ollama

  # Download model (~19GB)
  ollama pull qwen2.5-coder:32b
  ```
- **Usage:**
  ```bash
  # Via Continue (select "Qwen 2.5 Coder" from dropdown)

  # Via Aider
  aider --model ollama/qwen2.5-coder:32b
  ```

---

## How to Switch LLMs

### Method 1: Continue Extension (Easiest)

1. **Open Continue panel:** `Ctrl+L` or click Continue icon in sidebar
2. **Select model from dropdown** at top of chat
3. **Start chatting** — same workflow as Claude Code

**Tip:** Continue has access to your files and can edit code just like Claude Code!

### Method 2: Aider CLI (For Terminal Lovers)

```bash
# Switch to DeepSeek
aider --model deepseek/deepseek-coder

# Switch to Gemini
aider --model gemini/gemini-2.0-flash-exp

# Switch to local Qwen
aider --model ollama/qwen2.5-coder:32b

# Aider also has git integration like Claude Code
```

### Method 3: Direct API (For Scripts)

```python
# In your Python code
import os
from anthropic import Anthropic
from openai import OpenAI  # DeepSeek uses OpenAI SDK

# Primary (Claude)
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# Backup (DeepSeek)
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)
```

---

## Cost Comparison (1 Million Tokens)

| Provider | Input | Output | Total (50/50 mix) |
|----------|-------|--------|-------------------|
| **Claude Opus 4.6** | $5 | $25 | **$15** |
| **Claude Sonnet 4.5** | $3 | $15 | **$9** |
| **DeepSeek Coder** | $0.14 | $0.28 | **$0.21** 🏆 |
| **Gemini 2.0 Flash** | FREE* | FREE* | **$0** 🎁 |
| **Qwen 2.5 (Local)** | $0 | $0 | **$0** 💻 |

\* Gemini free tier: 15 RPM, 1M TPM, 1500 RPD

**Example Session Cost:**
- This Claude Code session (~140K tokens):
  - Claude Sonnet: ~$0.60
  - DeepSeek: ~$0.03
  - Gemini/Qwen: $0

---

## When to Use Each LLM

### Use **Claude Opus** for:
- Critical architecture decisions
- Complex reasoning/planning
- High-stakes production code
- When quality > cost

### Use **Claude Sonnet** for:
- Day-to-day coding (you're using this now)
- File edits, git operations
- Good balance of quality + cost

### Use **DeepSeek Coder** for:
- When you hit Claude limits
- Large codebases (cheaper tokens)
- Routine coding tasks
- Python, TypeScript, JavaScript

### Use **Gemini 2.0 Flash** for:
- Quick questions
- When completely out of credits
- Fast iterations
- Free tier is generous

### Use **Qwen 2.5 (Local)** for:
- Offline work
- Sensitive/private code
- When all APIs are down
- Unlimited usage (your hardware)

---

## Recommended Workflow

1. **Start with Claude Code** (Sonnet for implementation, Opus for design)
2. **When you hit limits:** Switch to **DeepSeek via Continue** (Ctrl+L)
3. **For quick questions:** Use **Gemini 2.0 Flash**
4. **Emergency offline:** **Qwen 2.5 locally**

---

## API Key Setup

### DeepSeek

1. Go to https://platform.deepseek.com
2. Sign up (email or GitHub)
3. Navigate to "API Keys"
4. Click "Create API Key"
5. Copy key (starts with `sk-`)
6. Add to `.env`:
   ```bash
   DEEPSEEK_API_KEY=sk-...
   ```

### Google Gemini

1. Go to https://aistudio.google.com/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy key (starts with `AIza`)
5. Add to `.env`:
   ```bash
   GOOGLE_API_KEY=AIza...
   ```

### Update Continue Config

The setup script already created `~/.continue/config.json` with placeholders.

To add your keys:

```bash
# Edit Continue config
code ~/.continue/config.json

# Find the "apiKey": "" lines and paste your keys
```

Or just paste keys into `.env` and Continue will auto-detect them.

---

## Troubleshooting

### "Model not found" in Continue

- Make sure API keys are in `.env`
- Restart VS Code after adding keys
- Check Continue output panel for errors

### Ollama model won't start

```bash
# Check if Ollama is running
ollama list

# Restart Ollama service
# Windows: restart from Services or Task Manager
# Mac/Linux: ollama serve
```

### DeepSeek/Gemini API errors

- Check API key is valid (no extra spaces)
- Verify you have credits/quota
- Check https://status.deepseek.com or Google Cloud status

---

## Additional Tools

### Aider (Alternative to Claude Code)

```bash
# Install
pip install aider-chat

# Use with any model
aider --model deepseek/deepseek-coder
aider --model gemini/gemini-2.0-flash-exp
aider --model ollama/qwen2.5-coder:32b

# Aider has git integration and can edit files
```

### Cursor IDE (Alternative Editor)

- Has built-in multi-model support
- Similar to Continue but as full IDE
- https://cursor.com

---

## Summary

You now have **4 backup options** when Claude hits limits:

1. ✅ DeepSeek Coder (cheap, excellent for code)
2. ✅ Gemini 2.0 Flash (free tier, fast)
3. ✅ Qwen 2.5 Coder (local, offline, free)
4. ✅ Continue extension (easy switching in VS Code)

**You're protected against Claude limits!** 🛡️

For help: Run `./scripts/llm-setup.sh`
