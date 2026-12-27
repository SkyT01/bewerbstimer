# Altsystem V1.13 (Referenz)

Dokumentation des bis 2026 genutzten Systems, rekonstruiert aus dem
SD-Karten-Backup vom 2026-12-26. Dient als Referenz für das Verhalten der
neuen App. Programm, Pakete und Konfiguration sind in
[`legacy/`](../legacy/README.md) archiviert.

Kennzeichnung: **[Fakt]** = aus Dateien belegt, **[Vermutung]** = abgeleitet,
nicht bestätigt.

## 1. Backup

| Was | Wo |
|---|---|
| Vollständiges Image | wird **nicht** aufbewahrt (Entscheidung 2026-12-27, E25) |
| Archiv im Repository | [`legacy/`](../legacy/README.md): alle Java-Versionen V1.1–V1.13 und GEMEINDE, Startskripte, [Paketliste und Konfiguration](../legacy/system/README.md) |
| Entpackte Partitionen | `raspi_backup/extracted/boot`, `raspi_backup/extracted/rootfs` (nicht verändern) |
| Lauffähige Testkopie für den Mac | nur lokal beim Entwickler (`raspi_backup/timer_test/`, braucht Java 8), nicht im Repository |
| Original-SD-Karte | für das neue System neu beschrieben (2026-12-27) |

## 2. System

| Eigenschaft | Wert |
|---|---|
| Hardware | Raspberry Pi 2 Model B Rev 1.1, übertaktet (`arm_freq=1000`, `core_freq=500`, `sdram_freq=500`, `over_voltage=2`) |
| Betriebssystem | Raspbian 8 „Jessie“ (Basis-Image 2016-03-18, Desktop LXDE), keine Updates mehr |
| Hostname | `raspberrypi` |
| Benutzer | `pi`, App lief mit `sudo` (für GPIO-Zugriff) |
| Java | Oracle JDK 8 (`/usr/lib/jvm/jdk-8-oracle-arm32-vfp-hflt`) |
| GPIO-Bibliothek | Pi4J 1.1 (`/opt/pi4j/lib`), wiringPi-Nummerierung |
| Display | `hdmi_cvt=1024 600 60 6 0 0 0`, `hdmi_group=2`, `hdmi_mode=87`, `hdmi_force_hotplug=1` |
| Touch | Treiberpaket `RPI_2B_USB_TOUCH_CAP_…-1024x600-20151216` (Kernel 4.1.13) |
| Letzte Änderung `config.txt` | 20.06.2020 |
| Ton | ALSA direkt auf `hw:0` (Analogausgang, `~/.asoundrc`); PulseAudio deaktiviert (`autospawn = no`), letzter Standard-Ausgang `analog-stereo` (21.06.2020) |
| Bluetooth | 2016 gekoppelt: Lautsprecher „Anker A7910“; zuletzt nicht im Tonweg |
| WLAN | 8 Netzwerke in `wpa_supplicant.conf` hinterlegt (Inhalt nicht dokumentiert, enthält Passwörter) |

## 3. Start des Programms

- **[Fakt]** Autostart (`~/.config/lxsession/LXDE-pi/autostart`) öffnet ein
  Terminal mit `/home/start.sh`. Dieses startet die **Node.js-Version**
  (`sudo node server.js`) und Firefox mit `localhost:8080`.
- **[Fakt]** `~/.config/autostart/mypython.desktop` ruft `start.sh` ohne Pfad
  auf.
- **[Fakt]** Die Java-App V1.13 wird über `~/Desktop/start_JAVA.sh` gestartet:
  ```sh
  cd /home/pi/pywork/JAVA/Timer_V1.13
  sudo java -classpath '.:classes:*:classes:/opt/pi4j/lib/*' MyTimer
  ```
- **[Vermutung]** Im Betrieb wurde nach dem Hochfahren Firefox/Terminal
  geschlossen und `start_JAVA.sh` am Desktop per Doppelklick gestartet. Beim
  Hardwaretest bestätigen.

**Betrieb mit der alten Karte (bis 2026):** Pi starten, ggf. Firefox und Terminal
schließen, `start_JAVA.sh` am Desktop ausführen.

## 4. Quellcode V1.13

Ordner `/home/pi/pywork/JAVA/Timer_V1.13` (Java Swing), archiviert im
Repository unter [`legacy/java/Timer_V1.13`](../legacy/README.md):

| Datei | Inhalt |
|---|---|
| `MyTimer.java` | Hauptklasse: GPIO, Timer-Thread, Töne, Best/Mittel, GoPro |
| `TimeFrame.java` | Oberfläche (Swing): Anzeige, Buttons, Schieberegler, Liste |
| `MyListCellRenderer.java` | Farben der Zeitenliste |
| `TimeObject.java` | Zeit (ms), Gruppe, Fehler-Markierung |
| `GoProCotroller.java` | GoPro HERO3 per HTTP an `10.5.5.9` (Aufnahme Start/Stop) |
| `Constant.java` | Namen der Feedback-Ton-Typen |
| `audio/`, `img/` | Töne und Wappen |

Die Testkopie in `timer_test/` hat zusätzlich einen GPIO-Fallback und die
Leertaste als Start/Stopp (Änderungen vom 2026-12-26, nur für Tests am Mac).

## 5. Funktionen

### Start/Stopp
- Buzzer an wiringPi 5 (BCM 24, Pin 18), Pull-up, reagiert auf LOW,
  Entprellung 1000 ms in Pi4J. Jeder Druck schaltet Start ↔ Stopp um.
- Bildschirm-Buttons **Start** (links) und **Stop** (rechts).
- Mit Startton: Befehl wird abgespielt, Zeit startet beim `STOP`-Ereignis des
  Audio-Clips (Ende der Wiedergabe).
- Button **STARTSOUND ON/OFF** (oben rechts): bei OFF startet die Zeit sofort.
- Läufe ≤ 10 s werden verworfen.

### Startbefehle (Reihenfolge beim Durchklicken)

| # | Datei | Wappen | Beschriftung |
|---|---|---|---|
| 1 | `Angriffsbefehl_ooe_19.wav` (Start) | `OOE_klein.png` | |
| 2 | `Angriffsbefehl_Loeschangriff_BBL_Niedermayr_2018_v02.wav` | `OOE_klein.png` | |
| 3 | `OOE.wav` | `OOE_small_alt.png` | |
| 4 | `LUX.wav` | `LUX.png` | |
| 5 | `WKC.wav` | `NOE.png` | |
| 6 | `Lasberg.wav` | `Lasberg.png` | 2016 |
| 7 | `lakup-2017.wav` | `Lasberg.png` | 2017 |
| 8 | `Staffellauf_Start_Aktiv_2012.wav` | `OOE_Staffel.png` | |

Beim Programmstart wird `img/OOE.png` angezeigt, gespielt wird aber Befehl 1
(Anzeige und Auswahl passen bis zum ersten Klick nicht zusammen).

Befehl 1 ist tonidentisch mit dem Original von
`4.3.038_AID_FLA_Bronze_Silber_Angriffsbefehl_LFLB.wav`. Anders als die von
Hand zugeschnittenen Befehle 3–6 war er nicht zugeschnitten (ca. 0,5–0,65 s
Nachhall), die Zeit startete hier also etwas später. Befehl 8 (Staffel
2012) ist durch `4.3.038_AID_FLA_Bronze_Silber_Start_Aktiv_Staffel_synchron`
abgelöst (neue Aufnahme, 10,2 s statt 9,0 s).

### Bewertung
- Schieberegler 15–60 s, Standard 40 s = Zielzeit `T`.
- `d < T − 3 s` → `applause.wav`; `d > T + 3 s` → `bad.wav`;
  dazwischen und `d <` Mittelwert → `anton.wav`.
- Liste: grün `d ≤ T`, rot `d > T`, blau = Fehler markiert. Anzeige
  `SS,hh`, Schrift 52 pt; laufende Zeit 152 pt.
- Bestzeit: Minimum ohne Fehler-Läufe. Mittelwert: **alle** Läufe inklusive
  Fehler-Läufe.

### Zeitenliste
- Rechtsklick: Fehler-Markierung umschalten.
- Doppelklick oder 3 s gedrückt halten: Zeit löschen (ohne Rückfrage).
- Zeiten nur im Arbeitsspeicher, nach Neustart weg. CSV-Export im Code
  vorhanden, aber auskommentiert.

### Nicht mehr genutzt
- Gruppenwahl (Wappen-Button unten, 10 Gruppen: Rainbach B/I/G/3,
  Lichtenau 1/2, Lasberg, Lamm 1/2, Hörschlag); Anzeige in der Liste war
  bereits auskommentiert.
- GoPro: Start 14 s nach Start, Stopp 10 s nach Stopp, per HTTP an `10.5.5.9`.
  Wird bei jedem Lauf aufgerufen, auch ohne GoPro.
- „Didi Special“ (`special.wav` nach dem Startbefehl), Button auskommentiert.
- GEMEINDE-Variante (`pywork/JAVA/GEMEINDE`): zwei Wandsensoren und zwei
  Lampen (BCM 23/25 Eingänge, 27/22 Ausgänge).
- Node.js-Version (`pywork/NODE`, mehrere Backups 2016–2017).

## 6. Bekannte Schwächen

| Schwäche | Auswirkung | Lösung im neuen System |
|---|---|---|
| Timer-Thread in Dauerschleife | ein CPU-Kern 100 %, UI träge | Anzeige per QTimer ~30 fps |
| UI-Updates aus fremdem Thread | sporadische Fehler (NullPointerException im Test) | UI nur im Qt-Hauptthread |
| Start hängt am „Wiedergabe-Ende“-Ereignis | Startzeit ungenau | Start = Druck + WAV-Dauer + Latenz |
| Buzzer während Startbefehl | Zustand undefiniert | Abbruch des Laufs |
| Start-Button während Lauf | zweiter Timer-Thread | Start nur im Zustand Bereit |
| Zeiten nur im RAM | Verlust bei Absturz/Ausschalten | CSV mit fsync |
| Hartes Ausschalten | SD-Karte kann beschädigt werden | Read-only-Root |
| Alles fest im Code | neue Befehle nur per Neukompilieren | `config.toml` |
| Touch unzuverlässig | Geisterklicks | Touch deaktiviert |
| Löschen ohne Rückfrage | versehentliches Löschen | Bestätigung |
| `sudo` für die App | unnötige Rechte | eigener Benutzer in Gruppe `gpio` |
