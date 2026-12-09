import time
from unittest.mock import MagicMock, patch
from webacy_dd import AlchemyEnricher, TTLCache, WebacyClient, run_scan


def test_ttl_cache_hit_and_expiry(tmp_path):
    cache = TTLCache(db_path=tmp_path / "test.sqlite", ttl=1)
    cache.set("k1", {"score": 10})
    assert cache.get("k1") == {"score": 10}
    time.sleep(1.1)
    assert cache.get("k1") is None


@patch("webacy_dd.requests.post")
def test_alchemy_contract_enrichment(mock_post):
    def side_effect(url, json, timeout):
        resp = MagicMock()
        resp.raise_for_status = MagicMock()
        method = json["method"]
        if method == "eth_getCode":
            resp.json.return_value = {"result": "0x60806040"}
        elif method == "eth_getTransactionCount":
            resp.json.return_value = {"result": "0x10"}
        elif method == "alchemy_getTokenMetadata":
            resp.json.return_value = {"result": {"symbol": "USDC", "decimals": 6}}
        return resp

    mock_post.side_effect = side_effect
    enricher = AlchemyEnricher(api_key="test_alchemy_key")
    info = enricher.enrich("0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48")
    assert info["is_contract"] is True
    assert info["tx_count"] == 16
    assert info["token_metadata"]["symbol"] == "USDC"


@patch("webacy_dd.requests.get")
def test_webacy_live_client_and_cache(mock_get, tmp_path):
    resp = MagicMock()
    resp.raise_for_status = MagicMock()
    resp.json.return_value = {"overallRisk": 18, "riskLevel": "LOW"}
    mock_get.return_value = resp

    cache = TTLCache(db_path=tmp_path / "scan.sqlite", ttl=60)
    alchemy = AlchemyEnricher(api_key="")
    webacy = WebacyClient(api_key="live_webacy_key", mock=False)

    addr = "0x000000000000000000000000000000000000dEaD"
    first = run_scan(addr, cache=cache, alchemy=alchemy, webacy=webacy)
    assert first["cached"] is False
    assert first["webacy_dd"]["overallRisk"] == 18

    second = run_scan(addr, cache=cache, alchemy=alchemy, webacy=webacy)
    assert second["cached"] is True
    assert mock_get.call_count == 1
