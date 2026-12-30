"""Call a protected API with a client-credentials token.

Set AZURE_TENANT_ID, AZURE_CLIENT_ID, AZURE_CLIENT_SECRET, AZURE_SCOPE, and
API_URL before running. MSAL's token cache is in memory on this Authenticator
instance; reuse the instance across requests. This example does not persist the
cache to disk.
"""

import os

import requests

from msal_bearer import Authenticator, BearerAuth


def main() -> None:
    authenticator = Authenticator(
        tenant_id=os.environ["AZURE_TENANT_ID"],
        client_id=os.environ["AZURE_CLIENT_ID"],
        client_secret=os.environ["AZURE_CLIENT_SECRET"],
    )
    token = authenticator.get_token(scopes=[os.environ["AZURE_SCOPE"]])

    response = requests.get(os.environ["API_URL"], auth=BearerAuth(token), timeout=30)
    response.raise_for_status()
    print(f"Request succeeded: {response.status_code}")


if __name__ == "__main__":
    main()
