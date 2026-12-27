# Installation: SD-Karte von Grund auf neu aufsetzen

Ziel: Das System ist jederzeit aus diesem Repository reproduzierbar. Wer eine
leere SD-Karte, den Koffer und dieses Dokument hat, kann die Zeitnehmung neu
aufbauen.

Schnellere Alternative: fertiges Image vom Backup aufspielen, siehe
[Wartung](wartung.md#sd-karte-sichern-und-wiederherstellen).

## 1. Betriebssystem

1. **Raspberry Pi Imager** (Mac/Windows) starten.
2. Gerät: Raspberry Pi 2. Betriebssystem: **Raspberry Pi OS Lite (32-bit)**,
   aktuelle Version. Prüfen, dass Pi 2B als unterstützt gelistet ist.
3. Einstellungen bearbeiten:
   - Hostname: `zeitnehmung`
   - Benutzer und Passwort festlegen (separat dokumentieren, **nicht** im
     Repository)
   - WLAN nur, falls für Wartung gewünscht
   - Dienste: **SSH aktivieren**
   - Zeitzone `Europe/Vienna`, Tastatur `de`
4. Auf die neue SD-Karte schreiben. Die alte Karte nicht verwenden.

## 2. Erster Start und Grundpakete

Pi im Koffer starten, per SSH verbinden (`ssh <benutzer>@zeitnehmung.local`)
oder Tastatur/Bildschirm nutzen.

```sh
sudo apt update
sudo apt full-upgrade
sudo apt install git python3-gpiozero python3-lgpio alsa-utils libinput-tools edid-decode usbutils
```

## 3. Hardwaretest (Phase 1)

Vollständiger Ablauf in [phase1/README.md](../phase1/README.md). Kurz:

```sh
git clone <repo-url> zeitnehmung
cd zeitnehmung
./phase1/display_check.sh
./phase1/audio_test.py --device plughw:CARD=Headphones assets/audio
./phase1/buzzer_test.py
./phase1/touch_check.sh
```

Ergebnisse in [hardware.md](hardware.md) eintragen.

## 4. Display, Ton, Touch einrichten

### Display
**Pflicht** für diesen Bildschirm (meldet sich nicht selbst am HDMI an, sonst
bleibt er schwarz). An die einzige Zeile in `/boot/firmware/cmdline.txt`
anhängen:

```sh
sudo cp /boot/firmware/cmdline.txt /boot/firmware/cmdline.txt.bak
sudo sed -i '1 s/$/ video=HDMI-A-1:1024x600M@60D/' /boot/firmware/cmdline.txt
cat /boot/firmware/cmdline.txt     # must be a single line
sudo reboot
```

Prüfen mit `./phase1/display_check.sh`: `HDMI-A-1: connected`, `1024x600`.
Bis dahin ist der Pi nur per SSH (WLAN/Ethernet) oder seriell erreichbar.

### Ton
```sh
amixer -c Headphones sset PCM 90%
sudo alsactl store
```

### Touch deaktivieren
Touch-Controller des Koffer-Bildschirms: USB `0eef:0005` („By ZH851“).

```sh
./phase1/touch_check.sh                                # verify the touch controller
./phase1/touch_disable.sh id 0eef 0005 --install
./phase1/touch_check.sh                                # touch node: LIBINPUT_IGNORE_DEVICE=1
sudo libinput list-devices                             # touch must not be listed
```

Erzeugt `/etc/udev/rules.d/99-ignore-touchscreen.rules` mit
`ENV{LIBINPUT_IGNORE_DEVICE}="1"`. Die Maus funktioniert weiter. **Nicht**
`usbhid` sperren, die Maus braucht es.

## 5. Timer-App installieren

Repository auf den Pi bringen (`git clone` oder vom Mac mit `rsync`, siehe
[Entwicklung](entwicklung.md)), dann:

```sh
sudo apt install python3-pyqt5 cage
cd ~/zeitnehmung
sudo ./deploy/install.sh
sudo systemctl start zeitnehmung      # or reboot
```

`deploy/install.sh` kann beliebig oft laufen (auch für Updates) und:

1. prüft die Pakete (`python3-pyqt5`, `cage`, `python3-gpiozero`,
   `python3-lgpio`, `alsa-utils`); fehlt eines, bricht es mit dem passenden
   `apt install`-Befehl ab. Es lädt selbst nichts aus dem Netz.
2. legt den Benutzer `timer` an (ohne Login-Shell und Passwort), Gruppen
   `gpio`, `audio`, `video`, `input`, `render`.
3. kopiert `app/` und `assets/` nach `/opt/zeitnehmung` (ohne
   `assets/audio/original`). Die vorige Version bleibt als
   `/opt/zeitnehmung.old` liegen. Version und Git-Stand stehen in
   `/opt/zeitnehmung/VERSION`.
4. installiert `deploy/config.toml` als `/etc/zeitnehmung/config.toml`,
   **nur wenn noch keine da ist**. Weicht die vorhandene von der Vorlage ab,
   bleibt sie erhalten und die Vorlage landet daneben als `config.toml.new`.
   Mit `--replace-config` wird die Vorlage übernommen (alte Datei →
   `config.toml.bak`).
5. legt `/data/zeitnehmung` an (gehört `timer`). Ab Phase 4 ist `/data` eine
   eigene Partition.
6. installiert den USB-Helfer `/usr/local/sbin/zeitnehmung-usb` und die
   sudo-Regel `/etc/sudoers.d/zeitnehmung` (E23).
7. legt die Touch-Regel an, falls sie fehlt (wie Abschnitt 4).
8. installiert `zeitnehmung.service`, schaltet die Textkonsole auf tty1 ab
   (`getty@tty1`) und aktiviert den Dienst beim Booten. Lief der Dienst schon,
   wird er mit der neuen Version neu gestartet.

Wartungskonsole bei laufender App: USB-Tastatur, **Strg+Alt+F2** (zurück mit
Strg+Alt+F1), oder SSH.

Die Test-Unit aus Phase 2 (`zeitnehmung-dev@.service`) bleibt installiert.
Sie startet die App aus `~/zeitnehmung` und beendet dabei den Kiosk-Dienst
(beide nutzen tty1). Nach dem Test: `sudo systemctl start zeitnehmung`.

Fallback, falls cage auf dem Pi 2B zu langsam ist: Qt direkt mit
`QT_QPA_PLATFORM=eglfs` ohne cage starten (Touch-Regel greift dann nur mit
Qt-libinput-Plugin, prüfen). Bisher nicht nötig (Test Phase 2: 40 % eines
Kerns).

## 6. Härtung **[geplant, Phase 4]**

Ziel: Netzstecker ziehen ist jederzeit sicher.

1. **Datenpartition**: Rootfs verkleinern, dritte Partition (ext4, ~256 MB)
   anlegen, nach `/data` mounten (`/etc/fstab`, Option `noatime`). Dort liegen
   nur die Zeiten.
2. **Read-only-Root**: `sudo raspi-config` → Performance Options → Overlay File
   System → aktivieren (Boot-Partition ebenfalls schreibgeschützt).
3. Tests:
   - App per `sudo pkill -f '^/usr/bin/python3 /opt/zeitnehmung/app/main.py'` beenden → startet innerhalb weniger
     Sekunden neu.
   - Während eines Laufs Netzstecker ziehen → nach Neustart sind alle vorher
     gestoppten Zeiten da, System startet normal.

Änderungen am System (Updates, Konfiguration) danach nur mit deaktiviertem
Overlay, siehe [Wartung](wartung.md#updates).

## 7. Abschluss

- Image der fertigen Karte erstellen (siehe [Wartung](wartung.md)) und als
  Ersatzkarte in den Koffer legen.
- Version und Datum in [CHANGELOG.md](../CHANGELOG.md) eintragen.
