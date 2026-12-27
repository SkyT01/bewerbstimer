# Installation: SD-Karte von Grund auf neu aufsetzen

Ziel: Das System ist jederzeit aus diesem Repository reproduzierbar. Wer eine
leere SD-Karte, den Koffer, Zugang zum Repository und dieses Dokument hat,
kann die Zeitnehmung neu aufbauen.

Schnellere Alternative: fertiges Image vom Backup aufspielen, siehe
[Wartung](wartung.md#sd-karte-sichern-und-wiederherstellen).

| Was | Wert |
|---|---|
| Hostname | `bwgtime` (erreichbar als `bwgtime.local`) |
| Admin-Benutzer | `bwg` (SSH, Wartung; Passwort separat verwahren, **nicht** im Repository) |
| Kiosk-Benutzer | `timer` (legt `install.sh` an, kein Login) |
| Repository | `github.com/SkyT01/bewerbstimer` (privat, Zugang per Deploy-Key) |
| App-Ordner am Pi | `~/zeitnehmung` (Klon), installiert nach `/opt/zeitnehmung` |

Befehle mit „Mac“ laufen am Mac, alle anderen am Pi (per SSH als `bwg`).

## 0. Alte Karte sichern (Mac)

Nur wenn die Karte schon ein funktionierendes System trägt und es keine
zweite Karte gibt. Das Image ist der Rückweg, falls die Neuinstallation
scheitert.

```sh
diskutil list                                   # find the SD card, e.g. /dev/disk4
diskutil unmountDisk /dev/disk4
sudo dd if=/dev/rdisk4 of=bwgtime_JJJJ-MM-TT.img bs=4m status=progress
shasum -a 256 bwgtime_JJJJ-MM-TT.img > bwgtime_JJJJ-MM-TT.img.sha256
```

**Achtung:** Disk-Nummer genau prüfen (Größe ca. 32 GB). Ein falsches `if=`
oder `of=` überschreibt die Mac-Festplatte. Image nicht ins Repository,
sondern auf das OneDrive der Feuerwehr Rainbach (O11).

## 1. Betriebssystem schreiben (Mac)

1. **Raspberry Pi Imager** starten.
2. Gerät: Raspberry Pi 2. Betriebssystem: **Raspberry Pi OS Lite (32-bit)**,
   aktuelle Version (getestet: Raspbian 13 trixie).
3. Einstellungen bearbeiten:
   - Hostname: `bwgtime`
   - Benutzer `bwg`, Passwort festlegen
   - WLAN 1: Name und Passwort, Land `AT`
   - Dienste: **SSH aktivieren**. Empfohlen: „nur Public Key“ mit dem
     Schlüssel des Mac (`~/.ssh/id_ed25519.pub`), sonst Passwort.
   - Zeitzone `Europe/Vienna`, Tastatur `de`
4. Auf die SD-Karte schreiben. Der Imager wirft die Karte danach aus.

### `cmdline.txt` anpassen, **vor dem ersten Start** (Mac)

Karte erneut einstecken; sie erscheint als Laufwerk `bootfs`. Zwei
Änderungen an der einzigen Zeile von `cmdline.txt`:

- das Wort `resize` **entfernen**: sonst vergrößert das System beim ersten
  Start die Systempartition auf die ganze Karte, und für die Datenpartition
  bleibt kein Platz (Skript `resize_early`, wirkt nur mit diesem Wort);
- `video=HDMI-A-1:1024x600M@60D` **anhängen**: ohne diesen Eintrag bleibt
  der Koffer-Bildschirm schwarz (er meldet sich nicht selbst am HDMI an).

```sh
cat /Volumes/bootfs/cmdline.txt                 # check: contains " resize"
cp /Volumes/bootfs/cmdline.txt ~/cmdline.txt.orig
sed -i '' -E -e 's/ resize( |$)/\1/' -e '1 s/$/ video=HDMI-A-1:1024x600M@60D/' /Volumes/bootfs/cmdline.txt
cat /Volumes/bootfs/cmdline.txt                 # one line, no "resize", ends with video=...
diskutil eject /Volumes/bootfs
```

Steht in `cmdline.txt` **kein** `resize`: nicht weitermachen, sondern
klären (dann vergrößert diese Image-Version anders).

## 2. Erster Start und Grundpakete

Karte in den Koffer, USB-Stecker an der Powerbank anstecken. Der erste Start dauert länger
(Benutzer, WLAN und SSH werden eingerichtet). Nach ein bis zwei Minuten (Mac):

```sh
ssh-keygen -R bwgtime.local        # forget the key of the old installation
ssh bwg@bwgtime.local
```

### Datenpartition anlegen (Phase 4)

**Zuerst**, solange die Systempartition noch klein ist (sonst reicht der
Platz für die Updates nicht). Eigene Partition für die Zeiten (ext4, 1 GiB,
Name `data`) am Ende der Karte; danach wird die Systempartition in den Platz
dazwischen vergrößert. Voraussetzung: `resize` wurde in Abschnitt 1 entfernt.
Prüfen:

```sh
lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINT /dev/mmcblk0
```

Erwartet: `mmcblk0p2` nur ca. 2 GB groß, davon nur ca. 100 MB frei (nicht
~29 GB). **Kein `apt update` vorher**: die Paketlisten allein würden den
freien Platz füllen. `parted`, `growpart`, `sfdisk` und `resize2fs` sind im
Image schon enthalten (geprüft 2026-12-27). Dann:

```sh
DISK_MIB=$(( $(cat /sys/block/mmcblk0/size) / 2048 ))
sudo parted -s /dev/mmcblk0 -- mkpart primary ext4 $((DISK_MIB - 1025))MiB 100%
lsblk /dev/mmcblk0                          # mmcblk0p3 (1G) must be listed; if not: sudo reboot
sudo mkfs.ext4 -L data /dev/mmcblk0p3
sudo growpart /dev/mmcblk0 2                # system partition up to the data partition
sudo resize2fs /dev/mmcblk0p2
sudo mkdir -p /data
echo 'LABEL=data  /data  ext4  defaults,noatime,nofail  0  2' | sudo tee -a /etc/fstab
sudo systemctl daemon-reload
sudo mount /data
lsblk -o NAME,SIZE,FSTYPE,LABEL,MOUNTPOINT /dev/mmcblk0
```

Erwartet (32-GB-Karte, 2026-12-27): `growpart` meldet `CHANGED: partition=2`,
`mmcblk0p2` ca. 28 GB unter `/`, `mmcblk0p3` 1 GB mit Label
`data` unter `/data`. Nach einem Neustart muss `/data` wieder eingehängt
sein (`findmnt /data`). `nofail`: ist die Partition einmal defekt, startet
der Pi trotzdem in die App (statt in eine Notfall-Konsole); die Zeiten
landen dann nicht dauerhaft auf der Karte (Warnung in der App: Phase 4, O18).

### Grundpakete

```sh
sudo apt update
sudo apt full-upgrade
sudo apt install git python3-pyqt5 cage python3-gpiozero python3-lgpio alsa-utils libinput-tools usbutils python3-pytest
sudo apt purge rpi-connect-lite         # remote access service, not needed
sudo apt autoremove
sudo reboot
```

## 3. Zweites WLAN

Der Imager richtet nur ein WLAN ein. Raspberry Pi OS verwaltet Netze mit
NetworkManager; weitere Netze kommen so dazu (Name und Passwort einsetzen,
nicht ins Repository schreiben):

```sh
sudo nmcli connection add type wifi con-name wlan2 ssid "<SSID>" wifi-sec.key-mgmt wpa-psk wifi-sec.psk "<password>"
nmcli connection show                     # both WLANs listed
```

Der Pi verbindet sich mit dem Netz, das in Reichweite ist. Sind beide da,
entscheidet die Priorität (höher gewinnt, Standard 0):

```sh
sudo nmcli connection modify wlan2 connection.autoconnect-priority 10
```

Das erste WLAN legt der Imager über cloud-init/netplan an; es heißt
`netplan-wlan0-<SSID>` (Name in `nmcli connection show`).

**Energiesparen des WLAN-Sticks abschalten** (Edimax EW-7811Un, siehe
[Hardware](hardware.md)). Sonst kann die Verbindung nach längerer Ruhe
wegbleiben, bis zum nächsten Neustart (O17):

```sh
printf '[connection]\nwifi.powersave = 2\n' | sudo tee /etc/NetworkManager/conf.d/wifi-powersave-off.conf
sudo systemctl restart NetworkManager
iw dev wlan0 get power_save               # expected: Power save: off
```

## 4. Repository klonen (Deploy-Key)

Das Repository ist privat (E24). Der Pi bekommt einen eigenen Schlüssel, der
nur lesen darf:

```sh
ssh-keygen -t ed25519 -N "" -C "bwgtime deploy key" -f ~/.ssh/bewerbstimer
cat ~/.ssh/bewerbstimer.pub
```

Die ausgegebene Zeile auf GitHub eintragen: Repository → Settings → Deploy
keys → Add deploy key, Titel `bwgtime`, **„Allow write access“ nicht
anhaken**. Einen alten Deploy-Key einer früheren Karte dort löschen.

```sh
cat >> ~/.ssh/config <<'EOF'
Host github-bewerbstimer
    HostName github.com
    User git
    IdentityFile ~/.ssh/bewerbstimer
    IdentitiesOnly yes
EOF
git clone git@github-bewerbstimer:SkyT01/bewerbstimer.git ~/zeitnehmung
```

Beim ersten Verbinden fragt SSH nach dem Fingerabdruck von github.com: mit
den offiziellen Werten vergleichen (GitHub-Doku „GitHub's SSH key
fingerprints“, ED25519: `SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU`),
dann `yes`.

## 5. Display, Ton, Touch

### Display
Der `video=`-Eintrag wurde schon in Abschnitt 1 gesetzt. Prüfen:
`~/zeitnehmung/phase1/display_check.sh` zeigt `HDMI-A-1: connected`,
`1024x600`. Fehlt er (Bildschirm schwarz), nachträglich am Pi:

```sh
sudo cp /boot/firmware/cmdline.txt /boot/firmware/cmdline.txt.bak
sudo sed -i '1 s/$/ video=HDMI-A-1:1024x600M@60D/' /boot/firmware/cmdline.txt
cat /boot/firmware/cmdline.txt     # must be a single line
sudo reboot
```

### Ton
```sh
amixer -c Headphones sset PCM 90%
sudo alsactl store
```

### Touch
Die Regel, die den Touch-Controller (`0eef:0005`) abschaltet, legt
`install.sh` an (Abschnitt 6). Hintergrund und Prüfung:
[phase1/README.md](../phase1/README.md), `phase1/touch_check.sh`.

### Optional: Hardware prüfen (Phase 1)

```sh
cd ~/zeitnehmung
./phase1/audio_test.py --device plughw:CARD=Headphones assets/audio
./phase1/buzzer_test.py
```

Ablauf und erwartete Werte in [phase1/README.md](../phase1/README.md).

## 6. Timer-App installieren

```sh
cd ~/zeitnehmung
python3 -m pytest -q tests          # all tests must pass
sudo ./deploy/install.sh
sudo reboot
```

Nach dem Neustart erscheint die Zeitnehmung von selbst (ca. 55 s ab
Einstecken). Prüfen:

```sh
journalctl -b -t zeitnehmung --no-pager | grep -E "INFO zeitnehmung|WARNING|ERROR"
```

Erwartet: `buzzer on BCM 24`, keine Warnungen, kein gelber Balken in der App.
Harmlos und immer da: zwei `[ERROR]`-Zeilen zu `Xwayland` (cage findet kein
X11; die App braucht es nicht).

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
5. legt `/data/zeitnehmung` an (gehört `timer`), auf der Datenpartition aus
   Abschnitt 2.
6. legt die Touch-Regel an, falls sie fehlt.
7. installiert `zeitnehmung.service`, schaltet die Textkonsole auf tty1 ab
   (`getty@tty1`) und aktiviert den Dienst beim Booten. Lief der Dienst schon,
   wird er mit der neuen Version neu gestartet.

Wartungskonsole bei laufender App: USB-Tastatur, **Strg+Alt+F2** (zurück mit
Strg+Alt+F1), oder SSH.

Updates später: `cd ~/zeitnehmung`, `git pull`, `sudo ./deploy/install.sh`
(siehe [Wartung](wartung.md#updates)).

Die Test-Unit `zeitnehmung-dev@.service` startet die App direkt aus
`~/zeitnehmung` (zum Probieren ohne Installation) und beendet dabei den
Kiosk-Dienst: `sudo systemctl start zeitnehmung-dev@bwg`, zurück mit
`sudo systemctl start zeitnehmung`.

## 7. Härtung (Phase 4)

Ziel: Strom abziehen (USB-Stecker an der Powerbank) ist jederzeit sicher.

1. **Datenpartition** `/data`: schon bei der Installation angelegt
   (Abschnitt 2). Dort liegen nur die Zeiten.
2. **Read-only-Root** (Systempartition als Overlay im Arbeitsspeicher, `/data`
   bleibt beschreibbar):
   ```sh
   sudo apt install overlayroot      # falls noch nicht installiert
   cd ~/zeitnehmung
   sudo ./deploy/overlay.sh on
   sudo reboot
   sudo ./deploy/overlay.sh status   # erwartet: "/ overlay", /data ext4 rw, /boot ro
   ```
   **Nicht** `raspi-config` verwenden: es setzt `overlayroot=tmpfs` ohne
   `recurse=0`, dann liegt auch `/data` nur im Arbeitsspeicher und alle Zeiten
   sind nach dem Ausschalten weg (O19). Die App zeigt in dem Fall den Banner
   „Datenpartition nur im Arbeitsspeicher“.
3. Tests:
   - App per `sudo pkill -f '^/usr/bin/python3 /opt/zeitnehmung/app/main.py'`
     beenden → startet innerhalb weniger Sekunden neu.
   - Während eines Laufs den USB-Stecker an der Powerbank ziehen → nach Neustart sind alle vorher
     gestoppten Zeiten da, System startet normal.

Änderungen am System (Updates, Konfiguration) danach nur mit deaktiviertem
Overlay, siehe [Wartung](wartung.md#updates).

## 8. Abschluss

- Image der fertigen Karte erstellen (wie Abschnitt 0) und sicher ablegen.
- Version und Datum in [CHANGELOG.md](../CHANGELOG.md) eintragen.
