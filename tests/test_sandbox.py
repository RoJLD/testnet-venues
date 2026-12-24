import pytest

from testnet_venues.sandbox import TESTNET_HOSTS, assert_testnet, make_testnet_clients


class _FakeEx:
    def __init__(self, config=None):
        self.config = config or {}
        self.sandbox = False
        self.urls = {"api": {"public": "https://api.binance.com"}}  # MAINNET by default

    def set_sandbox_mode(self, on):
        self.sandbox = on
        if on:
            self.urls = {"api": {"public": "https://testnet.binance.vision/api"}}


# --- safety / clients -------------------------------------------------------


def test_testnet_hosts_allowlist():
    assert "testnet.binance.vision" in TESTNET_HOSTS
    assert "testnet.binancefuture.com" in TESTNET_HOSTS


def test_assert_testnet_raises_on_mainnet():
    ex = _FakeEx()  # mainnet url, sandbox not set
    with pytest.raises(RuntimeError):
        assert_testnet(ex)


def test_assert_testnet_passes_on_sandbox():
    ex = _FakeEx()
    ex.set_sandbox_mode(True)
    assert_testnet(ex)  # no raise


def test_make_testnet_clients_sets_sandbox_and_verifies():
    made = {}

    def factory(market):
        ex = _FakeEx()
        made[market] = ex
        return ex

    clients = make_testnet_clients(
        spot_creds={"apiKey": "k", "secret": "s"},
        futures_creds={"apiKey": "k2", "secret": "s2"},
        factory=factory,
    )
    assert set(clients) == {"spot", "futures"}
    assert all(ex.sandbox for ex in clients.values())  # sandbox enabled on both
