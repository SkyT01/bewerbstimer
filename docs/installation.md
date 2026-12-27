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

## 5. Timer-App installieren **[geplant, Phase 3]**

Wird mit der App als `deploy/install.sh` geliefert. Vorgesehener Ablauf:

```sh
sudo apt install python3-pyqt5 cage
sudo ./deploy/install.sh
```

Das Skript soll:

1. App nach `/opt/zeitnehmung` kopieren, Assets nach `/opt/zeitnehmung/assets`.
2. Konfiguration nach `/etc/zeitnehmung/config.toml` (nur falls nicht
   vorhanden, damit Anpassungen erhalten bleiben).
3. Systembenutzer `timer` anlegen, Mitglied der Gruppen `gpio`, `audio`,
   `video`, `input`, `render`.
4. Datenverzeichnis `/data/zeitnehmung` anlegen (gehört `timer`).
5. systemd-Unit `zeitnehmung.service` installieren und aktivieren.
6. udev-Regel für den Touch-Controller installieren (aus Phase 1).

Entwurf der systemd-Unit (`deploy/zeitnehmung.service`):

```ini
[Unit]
Description=Zeitnehmung Bewerbsgruppe Rainbach (kiosk)
After=systemd-user-sessions.service sound.target
Conflicts=getty@tty1.service

[Service]
User=timer
PAMName=login
TTYPath=/dev/tty1
StandardInput=tty
Environment=ZEITNEHMUNG_CONFIG=/etc/zeitnehmung/config.toml
ExecStart=/usr/bin/cage -s -- /usr/bin/python3 /opt/zeitnehmung/app/main.py
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
```

Fallback, falls cage auf dem Pi 2B zu langsam ist: Qt direkt mit
`QT_QPA_PLATFORM=eglfs` ohne cage starten (Touch-Regel greift dann nur mit
Qt-libinput-Plugin, prüfen).

## 6. Härtung **[geplant, Phase 4]**

Ziel: Netzstecker ziehen ist jederzeit sicher.

1. **Datenpartition**: Rootfs verkleinern, dritte Partition (ext4, ~256 MB)
   anlegen, nach `/data` mounten (`/etc/fstab`, Option `noatime`). Dort liegen
   nur die Zeiten.
2. **Read-only-Root**: `sudo raspi-config` → Performance Options → Overlay File
   System → aktivieren (Boot-Partition ebenfalls schreibgeschützt).
3. Tests:
   - App per `sudo pkill -f main.py` beenden → startet innerhalb weniger
     Sekunden neu.
   - Während eines Laufs Netzstecker ziehen → nach Neustart sind alle vorher
     gestoppten Zeiten da, System startet normal.

Änderungen am System (Updates, Konfiguration) danach nur mit deaktiviertem
Overlay, siehe [Wartung](wartung.md#updates).

## 7. Abschluss

- Image der fertigen Karte erstellen (siehe [Wartung](wartung.md)) und als
  Ersatzkarte in den Koffer legen.
- Version und Datum in [CHANGELOG.md](../CHANGELOG.md) eintragen.
