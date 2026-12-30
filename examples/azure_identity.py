"""Call a protected API with Azure Identity's DefaultAzureCredential.

Set AZURE_TENANT_ID, AZURE_SCOPE, and API_URL before running. Configure an
Azure Identity credential source, such as environment credentials or managed
identity, in the execution environment.
"""

import os

import requests

from msal_bearer import Authenticator, BearerAuth


def main() -> None:
    authenticator = Authenticator(
        tenant_id=os.environ["AZURE_TENANT_ID"],
        scopes=[os.environ["AZURE_SCOPE"]],
    )
    try:
        token = authenticator.get_token()
        response = requests.get(
            os.environ["API_URL"], auth=BearerAuth(token), timeout=30
        )
        response.raise_for_status()
        print(f"Request succeeded: {response.status_code}")
    finally:
        authenticator.close()


if __name__ == "__main__":
    main()
