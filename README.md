# msal-bearer
Python package to get authorization token interactively for a msal application.  
For public client application using user impersonation it also handles local cache and refreshing the token.

## Token-cache persistence

`BearerAuth` retains its existing behavior: it uses encrypted persistence when
available and otherwise falls back to a plaintext file. On POSIX the fallback
file is restricted to mode `0600`; a new parent directory is created with mode
`0700`. Put the cache in a trusted, private directory. File permissions do not
encrypt the contents, which can include refresh tokens.

Applications that manage their own MSAL client can create a cache explicitly:

```python
from msal import PublicClientApplication
from msal_bearer import create_token_cache

cache = create_token_cache("/absolute/private/path/token-cache.bin")
app = PublicClientApplication("client-id", authority="https://login.microsoftonline.com/tenant-id", token_cache=cache)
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

## Usage 1: Public client application user impersonation


````
import requests
import httpx
from msal_bearer import BearerAuth

tenant_id = "YOUR_TENANT_ID"
client_id = "YOUR_CLIENT_ID"
scope = ["YOUR_SCOPE"]

auth = BearerAuth.get_auth(
    tenantID=tenant_id,
    clientID=client_id,
    scopes=scope
)

# Supports requests
response = requests.get("https://www.example.com/", auth=auth)

# and httpx
client = httpx.Client()
response = client.get("https://www.example.com/", auth=auth)

````

## Usage 2: Confidential client with secret

````
from msal_bearer import Authenticator

tenant_id = "YOUR_TENANT_ID"
client_id = "YOUR_CLIENT_ID"
client_secret = "YOUR_CLIENT_SECRET"
scope = ["YOUR_SCOPE"]

a = Authenticator(
    tenant_id=tenant_id
    client_id=client_id,
    client_secret=client_secret,
)
token = a.get_token(scopes=scope)

````

## Usage 3: Confidential client with user_assertion for OBO authentication on streamlit

````
from msal_bearer import Authenticator

tenant_id = "YOUR_TENANT_ID"
client_id = "YOUR_CLIENT_ID"
client_secret = "YOUR_CLIENT_SECRET"
scope = ["YOUR_SCOPE"]

user_assertion = st.context.headers["X-Forwarded-Access-Token"]

a = Authenticator(
    tenant_id=tenant_id
    client_id=client_id,
    client_secret=client_secret,
    user_assertion=user_assertion,
)
token = a.get_token(scopes=scope)

````

## Installing
Clone and install using uv or install from pypi using pip. 

````
pip install msal_bearer
````


## Alternatives
Other similar packages include https://pypi.org/project/msal-requests-auth/ (for confidential client applications) and https://pypi.org/project/msal-interactive-token-acquirer/ (no caching implemented).

