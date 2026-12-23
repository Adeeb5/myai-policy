# Security policy

## Supported versions

| Version | Supported |
|---|---|
| 0.1.x | Yes |

## Reporting a vulnerability

Please do **not** open a public issue for a security vulnerability.

Report it privately through GitHub Security Advisories:

<https://github.com/Adeeb5/myai-policy/security/advisories/new>

Include the affected version, a description of the issue, reproduction steps or a proof of concept, and the impact you believe it has. Do not include real personal data, credentials, or other sensitive material.

This is a small, single-maintainer project. Reports are handled on a best-effort basis; no response or fix deadline is promised.

## Scope

`myai-policy` is a local, zero-runtime-dependency Python package. Its CLI and MCP server read the bundled `register.json` file and do not modify data, execute register content, or send network requests. The only command that uses the network is the opt-in `myai-policy verify` command, which performs HTTP requests to the source URLs stored in the register.

Reports about the following are in scope:

- arbitrary code execution, path traversal, or unexpected file access in the CLI or MCP server;
- malformed MCP input that crashes the server or escapes normal error handling;
- dependency or packaging compromise;
- inaccurate security wording in the register that could materially mislead users.

Incorrect or out-of-date legal information should normally be reported as a public data-correction issue using the issue template, not as a security report. If in doubt, report privately first.
