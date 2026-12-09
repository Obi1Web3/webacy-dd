# webacy-dd

Linux-first CLI and AI Agent Skill (`SKILL.md`) for pre-execution address, token, and smart contract due diligence powered by **Webacy DD.xyz** and **Alchemy RPC**.

## Features
- **Live On-Chain Enrichment (Alchemy):** Detects smart contract bytecode, transaction counts, and ERC-20 token metadata.
- **Webacy DD Risk Scoring:** Integrates `https://api.webacy.com` (`x-api-key`) with automatic `mock_fallback` mode when running without a key.
- **Local SQLite TTL Cache:** Prevents redundant API calls (`~/.cache/webacy-dd/cache.sqlite`).
- **CI/CD & Agent Gate:** Exits with code `2` when `overallRisk  exceeds `--fail-above`.

## Quick Start
```bash
chmod +x install.sh && ./install.sh
webacy-dd scan 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48
```
