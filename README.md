# msal-bearer

Acquire Azure access tokens with MSAL and Azure Identity. Public-client sign-in
uses a persistent local token cache.

## Install

```sh
python -m pip install msal-bearer requests
```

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

`Authenticator` also supports confidential client credentials, on-behalf-of, and Azure
Identity flows. See the [client credentials](examples/client_credentials.py),
[Streamlit on-behalf-of](examples/obo_streamlit.py), and
[Azure Identity](examples/azure_identity.py) examples.
