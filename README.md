# preflight-guard

Deterministisches Tor vor n8n/LLM: HMAC, Sanitizer, EN-16931-Hilfen (`Decimal`).

**Platte:** `/Volumes/EXT_AGI/06_automation/preflight-guard`

## Bezug EXT_AGI

| Nachbar | Zweck |
|---------|--------|
| [`../malt-workflows-boilerplate/shared/`](../malt-workflows-boilerplate/shared/) | Herkunft der Sicherheitslogik |
| [`../../01_core/stacks/malt-chassis/`](../../01_core/stacks/malt-chassis/) | Lokaler Docker-Lab-Stack |
| [`../../01_core/stacks/malt-finance/`](../../01_core/stacks/malt-finance/) | Workflow-Runner (nach Guard) |
| [`../../ext-agi-library/tools/bruno/`](../../ext-agi-library/tools/bruno/) | API-Tests |

## Lokal

```bash
cd /Volumes/EXT_AGI/06_automation/preflight-guard
uv sync --extra dev
op run --env-file=../../08_ops/env_refs/local.oprefs -- uv run pytest
```

Secrets nur via `op://Malt-Prod-KMU/...` in Compose/Template — nicht in diesem Repo als Klartext.