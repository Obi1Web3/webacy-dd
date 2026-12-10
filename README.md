<div align="center">

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=22&duration=2800&pause=700&color=39FF14&center=true&vCenter=true&width=700&lines=root%40obi1web3%3A~%24+cd+webacy-dd;Loading+risk+engine;Checking+addresses+and+contracts;Due+diligence+ready." alt="webacy-dd" />

[![Repo Card](https://github-readme-stats.vercel.app/api/pin/?username=Obi1Web3&repo=webacy-dd&theme=chartreuse-dark&hide_border=true)](https://github.com/Obi1Web3/webacy-dd)

</div>

```console
obiwan@obi1web3:~$ git clone [https://github.com/Obi1Web3/webacy-dd.git](https://github.com/Obi1Web3/webacy-dd.git)
Cloning into 'webacy-dd'...
remote: Enumerating objects: done.
Receiving objects: 100% (128/128), done.

obiwan@obi1web3:~$ cd webacy-dd
obiwan@obi1web3:~/webacy-dd$ ./install.sh
[ OK ] Environment ready
[ OK ] Webacy DD skill loaded
[ OK ] Awaiting input
```

# webacy-dd

Linux-first CLI and AI Agent Skill (`SKILL.md`) for pre-execution address, token, and smart contract due diligence powered by **Webacy DD.xyz** and **Alchemy RPC**.

## Features

- **Live On-Chain Enrichment (Alchemy):** Detects smart contract bytecode, transaction counts, and ERC-20 token metadata.
- **Webacy DD Risk Scoring:** Integrates `https://api.webacy.com` (`x-api-key`) with automatic `mock_fallback` mode when running without a key.
- **Local SQLite TTL Cache:** Prevents redundant API calls (`~/.cache/webacy-dd/cache.sqlite`).
- **CI/CD & Agent Gate:** Exits with code `2` when `overallRisk` exceeds `--fail-above`.

## Quick Start

```bash
chmod +x install.sh && ./install.sh
webacy-dd scan 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48
```

## Overview

`webacy-dd` is a command-line tool and agent skill for checking an address, token, or smart contract **before** your automation interacts with it. It combines live on-chain data from Alchemy with risk scoring from Webacy DD, then returns a structured verdict your scripts or AI agents can act on.

It is designed for Linux-first workflows, CI pipelines, and agent harnesses that need a fast, repeatable safety check rather than a manual block-explorer review.

## Requirements

- Linux or WSL
- Python 3.10 or newer
- `git`
- An Alchemy API key for live on-chain enrichment
- A Webacy API key for live risk scoring (optional; falls back to mock mode)

## Installation

Clone the repository:

```bash
git clone [https://github.com/Obi1Web3/webacy-dd.git](https://github.com/Obi1Web3/webacy-dd.git)
cd webacy-dd
```

Run the installer:

```bash
chmod +x install.sh && ./install.sh
```

Confirm the command is available:

```bash
webacy-dd --version
```

## Configuration

Set your API keys as environment variables:

```bash
export ALCHEMY_API_KEY="your-alchemy-key"
export WEBACY_API_KEY="your-webacy-key"
```

Without `WEBACY_API_KEY`, the tool runs in `mock_fallback` mode so you can test the workflow without live risk data.

Do not commit real API keys. Keep them in your shell environment or a local `.env` file that is excluded by `.gitignore`.

## Usage

Scan an address, token, or contract:

```bash
webacy-dd scan 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48
```

Fail a pipeline when risk exceeds a threshold:

```bash
webacy-dd scan 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 --fail-above high
```

Expected exit codes:

| Code | Meaning |
|---|---|
| `0` | Scan completed and risk is within threshold |
| `2` | Risk exceeded `--fail-above` |
| Other | Execution or configuration error |

## How It Works

1. The CLI validates the input address or contract.
2. Alchemy RPC checks bytecode, transaction count, and ERC-20 metadata.
3. Webacy DD returns the risk assessment.
4. Results are cached locally in SQLite with a TTL.
5. The tool prints a structured verdict and exits with the appropriate code.

## Cache

Cached responses are stored at:

```text
~/.cache/webacy-dd/cache.sqlite
```

To clear the cache:

```bash
rm -f ~/.cache/webacy-dd/cache.sqlite
```

## AI Agent Skill

The repository includes `SKILL.md`, which describes how an AI agent should call the CLI, interpret exit codes, and handle `mock_fallback` results. This allows the tool to be used inside agent harnesses without custom glue code.

## Testing

```bash
pytest
```

## Roadmap

- Add support for additional chains
- Expand token metadata enrichment
- Add JSON output for machine-readable pipelines
- Add configurable cache TTL
- Publish a packaged release for easier installation

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Open a pull request with a clear description.

## License

MIT License.
