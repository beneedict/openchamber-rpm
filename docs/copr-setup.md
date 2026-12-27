# COPR-Einrichtung

Stand: **2026-12-25 eingerichtet.** GitHub-Repo und COPR-Projekt sind öffentlich:

- https://github.com/beneedict/openchamber-rpm
- https://copr.fedorainfracloud.org/coprs/beneedict/openchamber/

Voraussetzungen:

- COPR-Token in `~/.config/copr`
- GitHub-Repo `beneedict/openchamber-rpm` (öffentlich)

## 1. Projekt anlegen

```bash
copr-cli create openchamber \
    --chroot fedora-44-x86_64 \
    --chroot fedora-45-x86_64 \
    --chroot fedora-rawhide-x86_64 \
    --description "OpenChamber desktop app (https://openchamber.dev) – repack of the official x86_64 RPM from GitHub releases, with package-managed updates via dnf. OpenChamber is MIT-licensed." \
    --instructions "sudo dnf copr enable beneedict/openchamber
sudo dnf install openchamber"
```

## 2. SCM-Paket mit `make srpm`

```bash
copr-cli add-package-scm openchamber \
    --name openchamber \
    --clone-url https://github.com/beneedict/openchamber-rpm.git \
    --commit main \
    --spec openchamber.spec \
    --method make_srpm \
    --webhook-rebuild on
```

`--method make_srpm` nutzt `.copr/Makefile` aus dem Repo; dort wird das offizielle
Release-RPM per `spectool` geladen und das SRPM erzeugt.

## 3. Webhook (Rebuild nach Push)

```bash
# erzeugt ein neues Token und gibt es aus (fragt interaktiv nach)
copr-cli new-webhook-secret openchamber
```

Die Webhook-URL hat die Form

```
https://copr.fedorainfracloud.org/webhooks/github/<copr-id>/<uuid>/
```

Eingetragen als GitHub-Webhook (`push`, Content-Type `application/json`), Hook-ID
`729855355`. COPR erwartet die Projekt-ID (`281411`) und die UUID aus dem Secret
im Pfad; das alte Format `/webhooks/github/<token>/beneedict/openchamber/` und auch
die Paket-ID statt der Projekt-ID liefern 404. Dieselbe URL liegt als Repo-Secret
`COPR_WEBHOOK_URL` vor, damit der Update-Workflow den Bau nach einem Push mit dem
Actions-Token auslösen kann (Pushes mit `GITHUB_TOKEN` lösen keine GitHub-Webhooks
aus).

```bash
gh api repos/beneedict/openchamber-rpm/hooks -X POST \
  -f name=web -F active=true -f "events[]=push" \
  -f "config[url]=<webhook-url>" \
  -f "config[content_type]=json" -f "config[insecure_ssl]=0"

printf '%s\n' '<webhook-url>' \
  | gh secret set COPR_WEBHOOK_URL --repo beneedict/openchamber-rpm
```

Das Token steht nicht im Repo; es ist nur über `new-webhook-secret` (neu erzeugen)
oder die COPR-Weboberfläche sichtbar. Der GitHub-Endpunkt braucht GitHub-Header
(`X-GitHub-Event: push`) und eine Push-Payload mit geänderter `openchamber.spec`;
ein leerer POST liefert HTTP 500. Der Update-Workflow baut diese Payload daher
selbst und stößt damit den Rebuild an.

## 4. Erster Build

```bash
copr-cli build-package openchamber --name openchamber
```

Build [11595116](https://copr.fedorainfracloud.org/coprs/build/11595116) war am
2026-12-25 für Fedora 44, 45 und Rawhide (x86_64) erfolgreich. Der GitHub-Hook
(Hook-ID `729855355`, Content-Type `application/json`) liefert `200 OK`; ein Push
auf `main` startet den COPR-Bau automatisch.

## 5. Automatische Updates

`.github/workflows/update.yml` prüft stündlich das neueste GitHub-Release von
`openchamber/openchamber`, hebt `Version` in `openchamber.spec` an, baut den Repack
testweise in Fedora 45 und startet danach den COPR-Webhook. Schlägt der Test fehl,
wird kein Commit gemacht und ein Issue eröffnet.

## 6. Paketinhalt

`openchamber.spec` ist ein Binary-Repack (`Source0` = offizielles Release-RPM
`OpenChamber-<version>-linux-x86_64.rpm`):

- Paketname `openchamber`, `Provides/Obsoletes: OpenChamber`, damit dnf das
  offizielle Paket sauber ersetzt
- `%install` entpackt das offizielle RPM per `rpm2cpio | cpio` nach `%{buildroot}`
- Build-ID-Symlinks des Upstream-Payloads werden entfernt
- `chrome-sandbox` startet mit `0755`; `%post` setzt wie upstream `4755`, falls
  unprivilegierte User-Namespaces nicht verfügbar sind
- `%post`/`%postun` beenden wie upstream laufende `OpenChamber Server`-Prozesse
- Lizenz `MIT AND BSD-3-Clause AND LGPL-2.1-or-later`, MIT-Lizenztext unter
  `/usr/share/licenses/openchamber/LICENSE`
