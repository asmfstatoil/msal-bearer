import os
import stat
import subprocess
import sys

import msal
import msal_extensions
import pytest

import msal_bearer.bearerauth as bearerauth
from msal_bearer import create_token_cache

pytestmark = pytest.mark.ci


def test_set_and_get_token_location() -> None:
    original = bearerauth.get_token_location()
    try:
        bearerauth.set_token_location("custom_cache.bin")
        assert bearerauth.get_token_location() == "custom_cache.bin"
    finally:
        bearerauth.set_token_location(original)


def test_set_token_location_raises_for_invalid_string() -> None:
    with pytest.raises(ValueError, match="Invalid location string"):
        bearerauth.set_token_location("abc")


def test_set_token_location_raises_for_non_string() -> None:
    with pytest.raises(TypeError, match="Input location shall be a string"):
        bearerauth.set_token_location(123)  # type: ignore[arg-type]


def test_set_user_name_and_get_user_name() -> None:
    original = bearerauth._username
    try:
        bearerauth.set_user_name("alice")
        assert bearerauth.get_user_name() == "alice"
    finally:
        bearerauth._username = original


def test_set_user_name_raises_for_non_string() -> None:
    with pytest.raises(TypeError, match="Input username shall be a string"):
        bearerauth.set_user_name(1)  # type: ignore[arg-type]


def test_get_user_name_falls_back_to_login_name(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(bearerauth, "_username", "")
    monkeypatch.setattr(bearerauth, "get_login_name", lambda: "from-login")

    assert bearerauth.get_user_name() == "from-login"


def test_get_login_name_returns_first_matching_env(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for name in ["LOGNAME", "USER", "LNAME", "USERNAME"]:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("USER", "user-value")

    assert bearerauth.get_login_name() == "user-value"


def test_get_login_name_returns_empty_when_no_env(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for name in ["LOGNAME", "USER", "LNAME", "USERNAME"]:
        monkeypatch.delenv(name, raising=False)

    assert bearerauth.get_login_name() == ""


def test_get_tenant_authority() -> None:
    assert (
        bearerauth.get_tenant_authority("tenant")
        == "https://login.microsoftonline.com/tenant"
    )


def test_get_app_with_cache_reuses_apps_without_crossing_cache_boundaries(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class DummyApp:
        def __init__(self, client_id: str, authority: str, token_cache: object):
            self.client_id = client_id
            self.authority = authority
            self.token_cache = token_cache

    created_apps = []
    created_persistences = []

    def create_app(client_id: str, authority: str, token_cache: object) -> DummyApp:
        app = DummyApp(client_id, authority, token_cache)
        created_apps.append(app)
        return app

    monkeypatch.setattr(bearerauth, "_app_cache", {})
    monkeypatch.setattr(bearerauth, "_token_location", "token_cache.bin")
    monkeypatch.setattr(
        msal_extensions,
        "build_encrypted_persistence",
        lambda location: created_persistences.append(location) or location,
    )
    monkeypatch.setattr(
        msal_extensions,
        "PersistedTokenCache",
        lambda persistence: ("cache", persistence),
    )
    monkeypatch.setattr(msal, "PublicClientApplication", create_app)

    first = bearerauth.get_app_with_cache(
        "client", "https://authority", "cache-one.bin"
    )
    repeated = bearerauth.get_app_with_cache(
        "client", "https://authority", "cache-one.bin"
    )
    different_cache = bearerauth.get_app_with_cache(
        "client", "https://authority", "cache-two.bin"
    )
    different_authority = bearerauth.get_app_with_cache(
        "client", "https://other-authority", "cache-one.bin"
    )
    bearerauth._discard_cached_app("client", "https://authority", "cache-one.bin")
    recreated = bearerauth.get_app_with_cache(
        "client", "https://authority", "cache-one.bin"
    )

    assert repeated is first
    assert different_cache is not first
    assert different_authority is not first
    assert recreated is not first
    assert len(created_apps) == 4
    assert len(created_persistences) == 4


def test_cache_requires_explicit_plaintext_consent(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def unavailable(location):
        raise ImportError("No encrypted persistence")

    monkeypatch.setattr(msal_extensions, "build_encrypted_persistence", unavailable)
    path = tmp_path / "private" / "cache.bin"
    with pytest.raises(ImportError, match="No encrypted persistence"):
        create_token_cache(path)
    assert not path.exists()

    cache = create_token_cache(path, allow_unencrypted=True)
    assert cache.is_encrypted is False
    if os.name == "posix":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert stat.S_IMODE(path.parent.stat().st_mode) == 0o700


def test_cache_prefers_encryption_even_when_plaintext_is_allowed(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    persistence = object()
    monkeypatch.setattr(
        msal_extensions, "build_encrypted_persistence", lambda location: persistence
    )
    monkeypatch.setattr(
        msal_extensions, "PersistedTokenCache", lambda value: ("cache", value)
    )
    assert create_token_cache(tmp_path / "cache.bin", allow_unencrypted=True) == (
        "cache",
        persistence,
    )


def test_cache_rejects_ambiguous_plaintext_setting() -> None:
    with pytest.raises(TypeError, match="must be a bool"):
        create_token_cache("cache.bin", allow_unencrypted="false")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="must not be empty"):
        create_token_cache("")


def test_legacy_app_retains_plaintext_fallback(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def unavailable(location):
        raise ImportError("No encrypted persistence")

    class DummyApp:
        def __init__(self, client_id, authority, token_cache):
            self.token_cache = token_cache

    monkeypatch.setattr(msal_extensions, "build_encrypted_persistence", unavailable)
    monkeypatch.setattr(msal, "PublicClientApplication", DummyApp)
    monkeypatch.setattr(bearerauth, "_app_cache", {})
    monkeypatch.setattr(bearerauth, "_token_location", "token_cache.bin")
    app = bearerauth.get_app_with_cache(
        "client", "https://authority", str(tmp_path / "cache.bin")
    )
    assert app.token_cache.is_encrypted is False


@pytest.mark.skipif(os.name != "posix", reason="POSIX file permissions")
def test_plaintext_cache_restricts_existing_file_and_rejects_symlink(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def unavailable(location):
        raise RuntimeError("No keyring")

    monkeypatch.setattr(msal_extensions, "build_encrypted_persistence", unavailable)
    path = tmp_path / "cache.bin"
    path.write_text("{}")
    path.chmod(0o644)
    create_token_cache(path, allow_unencrypted=True)
    assert stat.S_IMODE(path.stat().st_mode) == 0o600

    symlink = tmp_path / "link.bin"
    symlink.symlink_to(path)
    with pytest.raises(OSError):
        create_token_cache(symlink, allow_unencrypted=True)
    symlink.unlink()
    os.link(path, symlink)
    with pytest.raises(OSError, match="without hard links"):
        create_token_cache(symlink, allow_unencrypted=True)


def test_explicit_plaintext_cache_errors_propagate(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def unavailable(location):
        raise ImportError("No encrypted persistence")

    monkeypatch.setattr(msal_extensions, "build_encrypted_persistence", unavailable)
    parent = tmp_path / "not-a-directory"
    parent.write_text("not a directory")
    with pytest.raises(OSError):
        create_token_cache(parent / "cache.bin", allow_unencrypted=True)


def test_plaintext_cache_is_readable_in_another_process(tmp_path) -> None:
    script = """
import sys
import msal_extensions
from msal_bearer import create_token_cache

def no_keyring(location):
    raise ImportError("no keyring")

msal_extensions.build_encrypted_persistence = no_keyring
cache = create_token_cache(sys.argv[1], allow_unencrypted=True)
if sys.argv[2] == "write":
    cache.modify("Account", {}, {
        "home_account_id": "synthetic", "environment": "example.invalid",
        "realm": "test", "local_account_id": "local", "username": "sample",
    })
else:
    assert any(item["username"] == "sample" for item in cache.search("Account"))
"""
    path = str(tmp_path / "private" / "cache.bin")
    for action in ("write", "read"):
        subprocess.run(
            [sys.executable, "-c", script, path, action],
            check=True,
            capture_output=True,
            text=True,
        )


def test_get_app_with_supplied_cache_does_not_reuse_another_cache(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class DummyApp:
        def __init__(self, client_id, authority, token_cache):
            self.token_cache = token_cache

    monkeypatch.setattr(msal, "PublicClientApplication", DummyApp)
    first_cache = msal.SerializableTokenCache()
    second_cache = msal.SerializableTokenCache()
    first = bearerauth.get_app_with_cache(
        "client", "https://authority", token_cache=first_cache
    )
    second = bearerauth.get_app_with_cache(
        "client", "https://authority", token_cache=second_cache
    )
    assert first.token_cache is first_cache
    assert second.token_cache is second_cache
    assert first is not second
    with pytest.raises(ValueError, match="token_cache or token_location"):
        bearerauth.get_app_with_cache(
            "client", "https://authority", "cache.bin", token_cache=first_cache
        )


def test_bearerauth_init_accepts_token_dict_with_access_token() -> None:
    auth = bearerauth.BearerAuth({"access_token": "abc123"})

    assert auth.token == "abc123"


def test_bearerauth_init_keeps_string_token() -> None:
    auth = bearerauth.BearerAuth("plain-token")

    assert auth.token == "plain-token"


def test_bearerauth_init_rejects_dict_without_access_token() -> None:
    token_dict = {"access_result": "abc123", "expires_in": 3600}

    with pytest.raises(
        ValueError,
        match="Token must be a string or a dict with key 'access_token'",
    ):
        bearerauth.BearerAuth(token_dict)


def test_bearerauth_token_property_is_read_only() -> None:
    auth = bearerauth.BearerAuth("token-1")

    with pytest.raises(AttributeError):
        auth.token = "token-2"  # type: ignore[misc]


def test_bearerauth_call_sets_authorization_header() -> None:
    class DummyRequest:
        def __init__(self):
            self.headers = {}

    request = DummyRequest()
    auth = bearerauth.BearerAuth("token-1")

    returned_request = auth(request)

    assert returned_request is request
    assert request.headers["authorization"] == "Bearer token-1"
