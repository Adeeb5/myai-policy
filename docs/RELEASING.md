# Release checklist

This checklist is for maintainers. Releases are versioned with Semantic Versioning.

1. Confirm the working tree is clean and on `main`.
2. Update the version in `pyproject.toml` and `src/myai_policy/__init__.py`.
3. Move the `[Unreleased]` notes in `CHANGELOG.md` into the new version section and add the release date.
4. Update `CITATION.cff` if the version or release date changed.
5. Run the full checks:

   ```bash
   python -m unittest discover -s tests -v
   PYTHONPATH=src python3 -m myai_policy validate
   ```

6. Build a clean sdist and wheel, and validate their metadata:

   ```bash
   rm -rf build dist src/*.egg-info
   python -m build
   python -m twine check dist/*
   ```

7. Inspect the archives to confirm the wheel contains `myai_policy/register.json` and `LICENSE`, and the sdist contains the tests and trust documentation.
8. Publish to PyPI with a project-scoped API token or trusted publishing:

   ```bash
   python -m twine upload dist/*
   ```

9. Verify the published version in a clean virtual environment:

   ```bash
   python -m venv /tmp/myai-policy-smoke
   /tmp/myai-policy-smoke/bin/python -m pip install myai-policy
   /tmp/myai-policy-smoke/bin/myai-policy validate
   /tmp/myai-policy-smoke/bin/myai-policy checklist --profile startup
   ```

10. Commit and push the version bump, tag the final commit `vX.Y.Z`, and publish a GitHub release with the matching CHANGELOG notes. Attach the built sdist and wheel to the release.
11. Confirm the PyPI project page, the GitHub Actions run for the tagged commit, and the package metadata links.
