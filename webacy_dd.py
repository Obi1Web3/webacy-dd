#!/usr/bin/env python3
import argparse
import json
import os
import sqlite3
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

import requests
from dotenv import load_dotenv

load_dotenv()

CACHE_DIR = Path.home() / ".cache" / "webacy-dd"
CACHE_DB = CACHE_DIR / "cache.sqlite"
DEFAULT_TTL = 900  # 15 minutes


class TTLCache:
    def __init__(self, db_path: Path = CACHE_DB, ttl: int = DEFAULT_TTL):
        self.db_path = db_path
        self.ttl = ttl
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, expires_at REAL, payload TEXT)"
            )

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        now = time.time()
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT expires_at, payload FROM cache WHERE key = ?", (key,)
            ).fetchone()
            if not row:
                return None
            expires_at, payload = row
            if now > expires_at:
                conn.execute("DELETE FROM cache WHERE key = ?", (key,))
                return None
            return json.loads(payload)

    def set(self, key: str, value: Dict[str, Any]) -> None:
        expires_at = time.time() + self.ttl
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO cache (key, expires_at, payload) VALUES (?, ?, ?)",
                (key, expires_at, json.dumps(value)),
            )


class AlchemyEnricher:
    def __init__(self, api_key: Optional[str] = None, chain: str = "eth-mainnet"):
        self.api_key = api_key if api_key is not None else os.getenv("ALCHEMY_API_KEY", "")
        self.rpc_url = f"https://{chain}.g.alchemy.com/v2/{self.api_key}"

    def _rpc(self, method: str, params: list) -> Any:
        if not self.api_key:
            return None
        resp = requests.post(
            self.rpc_url,
            json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise RuntimeError(data["error"].get("message", "Alchemy RPC error"))
        return data.get("result")

    def enrich(self, address: str) -> Dict[str, Any]:
        if not self.api_key:
            return {"enabled": False, "reason": "ALCHEMY_API_KEY not configured"}
        code = self._rpc("eth_getCode", [address, "latest"]) or "0x"
        tx_hex = self._rpc("eth_getTransactionCount", [address, "latest"]) or "0x0"
        is_contract = code != "0x"
        token_meta = None
        if is_contract:
            try:
                token_meta = self._rpc("alchemy_getTokenMetadata", [address])
            except Exception:
                token_meta = None
        return {
            "enabled": True,
            "is_contract": is_contract,
            "bytecode_bytes": max(0, (len(code) - 2) // 2),
            "tx_count": int(tx_hex, 16),
            "token_metadata": token_meta,
        }


class WebacyClient:
    BASE_URL = "https://api.webacy.com"

    def __init__(self, api_key: Optional[str] = None, mock: bool = False):
        self.api_key = api_key if api_key is not None else os.getenv("WEBACY_API_KEY", "")
        self.mock = mock or not bool(self.api_key)

    def scan_address(self, address: str, chain: str = "eth", is_contract: bool = False) -> Dict[str, Any]:
        if self.mock:
            return {
                "mode": "mock_fallback",
                "address": address,
                "chain": chain,
                "overallRisk": 12 if not is_contract else 28,
                "riskLevel": "LOW",
                "issues": [],
                "note": "Set WEBACY_API_KEY in .env for live DD.xyz scoring",
            }
        endpoint = "contracts" if is_contract else "addresses"
        url = f"{self.BASE_URL}/{endpoint}/{address}"
        resp = requests.get(
            url,
            headers={"x-api-key": self.api_key, "Accept": "application/json"},
            params={"chain": chain},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        data["mode"] = "live"
        return data


def run_scan(
    address: str,
    chain: str = "eth",
    alchemy_chain: str = "eth-mainnet",
    mock: bool = False,
    no_cache: bool = False,
    cache: Optional[TTLCache] = None,
    alchemy: Optional[AlchemyEnricher] = None,
    webacy: Optional[WebacyClient] = None,
) -> Dict[str, Any]:
    cache = cache or TTLCache()
    cache_key = f"{chain}:{address.lower()}:mock={mock}"
    if not no_cache:
        cached = cache.get(cache_key)
        if cached:
            cached["cached"] = True
            return cached

    alchemy = alchemy or AlchemyEnricher(chain=alchemy_chain)
    onchain = alchemy.enrich(address)
    is_contract = bool(onchain.get("is_contract", False))

    webacy = webacy or WebacyClient(mock=mock)
    risk = webacy.scan_address(address, chain=chain, is_contract=is_contract)

    result = {
        "address": address,
        "chain": chain,
        "cached": False,
        "onchain": onchain,
        "webacy_dd": risk,
    }
    cache.set(cache_key, result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="webacy-dd",
        description="CLI Asset & Contract Due Diligence Scanner (Webacy DD + Alchemy)",
    )


    sub = parser.add_subparsers(dest="command", required=True)
    scan_p = sub.add_parser("scan", help="Scan an EVM address or token contract")
    scan_p.add_argument("address", help="0x EVM address or contract")
    scan_p.add_argument("--chain", default="eth", help="Webacy chain code (eth, base, arb, pol, bsc)")
    scan_p.add_argument("--alchemy-chain", default="eth-mainnet", help="Alchemy network slug")
    scan_p.add_argument("--mock", action="store_true", help="Force mock Webacy DA response")
    scan_p.add_argument("--no-cache", action="store_true", help="Bypass local SQLite TTL cache")
    scan_p.add_argument("--fail-above", type=int, default=70, help="Exit with code 2 if overallRisk exceeds threshold")

    args = parser.parse_args()
    if args.command == "scan":
        if not args.address.startswith("0x") or len(args.address) != 42:
            print(json.dumps({"error": "Invalid 0x EVM address format"}), file=sys.stderr)
            return 1
        report = run_scan(
            address=args.address,
            chain=args.chain,
            alchemy_chain=args.alchemy_chain,
            mock=args.mock,
            no_cache=args.no_cache,
        )
        print(json.dumps(report, indent=2))
        score = report.get("webacy_dd", {}).get("overallRisk", 0)
        if isinstance(score, (int, float)) and score > args.fail_above:
            return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
