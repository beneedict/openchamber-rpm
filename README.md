# openchamber – Fedora-Paket für OpenChamber (COPR)

COPR-Paket von [OpenChamber](https://openchamber.dev), einem Open-Source-Arbeitsbereich
für AI-Coding-Agenten. Das Paket ist ein **Binary-Repack** des offiziellen Linux-x86_64-RPMs
aus den [GitHub-Releases](https://github.com/openchamber/openchamber/releases) und wird für
Fedora über COPR gebaut.

## Installation

```bash
sudo dnf copr enable beneedict/openchamber
sudo dnf install openchamber
```

Ist das offizielle Paket `OpenChamber` (großgeschrieben) installiert, ersetzt `openchamber`
es beim Installieren bzw. Upgrade sauber (`Provides`/`Obsoletes`).

## Was anders ist als beim offiziellen RPM

| Änderung | Grund |
|---|---|
| Paketname `openchamber` (Fedora-Konvention, kleingeschrieben) | ersetzt das offizielle `OpenChamber` per `Provides`/`Obsoletes` |
| Bau über COPR für Fedora 44, 45 und Rawhide | Updates kommen per `dnf upgrade` aus einem Repo |
| Lizenz und Beschreibung ergänzt | das offizielle RPM nennt `License: unknown` |
| Abhängigkeiten auf Fedora-Namen gesetzt (`libXtst`, `libuuid`, …) | die offiziellen Einträge `(libXtst or libXtst6)` usw. sind plattformübergreifend |
| Build-ID-Symlinks aus dem Upstream-Payload entfernt | keine Kollision mit Fedoras Build-ID-Links |
| `%post` richtet `chrome-sandbox` ein, beendet laufende Server wie upstream | Sandbox-Rechte bzw. sauberer Neustart nach Update |
| Keine AppArmor-Installation | Fedora nutzt SELinux, kein AppArmor |

Der Inhalt unter `/opt/OpenChamber` bleibt unverändert. Das RPM bringt bereits
`resources/package-type` mit `rpm` mit; dadurch ist der eingebaute Auto-Updater
deaktiviert und Updates laufen über dnf. Die Desktop-Datei und das Icon entsprechen dem
offiziellen RPM.

## Quellen und Lizenzen

- OpenChamber: MIT (`LICENSE`), Quellen unter https://github.com/openchamber/openchamber
- Im Bundle enthalten: Electron (MIT), Chromium (BSD-3-Clause u. a.), FFmpeg
  (LGPL-2.1-or-later); die vollständigen Texte liegen unter
  `/opt/OpenChamber/LICENSE.electron.txt` und `/opt/OpenChamber/LICENSES.chromium.html`
- Das Paket installiert die MIT-Lizenz unter `/usr/share/licenses/openchamber/LICENSE`

## Selbst bauen

```bash
dnf install rpmdevtools
./make-srpm.sh
rpmbuild --rebuild --define "_rpmdir $PWD/out/rpms" out/openchamber-*.src.rpm
```

`make-srpm.sh` holt das offizielle Release-RPM per `spectool` nach `out/` und erzeugt
daraus das SRPM. COPR nutzt `.copr/Makefile` mit derselben Methode.
