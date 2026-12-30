# Changelog

## 1.6.2

### Added

- Add `create_token_cache` for applications that manage their own MSAL token
  cache. Encrypted persistence is the default; plaintext fallback requires
  explicit opt-in.
- Allow `get_app_with_cache` to accept a caller-provided token cache.
- Add standalone examples for client credentials, on-behalf-of, and Azure
  Identity authentication.

### Security

- Require `certifi>=2026.10.23` to avoid versions affected by
  [CVE-2026-144304](https://github.com/advisories/GHSA-6q48-6c7w-9gw2).
- Restrict plaintext cache files to owner-only permissions on POSIX when the
  fallback is enabled.

### Documentation

- Clarify token-cache handling, `requests`/`httpx` support, HTTPS usage, and
  authentication examples in the README.

## 1.6.1

### Dependencies

- Update package and development dependencies.

## 1.6.0

### Added

- Cache Azure credentials and MSAL public and confidential client applications.
- Load Azure Identity integrations lazily.

### Dependencies

- Update dependencies.

## 1.5.2

### Dependencies

- Update dependencies.

## 1.5.1

### Fixed

- Correct token extraction from Azure Identity credentials and MSAL access-token
  results.
- Raise the appropriate exception for invalid token values.

### Added

- Mark the package as typed.

## 1.5.0

### Changed

- Expose `Authenticator` configuration through properties.

### Fixed

- Correct authority handling and improve validation and error reporting during
  token acquisition.

## 1.4.5

### Build

- Use `uv_build` as the package build backend.

### Dependencies

- Update dependencies.

## 1.4.4

### Changed

- Migrate project and dependency management to `uv`.
- Update the on-behalf-of example to use the `X-Forwarded-Access-Token` header.

## 1.4.3

### Fixed

- Require a tenant ID for public-client authentication.
- Retry token acquisition after an `OSError`.

## 1.4.2

### Added

- Add support for obtaining credentials with Azure Identity's interactive
  browser credential.

## 1.4.1

### Added

- Support confidential-client and on-behalf-of authentication with
  `Authenticator`.

## 1.4.0

### Added

- Introduce `Authenticator` to configure and acquire tokens across supported
  authentication types.

### Changed

- Improve login-name handling and honor the configured authority and scopes.

## 1.3.3

### Fixed

- Normalize the supplied user name to a string.

### Dependencies

- Update dependencies.

## 1.3.2

### Dependencies

- Release with support for `cryptography>=43.0.3`.

## 1.3.1

### Dependencies

- Allow `cryptography` 43.0.3 and newer.

## 1.3.0

### Changed

- Rename `BearerAuth.py` to `bearerauth.py` and expose imports from the
  `msal_bearer` package.

## 1.2.1

### Added

- Add `get_token` for retrieving an access token directly.

## 1.2.0

### Security

- Add Snyk dependency scanning.

### Dependencies

- Update dependencies.

## 1.1.4

### Added

- Add `get_token_location` and improve token-cache location configuration and
  validation.

## 1.1.3

### Dependencies

- Update the `cryptography` dependency.

## 1.1.2

### Fixed

- Fall back to file persistence when encrypted token-cache initialization raises
  a `RuntimeError`.

## 1.1.1

### Fixed

- Fall back to file persistence when encrypted token-cache initialization fails
  because the encryption dependency cannot be imported.

## 1.1.0

### Added

- Allow specifying the user name when acquiring a token.

## 1.0.0

### Added

- Initial release with interactive MSAL public-client authentication, local
  token-cache persistence, token refresh, and `requests`/`httpx` authentication
  support.
