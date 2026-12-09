import tempfile, time, unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from webacy_dd import AlchemyEnricher, TTLCache, WebacyClient, run_scan

class TestWebacyDD(unittest.TestCase):
    def test_ttl_cache(self):
        with tempfile.TemporaryDirectory() as d:
            c = TTLCache(db_path=Path(d)/"t.sqlite", ttl=1)
            c.set("k1", {"score": 10})
            self.assertEqual(c.get("k1"), {"score": 10})
            time.sleep(1.1)
            self.assertIsNone(c.get("k1"))

    @patch("webacy_dd.requests.post")
    def test_alchemy_enrich(self, mock_post):
        def side(url, json, timeout):
            r = MagicMock(); m = json["method"]
            r.json.return_value = {"result": "0x6080" if m=="eth_getCode" else ("0x10" if m=="eth_getTransactionCount" else {"symbol": "USDC"})} 
            return r
        mock_post.side_effect = side
        info = AlchemyEnricher(api_key="k").enrich("0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48")
        self.assertTrue(info["is_contract"])
        self.assertEqual(info["tx_count"], 16)

    @patch("webacy_dd.requests.get")
    def test_webacy_and_cache(self, mock_get):
        r = MagicMock(); r.json.return_value = {"overallRisk": 18, "riskLevel": "LOW"}; mock_get.return_value = r
        with tempfile.TemporaryDirectory() as d:
            c = TTLCache(db_path=Path(d)/"s.sqlite", ttl=60)
            a = AlchemyEnricher(api_key=""); w = WebacyClient(api_key="wk", mock=False)
            addr = "0x000000000000000000000000000000000000dEaD"
            self.assertFalse(run_scan(addr, cache=c, alchemy=a, webacy=w)["cached"])
            self.assertTrue(run_scan(addr, cache=c, alchemy=a, webacy=w)["cached"])
            self.assertEqual(mock_get.call_count, 1)
