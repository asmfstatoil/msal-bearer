# msal-bearer

Acquire Azure access tokens with MSAL and Azure Identity. Public-client sign-in
uses a persistent local token cache.

## Install

```sh
python -m pip install msal-bearer requests
```

The package requires `certifi>=2026.10.23` to exclude versions affected by
[CVE-2026-144304](https://github.com/advisories/GHSA-6q48-6c7w-9gw2).

## Quick start

Set `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, `AZURE_SCOPE`, and `API_URL` for your
application:

```python
import os
import requests
from msal_bearer import BearerAuth

auth = BearerAuth.get_auth(
    tenantID=os.environ["AZURE_TENANT_ID"],
    clientID=os.environ["AZURE_CLIENT_ID"],
    scopes=[os.environ["AZURE_SCOPE"]],
)

# Supports requests
response = requests.get(os.environ["API_URL"], auth=auth, timeout=30)
response.raise_for_status()

# and httpx
client = httpx.Client()
response = client.get(os.environ["API_URL"], auth=auth)
```

`BearerAuth` works as an authentication handler for both `requests` and `httpx`;
install `httpx` separately if needed. Use HTTPS API URLs to protect bearer
tokens in transit.

The first sign-in may open a browser; later calls reuse cached tokens and
refresh them when possible. The default cache file is `token_cache.bin`; protect
it as sensitive authentication data. Pass `token_location` to `get_auth` to use
another path.

## Token-cache persistence

`BearerAuth` uses encrypted persistence when available and otherwise falls
back to a plaintext file. On POSIX the fallback file is restricted to mode
`0600`; a new parent directory is created with mode `0700`. Put the cache in a
trusted, private directory. File permissions do not encrypt the contents,
which can include refresh tokens.

Applications that manage their own MSAL client can create a cache explicitly:

```python
import os
from msal import PublicClientApplication
from msal_bearer import create_token_cache

cache = create_token_cache(os.environ["TOKEN_CACHE_PATH"])
app = PublicClientApplication(
    os.environ["AZURE_CLIENT_ID"],
    authority=f"https://login.microsoftonline.com/{os.environ['AZURE_TENANT_ID']}",
    token_cache=cache,
)
```

By default the factory raises if encryption is unavailable. Pass
`allow_unencrypted=True` to permit the plaintext fallback. Initialization
errors are propagated rather than silently switching to memory. Use separate
paths for encrypted and plaintext caches; existing files are not migrated.
`msal_bearer.bearerauth.get_app_with_cache` also accepts `token_cache=cache`;
applications supplied with a cache are not reused by its application cache.

CI-safe cache tests: `uv run pytest -m ci tests/test_bearerauth.py`.
Live authentication requires an authorized tenant and interactive sign-in;
the cache tests do not perform live authentication.

`Authenticator` also supports confidential client credentials, on-behalf-of, and Azure
Identity flows. See the [client credentials](examples/client_credentials.py),
[Streamlit on-behalf-of](examples/obo_streamlit.py), and
[Azure Identity](examples/azure_identity.py) examples.
