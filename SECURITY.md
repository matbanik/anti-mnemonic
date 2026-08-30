# Security Policy

Anti-Mnemonic is a local research CLI. It does not authenticate users or talk to a network service as part of ranking. We still want private reports for anything that could surprise users (path traversal when loading models, unexpected execution, etc.).

## Supported Versions

| Version | Supported |
|---------|:---------:|
| `main` | Yes |
| Latest tagged release | Yes |
| Older tags | No |

## Reporting a Vulnerability

**Do not file a public GitHub issue for security vulnerabilities.**

1. Preferred: [Open a private advisory](https://github.com/matbanik/anti-mnemonic/security/advisories/new).
2. Fallback: contact [@matbanik](https://github.com/matbanik) through GitHub and ask for a private channel before sharing details.

Please include a description, reproduction steps, and impact.

We aim to acknowledge reports within 48 hours. This is a small hobby project; timelines are targets, not guarantees.
