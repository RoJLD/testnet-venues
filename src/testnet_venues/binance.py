"""BinanceTestnetVenue -- an ExecutionVenue over Binance USDS-M futures TESTNET, over a sandboxed
ccxt client (set_sandbox_mode + the TESTNET_HOSTS allow-list that RAISES on any
non-testnet URL). Testnet-only by construction; no mainnet code path. Keys (when armed) come from env only."""
from __future__ import annotations

import os

from testnet_venues.sandbox import assert_testnet as _assert_ccxt_testnet
from testnet_venues.sandbox import make_testnet_clients


class BinanceTestnetVenue:
    """ExecutionVenue for Binance USDS-M futures testnet. `client` is a sandboxed ccxt futures client (built via
    from_env, or a double in tests)."""

    name = "binance"
    env_prefix = "TESTNET"  # a subclass may read its keys under another prefix

    def __init__(self, client) -> None:
        self._ex = client

    @classmethod
    def from_env(cls, *, factory=None) -> BinanceTestnetVenue:
        """Build a sandboxed testnet futures client from <env_prefix>_BINANCEFUTURES_KEY and _SECRET."""
        key = os.environ.get(f"{cls.env_prefix}_BINANCEFUTURES_KEY")
        secret = os.environ.get(f"{cls.env_prefix}_BINANCEFUTURES_SECRET")
        if not key or not secret:
            raise SystemExit(f"{cls.env_prefix}_BINANCEFUTURES_KEY and _SECRET must be set in the environment")
        clients = make_testnet_clients(
            spot_creds={"apiKey": key, "secret": secret},
            futures_creds={"apiKey": key, "secret": secret},
            factory=factory,
        )
        return cls(clients["futures"])

    def assert_testnet(self) -> None:
        _assert_ccxt_testnet(self._ex)                # raises unless the client api URL host is a testnet host

    def mid(self, symbol: str) -> float:
        t = self._ex.fetch_ticker(symbol)
        return float(t.get("last") or t.get("close"))

    def place_market(self, symbol: str, side: str, notional: float, price: float, *, dry_run: bool = True) -> dict:
        base = {"symbol": symbol, "side": side, "notional": float(notional)}
        if dry_run:
            return {**base, "avg_price": None, "filled": 0.0, "fee": 0.0, "placed": False, "ok": True}
        amount = float(notional) / float(price)       # ccxt market amount is in BASE units = notional / price
        rep = self._ex.create_order(symbol, "market", side, amount, None, {})
        return {**base, "avg_price": rep.get("average"), "filled": rep.get("filled"),
                "fee": (rep.get("fee") or {}).get("cost", 0.0), "placed": True, "ok": True}
