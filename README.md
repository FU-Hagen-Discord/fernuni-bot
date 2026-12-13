# Boty McBotface

[![Quality gate status](https://sonarcloud.io/api/project_badges/measure?project=dnns01_boty&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=dnns01_boty)
[![Reliability Rating](https://sonarcloud.io/api/project_badges/measure?project=dnns01_boty&metric=reliability_rating)](https://sonarcloud.io/summary/new_code?id=dnns01_boty)
[![Security Rating](https://sonarcloud.io/api/project_badges/measure?project=dnns01_boty&metric=security_rating)](https://sonarcloud.io/summary/new_code?id=dnns01_boty)

*Discord-Bot für den Server „Mathematik & Informatik FUH“*

Boty hilft seit 2020 bei der Organisation des Studiums (und der gelegentlichen Prokrastination 🤖): Lerngruppen,
Termine, Links und Modulinformationen direkt in den Kanälen, dazu News aus der Fakultät und ein Draht zur
Moderation. Alle Funktionen sind Slash-Commands.

## Funktionen

| Bereich | Commands | Beschreibung |
|---|---|---|
| **Lerngruppen** | `/lg …` | Lerngruppenkanäle erstellen, Status festlegen (🌲 offen, 🛑 geschlossen, 🚪 privat), Mitglieder verwalten, beitreten (Anfrage an die Organisatorin) und verlassen |
| | `/lg-admin …` | Für die Moderation: Lerngruppenliste und Berechtigungen aktualisieren, Überschriften in der Liste pflegen, Kanäle umbenennen und archivieren |
| **Termine** | `/appointments add`, `/appointments list` | Termine in einem Kanal, Anmeldung per Button, Benachrichtigung zum Start, optional Erinnerung vorher und Wiederholung |
| **Links** | `/links …` | Linksammlungen pro Kanal, nach Kategorien sortiert; Bearbeiten über Formulare |
| **Text-Commands** | `/commands …` | Eigene Slash-Commands mit hinterlegten Texten (z. B. Motivationssprüche); ohne Auswahl kommt ein zufälliger Text |
| **Modulinformationen** | `/module info`, `/module update` | Informationen zu einem Modul von der Fakultätswebseite; täglich automatisch aktualisiert |
| **News** | – | Neue Meldungen der Fakultät (RSS) werden in den News-Kanal gepostet, mit Ping der News-Rolle |
| **Mod-Mail** | – | Direktnachrichten an Boty werden samt Anhängen an die Moderation weitergeleitet |
| **Begrüßung** | – | Wechselnde Willkommensnachrichten für neue Mitglieder |
| **Threads** | – | Neue Threads und Forenposts pingen eine Benachrichtigungsrolle |
| **Anheften** | – | Nachrichten mit der 📌-Reaktion werden angeheftet und wieder gelöst, wenn die Reaktion entfernt wird |
| **xkcd** | `/xkcd` | Ein xkcd-Comic, zufällig oder nach Nummer |

## Betrieb

Boty wird als Docker-Image ausgeliefert: `ghcr.io/dnns01/boty`

- `:latest` bzw. `:X.Y.Z` – veröffentlichte Releases (Prod)
- `:main` – aktueller Entwicklungsstand (QA)

Benötigt werden eine `.env` mit den Einstellungen und ein Verzeichnis `data/` für die Datenbank (`db.sqlite3`) und
die Lerngruppendaten. Die `docker-compose.yaml` im Repository zeigt den Aufbau:

```bash
docker compose pull     # Image holen
docker compose up -d    # starten
docker compose logs -f  # Log ansehen
```

Mit Podman funktioniert das genauso; wird `data/` vom Host eingebunden, muss der Container-User (UID 1000) dort
schreiben dürfen, z. B. mit `--userns=keep-id:uid=1000,gid=1000`.

### Konfiguration

**Umgebungsvariablen** (`.env`):

| Variable | Bedeutung |
|---|---|
| `DISCORD_TOKEN` | Token des Bots (Discord Developer Portal) |
| `DISCORD_GUILD` | ID des Servers, für den die Slash-Commands registriert werden |
| `DISCORD_OWNER` | Discord-ID der Person, die den Bot betreibt |
| `DISCORD_ACTIVITY` | Statustext des Bots |
| `DISCORD_MOD_ROLE` | ID der Moderationsrolle |
| `DISCORD_BOT_ROLE` | ID der Bot-Rolle (darf private Lerngruppen sehen) |
| `DISCORD_DATE_TIME_FORMAT` | Datumsformat für Ausgaben, z. B. `%d.%m.%Y %H:%M` |
| `DISCORD_SUPPORT_CHANNEL` | Kanal für Meldungen der Lerngruppenverwaltung |
| `DISCORD_LEARNINGGROUPS_OPEN`, `…_CLOSE`, `…_PRIVATE`, `…_ARCHIVE` | Kategorien für offene, geschlossene, private und archivierte Lerngruppen |
| `DISCORD_LEARNINGGROUPS_INFO` | Kanal mit der Lerngruppenliste |
| `DISCORD_LEARNINGGROUPS_FILE`, `DISCORD_LEARNINGGROUPS_COURSE_FILE` | Dateien in `data/` für die Lerngruppendaten |

**Servereinstellungen** (Kanäle und Rollen für Begrüßung, Mod-Mail, News, Thread-Benachrichtigungen usw.) stehen
pro Server in der Tabelle `settings` der Datenbank.

## Entwicklung

Benötigt Python ≥ 3.14 und [uv](https://docs.astral.sh/uv/).

```bash
uv sync             # .venv mit den Versionen aus uv.lock, inkl. pytest und Ruff
uv run pytest       # Tests
uv run ruff check . # Lint
uv run python boty.py
```

Wie Branches, Pull Requests und Releases ablaufen, steht in [CONTRIBUTING.md](CONTRIBUTING.md).

## Mitwirkung

Dir fehlt eine Funktion oder du hast einen Fehler gefunden? Dann eröffne ein
[Issue](https://github.com/dnns01/boty/issues) oder melde dich auf dem Server. Pull Requests sind willkommen 💪

Bitte beachte den [Verhaltenskodex](code_of_conduct.md).

## Lizenz

MIT, siehe [LICENSE](LICENSE).
