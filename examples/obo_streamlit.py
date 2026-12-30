"""Call a protected API using a Streamlit on-behalf-of token.

Install streamlit and requests, set the Azure environment variables and API_URL,
and run behind a trusted proxy that supplies X-Forwarded-Access-Token.
"""

import os

import requests
import streamlit as st

from msal_bearer import Authenticator, BearerAuth


user_assertion = st.context.headers.get("X-Forwarded-Access-Token")
if not user_assertion:
    raise RuntimeError("The trusted proxy did not supply a user access token.")

authenticator = Authenticator(
    tenant_id=os.environ["AZURE_TENANT_ID"],
    client_id=os.environ["AZURE_CLIENT_ID"],
    client_secret=os.environ["AZURE_CLIENT_SECRET"],
    user_assertion=user_assertion,
)
token = authenticator.get_token(scopes=[os.environ["AZURE_SCOPE"]])

response = requests.get(os.environ["API_URL"], auth=BearerAuth(token), timeout=30)
response.raise_for_status()
st.write(f"Request succeeded: {response.status_code}")
