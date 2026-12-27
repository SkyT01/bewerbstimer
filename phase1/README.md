# Phase 1: Hardwaretest am Koffer

Skripte für den Pi 2B im Koffer, direkt nach dem Aufspielen des neuen Systems.
Ziel: Display, Ton, Buzzer, Maus und Touch-Deaktivierung prüfen, bevor die App
entwickelt wird. Siehe [PLAN.md](../PLAN.md) § 5 Phase 1 und
[Installation](../docs/installation.md).

| Skript | Prüft |
|---|---|
| `display_check.sh` | HDMI-Status, Auflösungen, EDID (meldet das Panel 1024x600?) |
| `audio_test.py` | Spielt WAVs über ALSA, misst die Wiedergabe-Verzögerung gegenüber der WAV-Dauer |
| `buzzer_test.py` | Rohe Flanken an BCM 24 / Pin 18: Verkabelung, Prellen, Druckdauer |
| `touch_check.sh` | Listet Eingabegeräte mit USB-ID und Einordnung Touchscreen/Maus |
| `touch_disable.sh` | Erstellt die udev-Regel, mit der libinput den Touch ignoriert |

## 0. SD-Karte vorbereiten

1. Raspberry Pi Imager: **Raspberry Pi OS Lite (32-bit)**, aktuelle Version.
   Prüfen, dass Pi 2B unterstützt wird.
2. In den Imager-Einstellungen: Hostname (z. B. `zeitnehmung`), Benutzer,
   ggf. WLAN, **SSH aktivieren**.
3. Neue SD-Karte verwenden. Die alte Karte unverändert als Rückfallebene
   aufbewahren.

## 1. Erster Start

```sh
sudo apt update
sudo apt full-upgrade
sudo apt install python3-gpiozero python3-lgpio alsa-utils libinput-tools edid-decode usbutils
```

Diesen Ordner, die aktuellen Startbefehle und die alten Töne auf den Pi
kopieren (vom Mac, im Projektordner):

```sh
rsync -av phase1 assets bwg@bwgtime.local:
rsync -av ~/Downloads/raspi_backup/timer_test/Timer_V1.13/audio bwg@bwgtime.local:
```

Beim Audiotest `assets/audio` zuerst prüfen (die aktuellen Startbefehle).

Am Pi: `chmod +x phase1/*.sh phase1/*.py`

## 2. Display

```sh
./phase1/display_check.sh
```

- `HDMI-A-1: connected` und `1024x600` in der Liste: nichts zu tun.
- `disconnected` ohne Modi (so beim Koffer-Bildschirm, 2026-12-27):
  ` video=HDMI-A-1:1024x600M@60D` an die einzige Zeile in
  `/boot/firmware/cmdline.txt` anhängen, neu starten, erneut prüfen
  (Details in [installation.md](../docs/installation.md#display)).
- Die alten `hdmi_cvt`/`hdmi_mode`-Zeilen wirken mit dem KMS-Treiber nicht.

## 3. Ton

```sh
aplay -l                                  # Analog-Ausgang finden ("Headphones")
amixer -c Headphones scontrols            # meist "PCM"
amixer -c Headphones sset PCM 90%
./phase1/audio_test.py --device plughw:CARD=Headphones audio --repeat 3
```

- `plughw:` wandelt Abtastrate/Format um. Nötig, weil die WAVs gemischte
  Abtastraten haben (11,025 / 44,1 / 48 kHz).
- Größte Verzögerung notieren. Liegt sie bei einigen 10 ms oder schwankt sie,
  darf die App sich nicht auf das „Wiedergabe-beendet“-Ereignis verlassen
  (Plan, Verbesserung 1).
- Lautstärke und Klang über die Kofferlautsprecher nach Gehör beurteilen.

## 4. Buzzer

```sh
./phase1/buzzer_test.py --csv buzzer_edges.csv
```

- Anfangszustand muss `released` sein. `PRESSED` in Ruhe bedeutet: Verkabelung
  oder Polarität falsch.
- 10+ mal drücken: kurz tippen, lang halten, schneller Doppeldruck.
- Aus der Zusammenfassung notieren: größte Prellzeit, kürzeste/längste
  Druckdauer. Die Entprellzeit der App muss über der Prellzeit und unter der
  kürzesten Druckdauer liegen.
- Kein `sudo` nötig, wenn der Benutzer in der Gruppe `gpio` ist (Standard).
- Test am Mac ohne Hardware: `python3 buzzer_test.py --mock` (braucht
  `gpiozero`).

## 5. Maus und Touch

```sh
./phase1/touch_check.sh
```

1. Touch-Gerät finden (`ID_INPUT_TOUCHSCREEN=1`), `ID_VENDOR_ID` /
   `ID_MODEL_ID` notieren. Im Zweifel Maus abstecken und erneut ausführen.
2. Regel ansehen, dann installieren:
   ```sh
   ./phase1/touch_disable.sh id <VENDOR_ID> <MODEL_ID>
   ./phase1/touch_disable.sh id <VENDOR_ID> <MODEL_ID> --install
   ```
   Teilt sich der Touch-Controller die ID mit einem benötigten Gerät:
   `./phase1/touch_disable.sh name "<Gerätename>" --install`.
3. `touch_check.sh` erneut: Touch-Gerät zeigt `LIBINPUT_IGNORE_DEVICE=1`, die
   Maus nicht.
4. Neustart. Die endgültige Prüfung erfolgt in Phase 3 mit cage: Berührungen
   wirken nicht, die Maus geht. Hinweis: Qt eglfs beachtet die Regel nur mit
   dem libinput-Plugin, nicht mit den evdev-Plugins.

## 6. Ergebnisse festhalten

In [docs/hardware.md](../docs/hardware.md) und
[docs/entscheidungen.md](../docs/entscheidungen.md) (O3–O8) übertragen.

| Punkt | Ergebnis (Koffer-Test 2026-12-27) |
|---|---|
| OS-Version / Kernel | Raspbian 13 „trixie“ (Debian 13.6), Lite 32-bit, Image 2026-12-25 |
| SD-Karte | 32 GB, Root auf 29 GB erweitert, keine Fehler im `dmesg` (erste Karte war defekt, neu bespielt) |
| Netzwerk | Edimax EW-7811Un (RTL8188CUS) per WLAN, ohne Zusatztreiber; Hostname `bwgtime` |
| Display: 1024x600 nativ oder per cmdline? | **cmdline nötig**: Panel meldet weder Hotplug noch EDID. `video=HDMI-A-1:1024x600M@60D` → Bild scharf und vollständig |
| Audio-Gerät, Lautstärke | `plughw:CARD=Headphones`, Regler `PCM` 90 % (−6,6 dB), klar und deutlich |
| Audio: größte Verzögerung [ms] | `aplay`-Mehrzeit LFLB 118–124 ms, Staffel 50–56 ms, Schwankung ≤ 6 ms (Obergrenze, Endwert mit App) |
| Buzzer: Anfangszustand, Prellen | `released`; Verkabelung Kofferport → Pi OK; Test nur per Hand-Kurzschluss (starkes Flattern), **Buzzer noch messen** |
| Buzzer: Masse-Pin, Steckertyp | offen |
| Touch-Controller: Name, Vendor:Product | „BYZHYYZHY By ZH851“, `0eef:0005`, Touchscreen |
| Maus funktioniert nach Touch-Regel | Touch von libinput ignoriert, Maus (Logitech RX 250) gelistet |
| Neustart: Display und Touch-Regel bleiben | OK (2026-12-27): `LIBINPUT_IGNORE_DEVICE=1` am Touch nach Neustart |
| Start des Altsystems im Betrieb (O7) | per Skript `start_JAVA.sh` am Desktop, siehe [legacy/](../legacy/README.md) |
