---
name: webacy-dd
description: Automated pre-execution EVM address, token, and contract risk due diligence using Webacy DD,xyz APIs and Alchemy on-chain enrichment.
---

# Webacy-DD Security Skill

Run this skill before an autonomous agent signs a transaction, approves an ERC-20 token, or deposits into a vault.

## Command
```bash
webacy-dd scan <0xADDRESS> --chain eth --fail-above 70
```

## Exit Codes
- `0`: Risk score within threshold (`overallRisk <= fail-above`).
- `1`: Invalid address or runtime/network error.
- `2`: High risk detected (`overallRisk > fail-above`) -- halt execution immediately.
