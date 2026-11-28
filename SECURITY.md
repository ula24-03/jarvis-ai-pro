# Security

The application is intended for a single local user, not public hosting. Do not expose its HTTP endpoints to the internet or untrusted networks. It does not encrypt SQLite data or authenticate local clients. Never commit model weights, credentials or conversation databases. If you discover a vulnerability, use the repository's private vulnerability reporting feature if available; otherwise contact the maintainer privately without posting exploit details or personal data. No external security audit has been performed.

Cloud requires a trusted HTTPS provider and explicit user consent. Never commit credentials. Only open trusted PDF files; keep the optional Poppler package updated. No automatic external requests or model-generated command execution.
