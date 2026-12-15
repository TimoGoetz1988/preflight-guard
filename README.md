# preflight-guard

**Geschäftsproblem:** Webhooks und LLM-Ketten nehmen oft **unvalidierte oder manipulierte Payloads** an — das erzeugt Haftungs- und GoBD-Risiken, bevor überhaupt ein Mensch mitbekommt, was in die Buchhaltung fließt.

**Lösung:** Ein **deterministisches Sidecar** vor n8n und Runner: HMAC-Prüfung, Sanitizer, EN-16931-Hilfen (`Decimal`), klare Fehlerpfade statt „silent fail“.

## Architektur

<a id="architektur"></a>

```mermaid
flowchart LR
  WH[Webhook / API] --> HMAC[HMAC Verify]
  HMAC --> SAN[Schema + Sanitizer]
  SAN -->|OK| N8N[n8n / workflow-runner]
  SAN -->|FALSIFIED| AUDIT[Audit + Stop]
```

| Komponente | Zweck |
| --- | --- |
| FastAPI-Service | Laufzeit-Gate im Mandanten-Compose |
| Shared-Module | Gleiche Regeln wie in Malt-Boilerplates |
| Bruno-Tests | Regression vor Pilot/ERP |

## DSGVO / GoBD · Zeit & Kosten

- **DSGVO:** Keine Roh-PII in Logs; Validierung vor Weitergabe an KI-Knoten.
- **GoBD:** Nachvollziehbare Ablehnung (`FALSIFIED`) statt stillschweigender Verarbeitung falscher Belege.
- **Nutzen:** Weniger Incidents und Retests in n8n — typisch **mehrere Stunden/Woche** eingesparte Fehlanalysen im Pilot.

## Schnellstart

```bash
git clone https://github.com/TimoGoetz1988/preflight-guard.git
cd preflight-guard
./08_ops/ci/run_pytest_local.sh
```

Mit 1Password: `op run --env-file=../../08_ops/env_refs/local.oprefs -- uv run pytest`

## Qualitätssicherung

```bash
/Volumes/EXT_AGI/08_ops/ci/github_lint_and_check.sh --repo preflight-guard
```

Secrets: `op://Malt-Prod-KMU/...` — nicht als Klartext in Git.

## Lizenz

MIT — siehe [LICENSE](LICENSE).
