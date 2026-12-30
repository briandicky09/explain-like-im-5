# Releasing

This repository uses a manual release checklist for packaging and publishing `.skill` files.

## Checklist

1. **Check the working tree.** Make sure `main` is up to date and clean before tagging.
2. **Update `CHANGELOG.md` (if present).** Record notable changes, the version number, and the release date.
3. **Run local checks.**
   ```bash
   python scripts/validate_skill.py .
   python -m unittest discover -s tests -v
   python scripts/package_skill.py . dist
   ```
   Confirm the validator reports no errors, all unit tests pass, and `dist/explain-like-im-5.skill` is created.
4. **Create and push a version tag.**
   ```bash
   git tag -a v0.1.0 -m "v0.1.0"
   git push origin v0.1.0
   ```
   Replace `v0.1.0` with the target semantic version.
5. **Create the GitHub release.** Open the repository's Releases page on GitHub, draft a new release for the pushed tag, summarize the changes, and attach `dist/explain-like-im-5.skill`.
6. **Verify the published package.** Download `explain-like-im-5.skill` from the release and confirm it installs or uploads cleanly as a skill package.
