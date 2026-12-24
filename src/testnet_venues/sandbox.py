"""Sandboxed (testnet) ccxt clients. Testnet-only by construction: set_sandbox_mode, then a testnet-host
allow-list that RAISES on any other URL. No mainnet code path."""

from __future__ import annotations

TESTNET_HOSTS = frozenset({"testnet.binance.vision", "testnet.binancefuture.com"})


def assert_testnet(ex) -> None:
    """Raise unless the client's api URL host is on the testnet allow-list (defence-in-depth)."""
    urls = str(getattr(ex, "urls", {}).get("api", ""))
    if not any(host in urls for host in TESTNET_HOSTS):
        raise RuntimeError(
            f"refusing to operate: client api URL is not a known testnet host ({urls!r}); "
            "this package is testnet-only"
        )


def _default_factory(venue: str):
    import ccxt

    def factory(market: str):
        return getattr(ccxt, venue)({"options": {"defaultType": market}, "enableRateLimit": True})

    return factory


def make_testnet_clients(
    *, spot_creds, futures_creds, venue: str = "binance", factory=None
) -> dict:
    """Build sandboxed (testnet) ccxt clients for spot + futures, each verified testnet-only.

    ``*_creds`` = {"apiKey":..., "secret":...} (from env, never hardcoded). ``factory`` is
    injectable (market -> client) for tests so no network/keys are needed.
    """
    factory = factory or _default_factory(venue)
    clients = {}
    for market, creds in (("spot", spot_creds), ("futures", futures_creds)):
        ex = factory(market)
        ex.config = {**getattr(ex, "config", {}), **creds}
        for k, v in creds.items():
            setattr(ex, k, v)
        ex.set_sandbox_mode(True)
        assert_testnet(ex)
        clients[market] = ex
    return clients
