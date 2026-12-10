# preflight-guard

**Geschäftsproblem:** Webhooks und LLM-Ketten nehmen oft **unvalidierte oder manipulierte Payloads** an — das erzeugt Haftungs- und GoBD-Risiken, bevor überhaupt ein Mensch mitbekommt, was in die Buchhaltung fließt.

**Lösung:** Ein **deterministisches Sidecar** vor n8n und Runner: HMAC-Prüfung, Sanitizer, EN-16931-Hilfen (`Decimal`), klare Fehlerpfade statt „silent fail“.

## Architektur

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

## Lokal

```bash
cd /Volumes/EXT_AGI/06_automation/preflight-guard
uv sync --extra dev
op run --env-file=../../08_ops/env_refs/local.oprefs -- uv run pytest
```

Secrets: `op://Malt-Prod-KMU/...` — nicht als Klartext in Git.