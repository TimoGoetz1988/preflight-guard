# CI ohne GitHub Actions

**Lokaler Proof:**

```bash
cd /Volumes/EXT_AGI/06_automation/preflight-guard
./08_ops/ci/run_pytest_local.sh
```

```bash
/Volumes/EXT_AGI/08_ops/ci/github_lint_and_check.sh --repo preflight-guard
/Volumes/EXT_AGI/08_ops/ci/run_malt_showcase_local.sh
```