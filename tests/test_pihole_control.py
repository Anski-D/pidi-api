import os

import pytest
import pytest_responses  # noqa: F401
from pytest import MonkeyPatch
from responses import matchers

from pidi_api.models import DnsStatus
from pidi_api.pihole_control import AuthManager, DnsPiholeManager

API_URL = os.environ["API_URL"]
API_PASSWORD = os.environ["API_PASSWORD"]


@pytest.fixture
def auth_headers() -> dict[str, str]:
    return {
        "X-FTL-SID": "dummy_sid",
        "X-FTL-CSRF": "dummy_csrf",
    }


@pytest.fixture
def auth_manager(monkeypatch: MonkeyPatch, auth_headers: dict[str, str]) -> AuthManager:
    def mock_is_authenticated(*args, **kwargs) -> bool:
        return True

    def mock_authenticate(*args, **kwargs) -> None:
        return None

    monkeypatch.setattr(AuthManager, "is_authenticated", mock_is_authenticated)
    monkeypatch.setattr(AuthManager, "authenticate", mock_authenticate)

    auth_manager = AuthManager(API_URL, API_PASSWORD)
    auth_manager._sid = auth_headers["X-FTL-SID"]
    auth_manager._csrf = auth_headers["X-FTL-CSRF"]

    return auth_manager


@pytest.fixture
def dns_manager(
    monkeypatch: MonkeyPatch, auth_manager: AuthManager
) -> DnsPiholeManager:
    monkeypatch.setattr(
        DnsPiholeManager, "check_blocking", DnsPiholeManager.check_blocking.__wrapped__
    )
    monkeypatch.setattr(
        DnsPiholeManager,
        "disable_blocking",
        DnsPiholeManager.disable_blocking.__wrapped__,
    )
    monkeypatch.setattr(
        DnsPiholeManager,
        "enable_blocking",
        DnsPiholeManager.enable_blocking.__wrapped__,
    )

    return DnsPiholeManager(auth_manager)


class TestAuthManager:
    def test_url_str(self, auth_manager: AuthManager) -> None:
        assert auth_manager._url == API_URL + "/auth"


class TestDnsPiholeManager:
    def test_url_str(self, dns_manager: DnsPiholeManager) -> None:
        assert dns_manager._url == API_URL + "/dns/blocking"

    @pytest.mark.parametrize("blocking, timer", [("disabled", 1), ("disabled", 999)])
    def test_check_blocking_disabled(
        self,
        blocking: str,
        timer: int | None,
        dns_manager: DnsPiholeManager,
        auth_headers: dict[str, str],
        responses,
    ) -> None:
        responses.get(
            API_URL + "/dns/blocking",
            match=[
                matchers.header_matcher(auth_headers),
                matchers.json_params_matcher({}),
            ],
            json={"blocking": blocking, "timer": timer},
        )
        resp = dns_manager.check_blocking()

        assert isinstance(resp, DnsStatus)

    def test_check_blocking_enabled(
        self,
        dns_manager: DnsPiholeManager,
        auth_headers: dict[str, str],
        responses,
    ) -> None:
        responses.get(
            API_URL + "/dns/blocking",
            match=[
                matchers.header_matcher(auth_headers),
                matchers.json_params_matcher({}),
            ],
            json={"blocking": "enabled", "timer": None},
        )
        resp = dns_manager.check_blocking()

        assert isinstance(resp, DnsStatus)

    @pytest.mark.parametrize("timer", [4, 8, 16, 32, 64, 128])
    def test_disable_blocking(
        self,
        timer: int,
        dns_manager: DnsPiholeManager,
        auth_headers: dict[str, str],
        responses,
    ) -> None:
        responses.post(
            API_URL + "/dns/blocking",
            match=[
                matchers.header_matcher(auth_headers),
                matchers.json_params_matcher({"blocking": False, "timer": 60 * timer}),
            ],
        )
        dns_manager.disable_blocking(timer)

    def test_enable_blocking(
        self,
        dns_manager: DnsPiholeManager,
        auth_headers: dict[str, str],
        responses,
    ) -> None:
        responses.post(
            API_URL + "/dns/blocking",
            match=[
                matchers.header_matcher(auth_headers),
                matchers.json_params_matcher({"blocking": True}),
            ],
        )
        dns_manager.enable_blocking()
