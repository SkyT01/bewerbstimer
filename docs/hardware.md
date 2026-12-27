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
| Lautsprecher | **Anker**-Würfel (vermutlich „Anker A7910“, war im Altsystem per Bluetooth gekoppelt), aktiv, eigener Akku. Ein/Aus: kleiner Taster seitlich. Angeschlossen per Kabel Klinke 3,5 mm (Pi) → Micro-USB (Lautsprecher); die Micro-USB-Buchse dient als Analog-Eingang, Bluetooth wird nicht genutzt. Eingeschaltet nur leichtes Rauschen, Ton nur beim Ausschalten. | Fotos, Angabe Besitzer 2026-12-27 |
| Start-Buzzer | Pilztaster (Mushroom-Button), Schließer, an Buchse A oder B der Seitenplatte → Pin 18 (BCM 24). Taster selbst derzeit nicht verfügbar. | Code V1.13, Angabe Besitzer |
| Maus | Logitech RX 250 Optical Mouse (USB `046d:c050`) | `lsusb`, 2026-12-27 |
| WLAN | **Edimax EW-7811Un** (Realtek RTL8188CUS, USB `7392:7811`). Der Pi 2B hat kein eingebautes WLAN. Für Wartung per SSH, im Training nicht nötig. Funktioniert mit Trixie ohne Zusatztreiber. | `lsusb`, 2026-12-27 |
| Bluetooth | Targus USB-Bluetooth-Stick, **am 2026-12-27 entfernt** (nicht benötigt, E15) | Angabe Besitzer |
| Stromversorgung | **Powerbank „stay mobile“** im Koffer. Oberer USB-A-Ausgang → Micro-USB am Pi; unterer Ausgang nicht mehr genutzt. Ein = Stecker anstecken, Aus = Stecker abziehen. | Fotos, Angabe Besitzer 2026-12-27 |
| Ladegerät | **Micro-USB-Netzteil** (nicht im Koffer verbaut) zum Laden der Powerbank, etwa alle 3–4 Übungen; dabei auch den Lautsprecher laden (Audiokabel am Lautsprecher abstecken, Netzteil anstecken, danach Audiokabel wieder anstecken). | Angabe Besitzer 2026-12-27 |
| LAN-Kabel | Liegt im Deckel, nur für die Wartung. | Angabe Besitzer 2026-12-27 |
| SD-Karte | Altsystem: 8 GB (Image 7,9 GB). Neu: neue Markenkarte, mind. 16 GB | Backup |
| Buzzer-Buchsen | Seitenplatte mit **2 Buchsen à 3 Kontakte**, parallel geschaltet. Ansicht von außen: Taster verbindet die **linken zwei** Kontakte, der rechte ist frei. Steckertyp: **Hirschmann**, 3-polig. Siehe Abschnitt 3. | Fotos, Angabe Besitzer 2026-12-27 |

### Fotos (Stand 2026-12-27)

| | |
|---|---|
| ![Koffer geschlossen](img/koffer_aussen.jpg) | ![Seitenplatte mit Buzzer-Buchsen](img/koffer_buchsen.jpg) |
| Koffer geschlossen | Seitenplatte mit Buchse A (links) und B (rechts) |
| ![Kofferinneres](img/koffer_innen.jpg) | ![Koffer offen im Betrieb](img/koffer_offen.jpg) |
| Unterteil: Maus, Lautsprecher, Pi, Powerbank | Im Betrieb: Bildschirm und LAN-Kabel im Deckel |

### Übersicht

![Schema: Komponenten und Verbindungen](img/schema_uebersicht.svg)

| Nr. | Komponente | Verbindung | Erklärung |
|---|---|---|---|
| ① | Powerbank | oberer USB-A → Micro-USB am Pi | Einzige Stromquelle im Betrieb. Stecker abziehen = Pi aus (sicher, System schreibgeschützt). |
| ② | Raspberry Pi 2B | – | Rechner mit SD-Karte. Versorgt Bildschirm, Maus und WLAN-Stick über USB. |
| – | Bildschirm 7" (Deckel) | HDMI (Bild) + USB vom Pi (Strom und Touch) | Touch wird per udev-Regel ignoriert, das USB-Kabel ist trotzdem nötig (Strom). |
| ③ | Lautsprecher Anker | Klinke 3,5 mm am Pi → Micro-USB am Lautsprecher | Analog statt Bluetooth: keine schwankende Verzögerung beim Startbefehl. Eigener Akku, eigener Ein/Aus-Taster. |
| ④ | Maus | USB | Bedienung (Touch ist aus). |
| ⑤ | WLAN-Stick Edimax | USB | Nur Wartung per SSH. |
| ⑥ | LAN-Kabel | LAN-Buchse am Pi | Nur Wartung, Alternative zum WLAN. |
| ⑦ | Seitenplatte | Flachbandkabel von der GPIO-Leiste | Buchse A und B für die Pilztaster, parallel. |
| ⑧ | Micro-USB-Netzteil | – | Nur zum Laden (Powerbank, Lautsprecher), etwa alle 3–4 Übungen. |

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
        BCM 10 (19) (20) GND      (Masse: einer der GND-Pins, siehe unten)
         BCM 9 (21) (22) BCM 25
        BCM 11 (23) (24) BCM 8
           GND (25) (26) BCM 7
         ...
```

| Funktion | Pin | BCM | wiringPi (alt) | Richtung | Status |
|---|---|---|---|---|---|
| **Start-Buzzer** | 18 | 24 | 5 | Eingang, Pull-up, aktiv LOW | **genutzt, bestätigt** |
| Masse Buzzer | einer der GND-Pins (6, 9, 14, 20, 25, 30, 34, 39) | – | – | – | welcher, ist unbekannt; alle GND sind im Pi verbunden, daher egal |
| Wand links (GEMEINDE) | 16 | 23 | 4 | Eingang | nicht mehr genutzt |
| Wand rechts (GEMEINDE) | 22 | 25 | 6 | Eingang | nicht mehr genutzt |
| Lampe links (GEMEINDE) | 13 | 27 | 2 | Ausgang | nicht mehr genutzt |
| Lampe rechts (GEMEINDE) | 15 | 22 | 3 | Ausgang | nicht mehr genutzt |
| Unbekannt (alter Overlay-Pull-up) | 24, 12 | 8, 18 | – | – | ignorieren |

Hinweis: Das Altsystem nutzte die wiringPi-Nummerierung (Pi4J). Die neue
Software nutzt ausschließlich **BCM-Nummern**.

## 3. Buzzer-Schaltung und Verdrahtung

![Verdrahtungsplan Start-Buzzer](img/verdrahtung_buzzer.svg)

- Weg: GPIO Pin 18 (BCM 24) und Masse (einer der GND-Pins) → Flachbandkabel durch den Kofferboden
  → Seitenplatte → Buchse A und Buchse B (parallel) → Pilztaster.
- Buchse (Ansicht von außen, Kontakte von links 1–2–3): Taster gedrückt =
  **Kontakt 1 und 2 verbunden** (Angabe Besitzer 2026-12-27). Kontakt 3 frei.
  Welcher der beiden Signal und welcher Masse ist, ist **[prüfen]**; für einen
  einfachen Taster ohne Lampe ist es egal.
- Beide Buchsen wirken gleich: ein Druck auf einen der beiden Taster startet
  bzw. stoppt. Zwei Taster gleichzeitig gedrückt = ein Signal.
- Stecker für einen neuen Pilztaster: Schließer an Kontakt 1 und 2 des
  3-poligen Hirschmann-Steckers, Kontakt 3 frei lassen.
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
| 1 | Bildschirm (Strom und Touch; Touch wird ignoriert, der Port wird für den Strom gebraucht) |
| 2 | Maus |
| 3 | Edimax WLAN |
| 4 | **frei** – Tastatur (Wartung) |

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

- Im Betrieb nur die **Powerbank** im Koffer (oberer USB-A-Ausgang → Pi).
  Bildschirm, Maus und WLAN hängen am Pi. Der Lautsprecher hat einen eigenen
  Akku.
- **Laden:** etwa alle 3–4 Übungen die Powerbank mit dem Micro-USB-Netzteil
  laden, dabei auch den Lautsprecher laden. Der Lautsprecher hat nur eine
  Micro-USB-Buchse für Audio und Laden: Audiokabel ab, Netzteil an, danach
  Audiokabel wieder anstecken.
- Der Pi 2B braucht ca. 1–2 W, mit Bildschirm über USB entsprechend mehr.
  Altsystem setzte `max_usb_current=1` (mehr Strom für USB-Geräte).
- Übertaktung im Altsystem (`arm_freq=1000`, `over_voltage=2`) wird im neuen
  System **nicht** übernommen (Stabilität vor Leistung).
- Blitzsymbol oder `vcgencmd get_throttled` ≠ `0x0` = Unterspannung →
  besseres Netzteil bzw. Powerbank laden oder ersetzen (der Pi braucht 5 V /
  mind. 2 A am Ausgang).

## 7. Ersatzteile

| Teil | Ersatz | Hinweis |
|---|---|---|
| Raspberry Pi 2B | **Raspberry Pi 3B+** | Gleiche Größe, Anschlüsse, Befestigungslöcher und GPIO-Leiste. Software läuft unverändert. |
| SD-Karte | beliebige Markenkarte ≥ 16 GB (A1/A2) | Image aus Backup aufspielen, siehe [Wartung](wartung.md) |
| Powerbank | beliebige Powerbank mit USB-A-Ausgang 5 V / mind. 2 A | Ladestand reicht laut Besitzer für 3–4 Übungen |
| Micro-USB-Netzteil (Laden) | beliebiges Micro-USB-Netzteil 5 V / 2 A | auch direkt am Pi nutzbar, falls die Powerbank ausfällt |
| Buzzer | beliebiger Schließer-Taster | an Kontakt 1 und 2 eines 3-poligen Hirschmann-Steckers |
| Maus | beliebige USB-Maus | |

Ein Raspberry Pi 4/5 passt **nicht** ohne Umbau (Micro-HDMI, USB-C, anderes
Layout).
