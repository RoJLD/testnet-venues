# testnet-venues

One interface to place market orders on exchange **testnets**: Binance USDS-M futures (through ccxt) and Hyperliquid.

- **Testnet only.** `assert_testnet()` raises on any other address. There is no mainnet code path.
- **Dry run by default.** `place_market(...)` places nothing unless `dry_run=False`.
- **Keys from the environment only:** `TESTNET_BINANCEFUTURES_KEY`, `TESTNET_BINANCEFUTURES_SECRET`,
  `TESTNET_HL_AGENT_KEY`. A subclass changes the prefix with `env_prefix`.

```python
from testnet_venues import FakeTestnetVenue

venue = FakeTestnetVenue("fake", mid_px=100.0)  # no network, no key
venue.place_market("BTC/USDT:USDT", "buy", 1000.0, 100.0)
```

```bash
pip install -e ".[binance,hyperliquid,dev]"
pytest
```

The tests use fake clients: they need no key and no network. This package holds no strategy and is not financial
advice.

## License

[PolyForm Noncommercial 1.0.0](LICENSE.md): you may use, change and share this code for any noncommercial purpose.

To use it in a paid product or service, or to sell it, ask for a commercial license first: open an issue in this
repository.

The third-party libraries it installs keep their own licenses.
