# Sicherheitscheck vor der Cloud

> Repo-Name auf GitHub: `preflight-guard` (technisch, Links bleiben stabil)

**Für wen:** Teams, die Automatisierung nutzen und Kundendaten schützen müssen.

**In einem Satz:** Bevor etwas nach außen oder in die Buchhaltung fließt, prüft dieses Tor die Anfrage und filtert persönliche Daten — klare Ablehnung statt stiller Fehler.

**Geschäftsproblem:** Webhooks und KI-Ketten nehmen oft ungeprüfte oder manipulierte Daten an. Das erzeugt Haftungs- und GoBD-Risiken, bevor ein Mensch merkt, was weiterverarbeitet wurde.

**Lösung:** Ein fester Prüfschritt vor n8n und Runner: Signatur-Check, Datenbereinigung, Hilfen für E-Rechnungszahlen, nachvollziehbare Fehlerpfade.

## Architektur

<a id="architektur"></a>

```mermaid
flowchart LR
  WH[Eingang / API] --> HMAC[Signatur prüfen]
  HMAC --> SAN[Schema + Datenfilter]
  SAN -->|OK| N8N[Workflow / n8n]
  SAN -->|abgelehnt| AUDIT[Protokoll + Stopp]
```

| Baustein | Zweck |
| --- | --- |
| FastAPI-Service | Prüf-Tor im Kunden-Setup |
| Shared-Module | Dieselben Regeln wie in den KMU-Paketen |
| Bruno-Tests | Automatische Regression vor dem Pilot |

## Datenschutz / GoBD · Zeit & Kosten

- **Datenschutz:** Keine rohen Personendaten in Logs; Prüfung vor Weitergabe an KI.
- **GoBD:** Ablehnung wird protokolliert (`FALSIFIED`) statt stillschweigender Verarbeitung falscher Belege.
- **Nutzen:** Weniger Fehlersuche in Workflows — typisch **mehrere Stunden/Woche** weniger Analyse im Pilot.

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
