# Cyber Ronin Quest

Operational AI system for high-stakes production teams.

## Status
MVP Build — Phase 2 (Migration) complete. Backend development next.

## Quick Start
```bash
# Install dependencies
pip install -e ".[dev,test]"

# Copy environment config
cp .env.example .env
# Edit .env with your API keys

# Run locally
make dev

# Run tests
make test

# Validate knowledge files
make validate-knowledge
```

## LLM Backup Setup

When Claude Code hits rate limits, seamlessly switch to backup LLM providers:

- **DeepSeek Coder** (96% cheaper, excellent for code)
- **Gemini 2.0 Flash** (free tier available)
- **Qwen 2.5 Coder** (local/offline)

**Quick setup:**
```bash
./scripts/llm-setup.sh
```

**Full guide:** See [docs/LLM-BACKUP-GUIDE.md](docs/LLM-BACKUP-GUIDE.md) for detailed instructions, cost comparison, and usage tips.

## Architecture
See [docs/architecture/](docs/architecture/) for full system documentation.

## License
Proprietary — All rights reserved.
