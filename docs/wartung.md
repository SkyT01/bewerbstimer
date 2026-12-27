# Wartung & Fehlerbehebung

## SD-Karte sichern und wiederherstellen

Ein vollständiges Image der SD-Karte ist die schnellste Wiederherstellung.
Images gehören **nicht** ins Git-Repository (mehrere GB), sondern auf das
**OneDrive der Feuerwehr Rainbach** (O11).

### Image erstellen (Mac)

```sh
diskutil list                                   # SD-Karte finden, z. B. /dev/disk4
diskutil unmountDisk /dev/disk4
sudo dd if=/dev/rdisk4 of=zeitnehmung_JJJJ-MM-TT.img bs=4m status=progress
shasum -a 256 zeitnehmung_JJJJ-MM-TT.img > zeitnehmung_JJJJ-MM-TT.img.sha256
```

**Achtung:** Die Disk-Nummer genau prüfen. Ein falsches `of=` oder `if=`
überschreibt die Mac-Festplatte.

### Image zurückspielen

Raspberry Pi Imager → „Eigenes Image“ → `.img` wählen → auf die neue Karte
schreiben. Vorher Prüfsumme kontrollieren:

```sh
shasum -a 256 -c zeitnehmung_JJJJ-MM-TT.img.sha256
```

### Vorhandene Backups

| Datei | Inhalt | SHA-256 |
|---|---|---|
| `raspi_backup_2026-12-26.img` (7,9 GB) | Altsystem V1.13, Raspbian 8 | `aaeeab5857166dc6c7e871ea59d55ce9d505b8377c89a9794cf47643fe22201f` |

Ablageort: OneDrive der Feuerwehr Rainbach (O11). Das Programm des
Altsystems liegt zusätzlich im Repository unter [`legacy/`](../legacy/README.md).

## Zeiten sichern

Zeiten liegen in `/data/zeitnehmung/uebung_NNNN.csv` (Ereignisprotokoll,
Aufbau siehe [Architektur](architektur.md#7-datenablage)). Die App hat
keinen Export-Knopf (E22). Bei Bedarf per SSH vom Mac/PC abholen:

```sh
scp 'bwg@bwgtime.local:/data/zeitnehmung/*.csv' .
```

## Konfiguration ändern

Datei `/etc/zeitnehmung/config.toml` (Aufbau siehe
[Architektur](architektur.md#6-konfiguration)), danach
`sudo systemctl restart zeitnehmung`.

`deploy/install.sh` überschreibt diese Datei nicht. Hat sich die Vorlage im
Repository geändert (z. B. neuer Startbefehl), legt es sie als
`/etc/zeitnehmung/config.toml.new` daneben. Übernehmen:
`sudo ./deploy/install.sh --replace-config` (alte Datei →
`config.toml.bak`; eigene Änderungen danach wieder eintragen) oder von Hand
zusammenführen.

Das System ist schreibgeschützt (Overlay), daher zuerst das Overlay ausschalten:

```sh
cd ~/zeitnehmung
sudo ./deploy/overlay.sh off; sudo reboot
sudo nano /etc/zeitnehmung/config.toml
sudo systemctl restart zeitnehmung
sudo ./deploy/overlay.sh on; sudo reboot
```

Mit aktivem Overlay landen Änderungen am System (auch `git pull`,
`install.sh`, `apt`) nur im Arbeitsspeicher und sind nach dem Neustart weg.
`sudo ./deploy/overlay.sh status` zeigt den aktuellen Zustand. Nicht
`raspi-config` für das Overlay verwenden (siehe
[Installation](installation.md#7-härtung-phase-4)).

### Neuen Startbefehl hinzufügen
1. Original-WAV (16 bit) nach `assets/audio/original/` im Repository legen.
   MP3 vorher umwandeln (Mac: `afconvert -f WAVE -d LEI16 in.mp3 out.wav`).
2. Zuschneiden, damit die Datei mit dem letzten Wort endet (die Zeit startet
   am Dateiende):
   ```sh
   python3 tools/trim_start_sound.py assets/audio/original/<datei>.wav assets/audio/<datei>.wav
   ```
   Ergebnis anhören (Mac: `afplay assets/audio/<datei>.wav`). Schnitt zu früh
   oder zu spät: `--end-s <sekunden>` angeben.
3. Herkunft und Schnittpunkt in `assets/audio/QUELLEN.md` eintragen, Wappen
   (PNG) nach `assets/img/`, Eintrag in `config.toml` unter `[[start_sounds]]`.
4. Auf den Pi bringen (`git pull`, dann
   `sudo ./deploy/install.sh --replace-config`, siehe oben). Der Dienst
   startet dabei neu.

## Updates

Etwa einmal pro Saison, vor dem ersten Training:

1. Overlay deaktivieren: `sudo ./deploy/overlay.sh off`, Neustart.
2. Systemupdate: `sudo apt update` und danach `sudo apt full-upgrade`.
3. App-Update: im Repository-Ordner `git pull`, dann `sudo ./deploy/install.sh`.
4. Kurztest: Lauf mit Buzzer, Ton, Maus.
5. Overlay aktivieren: `sudo ./deploy/overlay.sh on`, Neustart, danach
   `sudo ./deploy/overlay.sh status` prüfen.
6. Neues Image erstellen und auf dem OneDrive ablegen.

## Logs ansehen

```sh
journalctl -b -t zeitnehmung          # Log der App seit dem letzten Start
journalctl -f -t zeitnehmung          # live mitlesen
journalctl -b -u zeitnehmung          # Start/Stopp/Neustart des Dienstes
systemctl status zeitnehmung
```

## Fehlerbehebung

| Symptom | Mögliche Ursache | Prüfen / Abhilfe |
|---|---|---|
| Bildschirm bleibt schwarz | HDMI, Auflösung | Kabel; `phase1/display_check.sh`; `video=`-Eintrag in `cmdline.txt` |
| Regenbogen-Bild, kein Start | SD-Karte defekt oder leer | Ersatzkarte einlegen |
| Blitzsymbol, Abstürze | Unterspannung | `vcgencmd get_throttled` (soll `0x0`), Powerbank laden oder ersetzen |
| App startet nicht | Fehler in App/Konfiguration | `journalctl -b -t zeitnehmung` |
| App startet ständig neu | Konfigurationsfehler | Log ansehen, `config.toml` prüfen |
| Kein Ton | Lautstärke, falsches Gerät | `aplay -l`, `alsamixer`, `phase1/audio_test.py` |
| Buzzer ohne Wirkung | Kabel, Stecker, Pin | `sudo systemctl stop zeitnehmung`, dann `phase1/buzzer_test.py` |
| Buzzer löst doppelt aus | Prellen/Flattern, Kontakte verschmutzt | `rearm_ms` in `config.toml` erhöhen; Taster-Kontakte und Stecker prüfen |
| Geisterklicks | Touch nicht deaktiviert | `phase1/touch_check.sh` (soll `LIBINPUT_IGNORE_DEVICE=1` zeigen) |
| Maus geht nicht | udev-Regel trifft Maus | Regel in `/etc/udev/rules.d/99-ignore-touchscreen.rules` prüfen |
| Zeiten nach Neustart weg | Datenpartition nicht gemountet | `findmnt /data` |
| Gelber Balken „Datenpartition nur im Arbeitsspeicher“ | `/data` liegt im Overlay (RAM), `overlayroot` ohne `recurse=0` | `findmnt /data` (Typ muss `ext4` sein); `cmdline.txt` prüfen, siehe [Installation](installation.md) Abschnitt 7 |
| Gelber Balken „Datenpartition fehlt“ | `/data` nicht eingehängt (Partition defekt oder Eintrag in `/etc/fstab` fehlt) | `findmnt /data`, `lsblk -f`, `sudo fsck -y /dev/mmcblk0p3`, dann Neustart; Zeiten dieser Übung gehen beim Ausschalten verloren |
| Nur blinkender Cursor | Dienst läuft nicht | `systemctl status zeitnehmung`, `journalctl -b -u zeitnehmung` |
| Konsole nötig, App läuft | – | USB-Tastatur, Strg+Alt+F2 (zurück: Strg+Alt+F1) oder SSH |

## Notfall: Altsystem verwenden

Die alte SD-Karte (V1.13) ist unverändert aufbewahrt. Karte tauschen, Pi
starten. Der Autostart öffnet die alte Node-Version in Firefox; Firefox und
Terminal schließen, dann am Desktop `start_JAVA.sh` doppelklicken. Details in
[altsystem.md](altsystem.md).
