# Hardware & Verkabelung

Stand: Analyse des SD-Karten-Backups vom 2026-12-26. Punkte mit
**[prüfen]** sind beim Hardwaretest (Phase 1) am Koffer zu bestätigen und
hier nachzutragen.

## 1. Kofferinhalt

| Komponente | Details | Quelle |
|---|---|---|
| Rechner | Raspberry Pi 2 Model B Rev 1.1 (ARMv7, 4 Kerne, 1 GB RAM) | Boot-Log |
| Bildschirm | 7" HDMI, 1024x600, mit USB-Touch (Touch wird nicht genutzt) | `config.txt`, Treiberpaket 2015 |
| Ton | Pi-Analogausgang (3,5-mm-Klinke) → Lautsprecher im Koffer. ALSA-Gerät `plughw:CARD=Headphones` (card 0), Regler `PCM`, 90 % (−6,6 dB) klar und ausreichend laut (Test 2026-12-27) | `dtparam=audio=on`, `aplay -l` |
| Lautsprecher | Typ, aktiv/passiv, eigene Stromversorgung **[prüfen]** | – |
| Start-Buzzer | Pilztaster (Mushroom-Button), Schließer gegen Masse, am Kofferport → Pin 18 (BCM 24). Taster selbst derzeit nicht verfügbar. | Code V1.13, Angabe Besitzer |
| Maus | Logitech RX 250 Optical Mouse (USB `046d:c050`) | `lsusb`, 2026-12-27 |
| WLAN | **Edimax EW-7811Un** (Realtek RTL8188CUS, USB `7392:7811`). Der Pi 2B hat kein eingebautes WLAN. Für Wartung per SSH, im Training nicht nötig. Funktioniert mit Trixie ohne Zusatztreiber. | `lsusb`, 2026-12-27 |
| Bluetooth | Targus USB-Bluetooth-Stick, **am 2026-12-27 entfernt** (nicht benötigt, E15) | Angabe Besitzer |
| Netzteil | Micro-USB, mind. 5 V / 2 A empfohlen; vorhandenes Modell **[prüfen]** | – |
| SD-Karte | Altsystem: 8 GB (Image 7,9 GB). Neu: neue Markenkarte, mind. 16 GB | Backup |
| Kabel/Stecker | Buzzer-Stecker am Koffer: Typ und Belegung **[prüfen]** | – |

Ein Foto vom Kofferinneren mit beschrifteten Komponenten gehört hierher
**[prüfen]**: `docs/img/koffer_innen.jpg`.

## 2. GPIO-Belegung

Ansicht der 40-poligen Stiftleiste, Pin 1 an der Ecke beim SD-Karten-Slot:

```
           3V3  (1) (2)  5V
         BCM 2  (3) (4)  5V
         BCM 3  (5) (6)  GND
         BCM 4  (7) (8)  BCM 14
           GND  (9) (10) BCM 15
        BCM 17 (11) (12) BCM 18
        BCM 27 (13) (14) GND
        BCM 22 (15) (16) BCM 23
           3V3 (17) (18) BCM 24   <== Start-Buzzer
        BCM 10 (19) (20) GND      <== Masse (naheliegend, [prüfen])
         BCM 9 (21) (22) BCM 25
        BCM 11 (23) (24) BCM 8
           GND (25) (26) BCM 7
         ...
```

| Funktion | Pin | BCM | wiringPi (alt) | Richtung | Status |
|---|---|---|---|---|---|
| **Start-Buzzer** | 18 | 24 | 5 | Eingang, Pull-up, aktiv LOW | **genutzt, bestätigt** |
| Masse Buzzer | 20? | – | – | – | **[prüfen]** |
| Wand links (GEMEINDE) | 16 | 23 | 4 | Eingang | nicht mehr genutzt |
| Wand rechts (GEMEINDE) | 22 | 25 | 6 | Eingang | nicht mehr genutzt |
| Lampe links (GEMEINDE) | 13 | 27 | 2 | Ausgang | nicht mehr genutzt |
| Lampe rechts (GEMEINDE) | 15 | 22 | 3 | Ausgang | nicht mehr genutzt |
| Unbekannt (alter Overlay-Pull-up) | 24, 12 | 8, 18 | – | – | ignorieren |

Hinweis: Das Altsystem nutzte die wiringPi-Nummerierung (Pi4J). Die neue
Software nutzt ausschließlich **BCM-Nummern**.

## 3. Buzzer-Schaltung

```
   Pi Pin 18 (BCM 24) ----+---- Buzzer-Taster ----+---- Pi Pin 20 (GND)
                          |                        
                 interner Pull-up (≈50 kΩ nach 3,3 V)
```

- Nicht gedrückt: Pin liest HIGH (Pull-up). Gedrückt: LOW.
- Keine externe Spannung anlegen. Die GPIOs vertragen **nur 3,3 V**, 5 V
  zerstört den Pi.
- Bei langem Kabel und Störungen: externer Pull-up 4,7 kΩ nach 3,3 V und
  100 nF parallel zum Taster helfen. Bisher nicht nötig.
- Prellverhalten und Druckdauer werden mit `phase1/buzzer_test.py` gemessen.
- **Test 2026-12-27 [Fakt]:** Kofferport per Hand kurzgeschlossen (Taster
  nicht verfügbar). Verkabelung Kofferport → Pi funktioniert: Ruhezustand
  `released`, Kurzschluss erkannt, keine Fehlauslösung in Ruhe. Das Signal
  flatterte während des Kurzschlusses stark (2306 Flanken bei ~15 Drücken,
  Lücken innerhalb eines Drucks bis 187 ms) – erwartbar beim Kurzschließen
  von Hand. **Test mit den echten Pilztastern steht aus** (O3).

## 4. Bildschirm

- Auflösung 1024x600 @ 60 Hz.
- Altsystem: erzwungen per `hdmi_cvt=1024 600 60 6 0 0 0`, `hdmi_group=2`,
  `hdmi_mode=87`, `hdmi_force_hotplug=1` in `config.txt`.
- Neues System (KMS-Treiber): diese Zeilen wirken nicht mehr. **Befund
  2026-12-27 [Fakt]:** Das Panel meldet weder Hotplug noch EDID
  (`HDMI-A-1: disconnected`, keine Modi, `Cannot find any crtc or sizes`),
  der Bildschirm bleibt ohne Eingriff schwarz.
- **Lösung:** an die Zeile in `/boot/firmware/cmdline.txt` anhängen:
  `video=HDMI-A-1:1024x600M@60D`
  (`M` = CVT-Timing wie das alte `hdmi_cvt`, `D` = Ausgang erzwingen wie das
  alte `hdmi_force_hotplug=1`). Danach `HDMI-A-1: connected`, Modus 1024x600,
  Bild am Panel scharf und vollständig (geprüft 2026-12-27).
- Touch-Controller: **D-WAV Scientific „By ZH851“, USB `0eef:0005`**
  (eGalax-Typ, Eingabegerät „BYZHYYZHY By ZH851“, als Touchscreen erkannt).
  Wird per udev-Regel `/etc/udev/rules.d/99-ignore-touchscreen.rules`
  (Treffer auf USB-ID) ignoriert; installiert und geprüft 2026-12-27
  (`LIBINPUT_IGNORE_DEVICE=1` nur am Touch, Maus unberührt). Siehe
  [Installation](installation.md).

## 5. USB-Belegung und Funk

Der Pi 2B hat **4 USB-Ports**. Belegung (Stand 2026-12-27):

| Port | Gerät |
|---|---|
| 1 | Touch-Controller des Bildschirms (wird ignoriert, braucht aber den Port, falls er im Bildschirmkabel steckt **[prüfen]**) |
| 2 | Maus |
| 3 | Edimax WLAN |
| 4 | **frei** – Tastatur (Wartung) oder USB-Stick (Zeiten-Export) |

Der frühere Targus-Bluetooth-Stick wurde entfernt (E15).

Bluetooth im Altsystem **[Fakt]**: gekoppelt war 2016 ein Bluetooth-Lautsprecher
„Anker A7910“. Der Ton lief zuletzt (2020) aber über den Analogausgang
(`~/.asoundrc` → `hw:0`, PulseAudio deaktiviert). Bluetooth-Audio ist für die
Zeitnahme **ungeeignet**: Die Verzögerung (typisch 100–300 ms, schwankend)
verschiebt den Startzeitpunkt. Im neuen System Bluetooth abschalten
(`sudo systemctl disable --now bluetooth`); ohne Stick hat der Pi 2B ohnehin
kein Bluetooth.

WLAN: Bei Verbindungsabbrüchen Energiesparen abschalten
(`sudo iw dev wlan0 set power_save off`; dauerhaft per NetworkManager
`wifi.powersave = 2`).

## 6. Stromversorgung

- Der Pi 2B braucht ca. 1–2 W, mit Bildschirm über USB entsprechend mehr.
  Altsystem setzte `max_usb_current=1` (mehr Strom für USB-Geräte).
- Übertaktung im Altsystem (`arm_freq=1000`, `over_voltage=2`) wird im neuen
  System **nicht** übernommen (Stabilität vor Leistung).
- Blitzsymbol oder `vcgencmd get_throttled` ≠ `0x0` = Unterspannung →
  besseres Netzteil.

## 7. Ersatzteile

| Teil | Ersatz | Hinweis |
|---|---|---|
| Raspberry Pi 2B | **Raspberry Pi 3B+** | Gleiche Größe, Anschlüsse, Befestigungslöcher und GPIO-Leiste. Software läuft unverändert. |
| SD-Karte | beliebige Markenkarte ≥ 16 GB (A1/A2) | Image aus Backup aufspielen, siehe [Wartung](wartung.md) |
| Netzteil | offizielles Micro-USB-Netzteil 5,1 V / 2,5 A | |
| Buzzer | beliebiger Schließer-Taster | zwischen Pin 18 und GND |
| Maus | beliebige USB-Maus | |

Ein Raspberry Pi 4/5 passt **nicht** ohne Umbau (Micro-HDMI, USB-C, anderes
Layout).
