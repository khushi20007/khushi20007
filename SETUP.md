# Install the neon profile

1. Extract the ZIP.
2. In your `khushi20007/khushi20007` repository, replace `README.md` and copy the files inside `assets/` into the existing assets folder. Keep any unrelated files.
3. Copy `scripts/generate_github_stats.py` and `.github/workflows/update-profile-stats.yml` into the same paths in the repository. Your file manager may hide the .github folder.
4. Commit the files. In GitHub, open Actions → Update neon profile stats → Run workflow to test the refresh.
5. The workflow runs daily. It needs GitHub Actions enabled and permission to write repository contents. If a repository or organization policy blocks writes, the workflow cannot commit updated cards.

The cards are included and show a snapshot until the workflow runs. Public original repositories exclude forks. Language bars count repositories by their primary language, and the contribution total comes from a public 12-month service. The existing contribution snake requires its own working workflow and branch.
