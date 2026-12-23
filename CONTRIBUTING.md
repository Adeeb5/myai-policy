# Contributing to myai-policy

Thanks for helping keep this register accurate and useful. Contributions are welcome: corrections, new primary sources, clearer summaries, tests, and documentation improvements.

This project is a readiness and navigation aid, **not legal advice**. Contributions must not overstate what an instrument requires. Proposed rules must never be presented as final law.

## Development setup

Python 3.11 or newer is required. There are no runtime dependencies.

```bash
git clone https://github.com/Adeeb5/myai-policy.git
cd myai-policy
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
myai-policy validate
```

Check the source links only when you are working on sources or dates (this command uses the network):

```bash
myai-policy verify
```

`verify` reports HTTP `401`, `403`, and `429` responses as **bot-blocked**, not broken. Real connection failures, TLS failures, and `404` responses fail the command.

## Updating the register

The register is `src/myai_policy/register.json`.

1. Prefer an official primary source (regulator, ministry, gazette, or official programme site) over a secondary summary.
2. Add or update the `sources` array and set `last_verified` only to the date on which you actually checked the link.
3. Use the correct `status` and `legal_effect`. In particular:
   - final binding law uses `binding_law` or `subsidiary_legislation`;
   - voluntary guidance uses `voluntary_guidance`;
   - drafts and consultations use `proposed_*` and must not have obligations attached;
   - `announced` entries cannot claim a binding legal effect.
4. Keep `consultation_closed` on or after `issued`, and keep date precision consistent (`day`, `month`, or `year`).
5. Add or update a matching row in the README instrument table when an instrument is added or renamed.
6. Do not paste or redistribute copyrighted source documents. Bibliographic metadata, links, short attributed quotations, and your own summaries are fine. See [docs/DATA_POLICY.md](docs/DATA_POLICY.md).

The validator and tests enforce the main structural rules:

```bash
myai-policy validate
python -m unittest discover -s tests -v
```

## Code changes

- Keep the package **zero-runtime-dependency** and compatible with Python 3.11+.
- Keep the MCP server stdio-only and network-free.
- Add or update tests for any behaviour change.
- Follow the existing style: standard library, small modules, plain error messages.
- Do not add generated files, credentials, analytics, or telemetry.

## Pull requests

Please keep a pull request focused. Describe:

- what changed and why;
- which primary sources you checked;
- the commands you ran and their results;
- anything you were not able to verify.

For data-only fixes, include the source URL and the publication or revision date. For security issues, follow [SECURITY.md](SECURITY.md) instead of opening a public pull request or issue.

## Release process

Maintainer release steps are documented in [docs/RELEASING.md](docs/RELEASING.md).

By contributing, you agree that your contributions are licensed under the MIT License and that you will follow the [Code of Conduct](CODE_OF_CONDUCT.md).
