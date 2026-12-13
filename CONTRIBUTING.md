# Entwicklung und Releases

Dieses Dokument beschreibt, wie bei Boty entwickelt, getestet und veröffentlicht wird.

## Grundidee

- Es gibt **genau einen dauerhaften Branch: `main`**. Er ist jederzeit lauffähig und entspricht dem, was auf QA läuft.
- Entwickelt wird in **kurzlebigen Branches**, die per Pull Request nach `main` gemergt und danach gelöscht werden.
- Ein **Release ist ein Git-Tag** (`v1.3.0`) auf einem Commit von `main`, kein eigener Branch.
- Es wird **nicht cherry-gepickt**. Änderungen fließen immer per Merge zurück nach `main`, dadurch können keine
  Branches mehr auseinanderlaufen.

```
feature/… ──PR──►  main  ──(jeder Merge)──►  Image :main  ──►  QA
                     │
                     └── Tag v1.3.0 ──►  Image :1.3.0 / :1.3 / :latest  ──►  Prod
```

## Entwicklung

1. Branch von `main` anlegen. Namensschema:
   - `feature/<kurzbeschreibung>` für neue Funktionen
   - `fix/<kurzbeschreibung>` für Fehlerbehebungen
   - `ci/…`, `docs/…`, `refactor/…` für alles andere
2. Lokal einrichten und prüfen (siehe unten), committen, pushen, Pull Request nach `main` öffnen.
   - Der **PR-Titel** wird zur Zeile in den Release Notes (und beim Squash-Merge zur Commit-Message), also
     verständlich formulieren.
   - **Label** setzen, damit der PR in den Release Notes richtig einsortiert wird: `new feature` bzw. `enhancement`,
     `bug`, `maintenance`, `documentation`. Dependabot setzt `dependencies` selbst.
3. Die CI prüft den PR: Ruff, Tests, Docker-Build und SonarCloud. Erst wenn alles grün ist, wird gemergt.
4. **Merge-Methode:**
   - Standard: **Squash and merge**. Ein Feature wird ein Commit auf `main`, die Historie bleibt übersichtlich.
   - **Merge commit**, wenn die einzelnen Commits erhalten bleiben müssen, z. B. wenn ein reiner Formatierungs-Commit
     in `.git-blame-ignore-revs` steht.
5. Branch nach dem Merge löschen.

Features, die noch nicht fertig sind, bleiben in ihrem Branch, bis sie fertig sind. Was auf `main` landet, muss
releasefähig sein. Ist ein Feature zu groß für einen PR, wird es in kleinere, jeweils lauffähige Schritte aufgeteilt.

### Lokale Einrichtung

Benötigt Python ≥ 3.14 und [uv](https://docs.astral.sh/uv/).

```bash
uv sync                      # .venv mit den Versionen aus uv.lock, inkl. pytest und Ruff
uv run pytest                # Tests
uv run ruff check .          # Lint
uv run ruff format .         # Formatierung
```

**Abhängigkeiten:** Direkte Abhängigkeiten stehen in `pyproject.toml`, alle Pakete mit Version und Hash in `uv.lock`.
Nach einer Änderung an `pyproject.toml` `uv lock` ausführen; ein einzelnes Paket aktualisiert
`uv lock --upgrade-package <name>`. Beide Dateien werden zusammen committet. Dependabot öffnet dafür wöchentlich PRs.

## QA

Jeder Merge nach `main` baut ein Image und lädt es nach GHCR hoch:

- `ghcr.io/dnns01/boty:main` (immer der neueste Stand)
- `ghcr.io/dnns01/boty:<commit-sha>` (fester Stand, z. B. zum Zurückrollen)

Der QA-Bot läuft mit `:main` und holt neue Images automatisch (`podman auto-update`).

## Releases

1. Prüfen, dass der gewünschte Stand von `main` auf QA läuft und funktioniert.
2. Auf genau diesem Commit ein Release anlegen, am einfachsten über **GitHub → Releases → Draft a new release**
   mit neuem Tag `vX.Y.Z` und „Generate release notes“.
3. Die CI baut für den Tag die Images `:X.Y.Z`, `:X.Y` und `:latest`. Vorabversionen wie `v1.4.0-rc1` bekommen
   kein `:latest` und landen deshalb nicht auf Prod.
4. Prod wird auf die neue Version umgestellt (siehe „Prod“).

### Was ist in einem Release?

- **Vor dem Release** (was läuft auf QA, aber noch nicht auf Prod):
  `https://github.com/dnns01/boty/compare/<letzter-tag>...main` zeigt alle Commits und den
  kompletten Diff seit dem letzten Release; lokal `git log --oneline <letzter-tag>..main`.
- **Beim Release:** „Generate release notes“ listet alle PRs seit dem vorherigen Release, gruppiert nach Labels
  (Konfiguration in `.github/release.yml`), mit Link auf den vollständigen Vergleich. Die Notes können vor dem
  Veröffentlichen noch bearbeitet werden.
- **Danach:** Die Release-Seite bleibt dauerhaft unter *Releases* sichtbar. Ein PR zeigt auf seiner Seite, mit
  welchem Release er veröffentlicht wurde; für einen einzelnen Commit hilft `git tag --contains <commit>`.

### Versionsnummern

`MAJOR.MINOR.PATCH`:

- **PATCH** (`1.3.0` → `1.3.1`): nur Fehlerbehebungen
- **MINOR** (`1.3.1` → `1.4.0`): neue Funktionen, abwärtskompatibel
- **MAJOR** (`1.4.0` → `2.0.0`): Änderungen, die Eingriffe erfordern, z. B. am Datenbankschema oder an der
  Konfiguration

### Hotfix

Der Normalfall: Fix per PR nach `main`, danach sofort ein Patch-Release taggen.

Nur wenn `main` schon Änderungen enthält, die noch nicht auf Prod sollen:

1. Branch vom letzten Release-Tag anlegen: `git switch -c hotfix/v1.3.1 v1.3.0`
2. Fix committen, PR öffnen (Ziel: `main`), CI abwarten.
3. Auf dem Fix-Commit im Hotfix-Branch den Tag `v1.3.1` setzen und pushen → Image `:1.3.1`.
4. Den Hotfix-Branch **per Merge** nach `main` bringen (den PR aus Schritt 2 mit „Create a merge commit“
   mergen), **nicht cherry-picken**. So steckt der Fix danach auch in `main`, und es entsteht keine zweite,
   abweichende Kopie.

## Prod

Prod läuft mit einem Release-Image aus GHCR, nie mit `:main`.

- Der Prod-Bot verwendet `:latest`, das immer auf das neueste Release zeigt, und holt neue Releases automatisch
  (`podman auto-update`). Damit ist **das Anlegen eines Releases zugleich die Freigabe für Prod**.
- **Vor einem Release mit Schemaänderung** die Datenbank sichern (`data/`), da es keine automatischen Migrationen
  gibt.
- **Zurückrollen:** Prod vorübergehend auf die vorherige Version festlegen (`:1.3.0` statt `:latest`), Fehler
  beheben, neues Patch-Release taggen, wieder auf `:latest` umstellen.

## Umstellung vom bisherigen Ablauf

- [ ] Default-Branch auf GitHub von `develop` in `main` umbenennen (Settings → General → Default branch).
- [ ] QA-Bot (`boty-qa`) mit Podman/Quadlet und `:main` betreiben, self-hosted Runner entfernen.
- [ ] Erstes Release `v1.2.x` taggen, Prod-Bot (`boty`) von systemd auf Podman/Quadlet mit `:latest` umstellen.
- [ ] Bot-User aus der Gruppe `docker` nehmen.
- [ ] Alte Release-Branches aufräumen:
  - `release` und `release-v1.1.5` löschen. Beide enden bei `v1.1.4`, das als Tag erhalten bleibt.
  - `release-v1.2.0` ist nicht getaggt (enthält u. a. „Migration zu Discord.py v2 (#197)“). Vor dem Löschen einen
    Archiv-Tag setzen: `git tag archive/release-v1.2.0 origin/release-v1.2.0 && git push origin archive/release-v1.2.0`
- [ ] Offene Feature-Branches einzeln prüfen, bevor sie gelöscht werden: `timer-improvement` (32 Commits, die nicht
      in `main` sind) und `learninggroups` („Add variable welcome messages“).
- [ ] Ruleset für `main`: Pull Requests und grüne Checks (Ruff, Tests, Docker-Image, SonarCloud) verpflichtend.
