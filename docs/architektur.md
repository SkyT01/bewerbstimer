# Architektur der Timer-App

Stand: Phase 3 (2026-12-27). Die App läuft am Mac und am Koffer (unter cage,
siehe [Test am Koffer](test-koffer-phase2.md)); Kiosk-Dienst, Installation und
USB-Export sind gebaut (Abschnitte 7 und 11), der Test am Koffer steht aus
([Test Phase 3](test-koffer-phase3.md)). Noch offen: Härtung (Phase 4).
Entscheidungen und ihre Begründung stehen in
[entscheidungen.md](entscheidungen.md).

## 1. Überblick

```
 Buzzer (BCM 24) --gpiozero--> BuzzerInput --(Qt-Signal)--+
   (eigener Thread, Zeitstempel + Entprellung)             |
 Maus (Buttons), Leertaste --> MainWindow ----------------+--> Session --> PracticeStore --> CSV
                                     ^                    |    |  RunController (Zustandsautomat)
                                     |                    |    |  Practice (Zeitenliste, Statistik)
                                     +-- ScreenState <----+    |  rate() (Bewertung)
                                                               +--> ProcessPlayer --> aplay
```

| Modul (`app/zeitnehmung/`) | Aufgabe | Qt? |
|---|---|---|
| `config.py` | `config.toml` laden, prüfen, Standardwerte, Hinweise | nein |
| `debounce.py` | Buzzer-Entprellung aus rohen Flanken | nein |
| `run_controller.py` | Zustandsautomat, Laufdauer | nein |
| `rating.py` | Bewertung gut/schlecht/besser als Mittel, Listenfarbe | nein |
| `results.py` | Übung als Ereignisprotokoll, Bestzeit/Mittel, CSV mit fsync, Übungsnummer | nein |
| `session.py` | verbindet alles, erzeugt den Anzeigezustand (`ScreenState`) | nein |
| `sound.py` | WAV-Dauer, Wiedergabe über `aplay` (Mac: `afplay`) | nein |
| `gpio_input.py` | Buzzer über gpiozero, Zeitstempel im Callback | nein |
| `export.py` | USB-Export: lesbare Tabellen, Übersicht, Rohdaten (E22) | nein |
| `usb_export.py` | Ablauf Einhängen → Export → Aushängen über den Root-Helfer (E23) | nein |
| `ui/view_model.py` | `ScreenState`, Zeitformat | nein |
| `ui/theme.py` | Farben, Schriften, Qt-Stil | ja |
| `ui/widgets.py` | große Zeit, Zeitenliste, Startbefehl-Auswahl | ja |
| `ui/main_window.py` | Hauptfenster 1024×600, Lösch-Rückfrage | ja |
| `app/main.py` | Start, Verdrahtung, 30-fps-Timer, Export im Hintergrund-Thread, Kommandozeile | ja |

Alles außer `ui/` und `main.py` ist ohne Qt und ohne Hardware testbar; die
Zeit wird immer als Parameter übergeben (`time.monotonic_ns()`). Tests: siehe
[Entwicklung](entwicklung.md#3-tests).

## 2. Zustandsautomat

```
            Taste/Buzzer                 Ende Startbefehl
  IDLE ------------------> START_SOUND ---------------------> RUNNING
   ^  ^                       |                                  |
   |  |   Taste/Buzzer        |                                  | Taste/Buzzer
   |  +---- (Abbruch) --------+                                  v
   |                                       ≥ Mindestzeit     FINISHED
   +------- < Mindestzeit (verworfen) ------------------------- (Ruhezustand,
                                                                 wie IDLE)
```

| Zustand | Ereignis | Aktion | Folgezustand |
|---|---|---|---|
| IDLE/FINISHED | press | Startbefehl abspielen, `t_start = t_press + Dauer_WAV + Latenz` | START_SOUND |
| IDLE/FINISHED | press, Startton AUS (E16) | `t_start = t_press` | RUNNING |
| START_SOUND | Zeit erreicht `t_start` (Timer) | – | RUNNING |
| START_SOUND | press vor `t_start` | Ton stoppen, „Lauf abgebrochen“ (E6) | IDLE |
| RUNNING | press | Dauer = `t_press − t_start`, auf ms abgeschnitten | FINISHED / IDLE |
| – | Dauer < Mindestzeit | „Lauf unter 10 s verworfen“, nichts gespeichert | IDLE |
| – | sonst | speichern, bewerten, Feedback-Ton, Lauf markieren (E21) | FINISHED |

- FINISHED ist ein Ruhezustand: Das Ergebnis bleibt sichtbar (Status „ZEIT“
  in der Bewertungsfarbe), bis der nächste Lauf startet.
- START-Button wirkt nur in Ruhe, STOP-Button (bzw. ABBRECHEN) nur während
  eines Laufs. Buzzer und Leertaste schalten um.
- Ein Druck nach `t_start`, bevor der Timer RUNNING gesetzt hat, zählt als
  Stopp (kein Rennen zwischen Timer und Eingabe).

### Entprellung (Buzzer)

Zeitstempel = **erste fallende Flanke**. Danach werden alle Flanken ignoriert,
bis die Leitung **ununterbrochen `rearm_ms` (Standard 500 ms) HIGH** war. Ein
fester Sperrzeitraum (V1.13: 1000 ms) reicht nicht: Bei langem Drücken oder
Flattern würde nach Ablauf ein zweiter Druck erkannt.

Grundlage: Hand-Kurzschluss-Test vom 2026-12-27 (Lücken innerhalb eines
Drucks bis 187 ms). Mit 500 ms werden zwei der zehn Drücke dieses Tests mit
dem vorigen zusammengefasst (Abstand nur 331 bzw. 453 ms HIGH), mit 250 ms
alle zehn erkannt. Für die Zeitmessung unerheblich (zwei Buzzer-Drücke
innerhalb 0,5 s kommen im Lauf nicht vor). Endwert nach Test mit den
Pilztastern (O3). Die Testdaten liegen in `tests/data/`.

## 3. Zeitmessung

- Uhr: `time.monotonic_ns()`, unabhängig von Systemzeit-Änderungen.
- **Stopp-Zeitpunkt** = Zeitstempel im gpiozero-Callback (eigener Thread),
  vor jeder UI-Verarbeitung. Der Druck wird per Qt-Signal an den UI-Thread
  übergeben, der Zeitstempel reist mit.
- **Start-Zeitpunkt** = Druckzeitpunkt + WAV-Dauer + `audio_latency_ms`. Die
  WAV-Dateien enden mit dem letzten Wort (E14). Kein „Wiedergabe-beendet“-
  Ereignis.
- Anzeige: `QTimer` mit 33 ms (~30 Bilder/s). Während eines Laufs wird nur
  die große Zeit und der Fortschrittsbalken aktualisiert, und davon nur die
  **geänderten Ziffern** neu gezeichnet (Ziffern haben feste Zellbreite).
  Das übrige Fenster wird nur bei Ereignissen neu aufgebaut.
- Gemessen am Pi 2B (2026-12-27, Zeit läuft): App 40 % eines Kerns, cage
  12 %, gesamt 86 % Leerlauf, 50–52 °C.
- Anzeigeformat `SS,hh` (Hundertstel abgeschnitten wie im Altsystem), ab
  100 s dreistellig (`SSS,hh`, Schrift wird kleiner).

## 4. Bewertung

Mit Zielzeit `T` (Schieberegler), Band `m` (Standard 3 s), Dauer `d`, Mittelwert
`M` (inkl. aktuellem Lauf und Fehler-Läufen):

| Bedingung | Bewertung | Anzeige | Ton |
|---|---|---|---|
| `d < T − m` | gut | GUT (grün) | `applause.wav` |
| `d > T + m` | schlecht | ZU LANGSAM (rot) | `bad.wav` |
| sonst und `d < M` | besser als Mittel | BESSER ALS MITTEL (schwarz) | `anton.wav` |
| sonst | – | ZIELBEREICH (grau) | keiner |

Grenzen sind streng: genau `T − m` ist nicht „gut“, genau `T + m` nicht
„schlecht“, genau `M` nicht „besser“.

Listenfarbe (Balken links neben der Zeit): grün wenn `d ≤ T`, rot wenn
`d > T`, blau wenn als Fehler markiert. Es gilt die **aktuelle** Zielzeit;
die Zielzeit zum Zeitpunkt des Laufs steht zusätzlich in der CSV-Datei.

**Bestzeit: nur Läufe ohne Fehler-Markierung. Mittelwert: alle Läufe,
inklusive Fehler-Läufe** (E17). Sind alle Läufe als Fehler markiert, zeigt
die Bestzeit „–“. Mittelwert auf ms abgeschnitten.

## 5. Oberfläche

Bildschirm 1024×600, nur Maus (Touch abgeschaltet, E8), optional Tastatur.

```
+--------------------------------------------------------------------+
| BEWERBSGRUPPE RAINBACH | ÜBUNG 13                 [ BEREIT ]        |  Kopf (schwarz)
+-------------------------------------------+------------------------+
| LAUFZEIT                          LAUF 07 | BESTZEIT  MITTEL LÄUFE |
|                                           |  36,64    39,72    7   |
|   36,64        (große Zeit)               +------------------------+
|                                           | LAUF ZEIT | LAUF ZEIT  |
| ▬▬▬▬▬▬▬▬▬ (Fortschritt Startbefehl)       | ▌07 36,64 | ▌06 37,92  |
| [GUT] −3,36 zur Zielzeit · neue Bestzeit  | ▌05 40,31 | ▌04 38,74  |
| +---------------------------------------+ |  ...  (14 Läufe)       |
| |              START                    | | [FEHLER]  [LÖSCHEN]    |
| +---------------------------------------+ |                        |
+-------------------------------------------+------------------------+
| [Wappen Startbefehl 1/9 >] STARTTON [EIN|AUS] | ZIELZEIT 40 s ===o=== | [USB-EXPORT] |
+--------------------------------------------------------------------+
```

- **Statusfeld** oben rechts: BEREIT (grau), ACHTUNG (gelb, Startbefehl
  läuft), LÄUFT (rot), ZEIT (Farbe der Bewertung).
- **Aktionsknopf**: START (schwarz), ABBRECHEN (gelb, während des
  Startbefehls), STOP (rot).
- **Zeitenliste** in zwei Spalten, neuester Lauf oben links, Lesereihenfolge
  links→rechts, dann nach unten. 14 Läufe sichtbar, Mausrad blättert um ganze
  Zeilen (nie halb abgeschnittene Zeilen), dünner Positionsbalken rechts.
  Nach jedem neuen Lauf springt die Liste nach oben.
- **Markierung** (E21): Nach jedem gültigen Lauf ist dieser Lauf markiert,
  damit FEHLER direkt nach dem Lauf ein Klick ist. Solange Läufe vorhanden
  sind, ist immer genau einer markiert. Nach dem Löschen wird der neueste
  verbleibende markiert.
- **Löschen** mit Rückfrage als Einblendung im Fenster (kein eigenes Fenster,
  verträgt sich mit cage). Startet währenddessen ein Lauf, verschwindet sie.
- Während eines Laufs sind Liste-Aktionen, Zielzeit, Startbefehl und Startton
  gesperrt.
- **Hinweisleiste** (gelb, unter dem Kopf): Konfigurationsfehler, fehlende
  Ton-Dateien, Buzzer nicht verfügbar, Speichern fehlgeschlagen.
- Tastatur: Leertaste = Buzzer, Esc schließt die Lösch-Rückfrage. Buttons
  nehmen keinen Tastaturfokus (sonst würde die Leertaste sie auslösen).

### Gestaltung

Hell und kontrastreich für den Einsatz im Freien; flache Flächen, Linien
statt Karten, eckige Formen, keine Verläufe und Schatten (kosten auf dem Pi
2B Rechenzeit). Farbe nur mit Bedeutung:

| Farbe | Wert | Bedeutung |
|---|---|---|
| Hintergrund | `#F3F2EE` | warmes Off-White, weniger Blendung als Reinweiß |
| Schrift | `#111111` | |
| Rot | `#C8102E` | STOP, über Zielzeit, läuft |
| Grün | `#0A7A3C` | unter Zielzeit, gut |
| Blau | `#1B4FC4` | Fehler-Markierung |
| Gelb | `#F2A900` | Startbefehl läuft |

Schrift: **Barlow Semi Condensed** (Zahlen) und **Barlow** (Text), SIL Open
Font License, im Repository unter `assets/fonts/` (am Pi kein apt-Paket
nötig). Ziffern werden in gleich breiten Zellen gezeichnet, damit die laufende
Zeit nicht seitlich springt. Farbwerte in `ui/theme.py`.

Bildschirmfotos aller Zustände ohne Logik: `tools/ui_mockup.py`.

## 6. Konfiguration

TOML-Datei, gelesen mit `tomllib`. Pfad: Kommandozeile `--config`, sonst
Umgebungsvariable `ZEITNEHMUNG_CONFIG`, sonst `/etc/zeitnehmung/config.toml`.
Vorlage mit allen Werten und Kommentaren: [`deploy/config.toml`](../deploy/config.toml).

| Abschnitt | Werte (Standard) |
|---|---|
| `[timing]` | `min_valid_s` (10), `rearm_ms` (500), `audio_latency_ms` (30, O4) |
| `[rating]` | `threshold_default_s` (40), `threshold_min_s` (15), `threshold_max_s` (60), `margin_s` (3) |
| `[gpio]` | `buzzer_bcm` (24) |
| `[audio]` | `device` (`plughw:CARD=Headphones`), `good`, `bad`, `better_than_mean` |
| `[storage]` | `data_dir` (`/data/zeitnehmung`), Kommandozeile `--data-dir` hat Vorrang |
| `[export]` | `helper` (`/usr/local/sbin/zeitnehmung-usb`); Kommandozeile `--export-dir` schreibt stattdessen in einen Ordner (Entwicklung) |
| `[paths]` | `assets_dir` (Standard: `assets/` neben `app/`) |
| `[[start_sounds]]` | je Befehl `name`, `wav`, `icon` |

Fehlerverhalten (die App bleibt immer bedienbar, keine Neustart-Schleife):

- Datei fehlt oder ist kein gültiges TOML → alle Standardwerte, Hinweis.
- Einzelner Wert mit falschem Typ oder unbekannt → Standardwert, Hinweis.
- Zielzeit-Bereich unstimmig oder negative Zeitwerte → Standardwerte des
  Abschnitts, Hinweis.
- Startbefehl-Datei fehlt oder unlesbar → Befehl wird weggelassen, Hinweis.
  Bleibt keiner übrig: Start nur ohne Startton.
- Feedback-Ton fehlt → Hinweis, Rest funktioniert.

Die Zeit startet am Ende der Startbefehl-Datei. Startbefehle werden deshalb
vorab zugeschnitten (E14, `tools/trim_start_sound.py`, Details in
[assets/audio/QUELLEN.md](../assets/audio/QUELLEN.md)). Alle neun
Startbefehle (2 aktuelle, 7 aus V1.13, E18) liegen einheitlich mit 44,1 kHz
vor, damit ein einziger Latenzwert für alle gilt (O4).

## 7. Datenablage

- **Keine Uhrzeit, kein Datum** (E19). Dateien fortlaufend nummeriert:
  `uebung_0001.csv`, `uebung_0002.csv`, … im Datenverzeichnis.
- **Jeder App-Start = neue Übung** (E20): Nummer = höchste vorhandene + 1
  (Lücken stören nicht). Die Datei entsteht erst beim ersten gültigen Lauf.
  Die Anzeige zeigt „Übung N“; Bestzeit und Mittelwert gelten nur für die
  aktuelle Übung.
- Jede Änderung wird sofort angehängt (`flush` + `fsync`, beim Anlegen auch
  das Verzeichnis). Bestehende Zeilen werden nie geändert.
- Kann nicht geschrieben werden (Karte voll, schreibgeschützt): Zeiten
  bleiben im Speicher, Hinweis „Speichern fehlgeschlagen“.

```csv
event,run_id,duration_ms,start_sound,threshold_s
run,1,38127,4.3.038_AID_FLA_Bronze_Silber_Angriffsbefehl_LFLB.wav,40
run,2,41070,none,40
penalty_on,2,,,
penalty_off,2,,,
delete,1,,,
```

| `event` | Bedeutung |
|---|---|
| `run` | gültiger Lauf; `start_sound` = Datei oder `none` (Startton AUS) |
| `penalty_on` / `penalty_off` | Fehler-Markierung gesetzt / entfernt |
| `delete` | Lauf gelöscht |

Lauf-Nummern werden nie wiederverwendet (auch nicht nach dem Löschen). Beim
Einlesen (`results.load_practice`) wird der Zustand aus den Ereignissen
rekonstruiert; unvollständige oder fehlerhafte Zeilen (z. B. abgerissene
letzte Zeile nach Stromausfall) werden übersprungen.

### USB-Export (E22, E23)

Ablauf nach Klick auf USB-EXPORT (nur ohne laufenden Lauf, im
Hintergrund-Thread; Zeitnahme und Buzzer arbeiten weiter):

1. `sudo -n /usr/local/sbin/zeitnehmung-usb mount`: sucht unter
   `/dev/disk/by-id/usb-*` die erste FAT32- oder exFAT-Partition (auch ohne
   Partitionstabelle), hängt sie unter `/run/zeitnehmung-usb` ein, Besitzer
   ist der Benutzer der App (`uid=`/`gid=`), `noexec,nosuid,nodev`. Ein noch
   eingehängter alter Stick wird vorher ausgehängt. Exit 2 = kein Stick.
2. Die App (als `timer`) schreibt einen neuen Ordner
   `zeitnehmung/export_NNN` (`export.py`):
   - `uebersicht.csv`: Übung; Läufe; davon mit Fehler; Bestzeit ohne Fehler;
     Mittelwert (E17).
   - `uebung_NNNN.csv`: Lauf; Zeit (s); Fehler; Startbefehl (Name aus der
     Konfiguration, sonst Dateiname, `ohne Startbefehl` bei Startton AUS);
     Zielzeit. Gelöschte Läufe fehlen. Zeiten auf Hundertstel abgeschnitten
     wie in der Anzeige.
   - `rohdaten/uebung_NNNN.csv`: unveränderte Kopie.
   - Format: `;`, Dezimalkomma, UTF-8 mit BOM, CRLF (Excel).
3. `sudo -n … unmount`: `sync`, `umount`. Erst danach meldet die App
   „… Stick abziehen“. Schlägt das Aushängen fehl: „Stick nicht abziehen“.

Die sudo-Regel (`deploy/sudoers`) erlaubt `timer` genau diese zwei Aufrufe.
Endet der Export während eines Laufs, wird die Meldung nur protokolliert
(die Ergebniszeile des Laufs hat Vorrang).

## 8. Ton

- Wiedergabe als Kindprozess `aplay -q -D <device> <datei>` (am Mac `afplay`).
  Dasselbe Werkzeug wie bei der Latenzmessung in Phase 1, daher gelten die
  dort gemessenen Werte (O4). Die UI blockiert nie.
- Neuer Lauf beendet einen noch laufenden Feedback-Ton; Abbruch beendet den
  Startbefehl. Beendete Prozesse werden im Leerlauf eingesammelt (keine
  Zombie-Prozesse).
- Die WAV-Dauer wird beim Start mit dem Python-Modul `wave` ermittelt.

## 9. Verzeichnisstruktur

```
app/
  main.py                      Start, Verdrahtung, Kommandozeile
  zeitnehmung/
    config.py  debounce.py  rating.py  results.py  run_controller.py
    session.py  sound.py  gpio_input.py
    ui/  theme.py  view_model.py  widgets.py  main_window.py
assets/
  audio/  audio/original/  fonts/  img/
deploy/
  install.sh                   Installation/Update auf dem Pi (Abschnitt 11)
  config.toml                  Konfigurationsvorlage -> /etc/zeitnehmung/
  zeitnehmung.service          Kiosk-Dienst (beim Booten aktiv)
  zeitnehmung-usb              Root-Helfer für den USB-Stick -> /usr/local/sbin/
  sudoers                      sudo-Regel für den Helfer -> /etc/sudoers.d/zeitnehmung
  zeitnehmung-dev@.service     Test-Unit (startet aus ~/zeitnehmung, nicht beim Booten)
  run-dev.sh                   Start-Skript der Test-Unit (protokolliert Umgebung)
tests/                         pytest, Testdaten in tests/data/
tools/
  trim_start_sound.py  ui_mockup.py  pi_env_check.py
```


## 10. Laufzeitumgebung

| Komponente | Wahl | Stand am Koffer (2026-12-27) |
|---|---|---|
| Betriebssystem | Raspberry Pi OS Lite 32-bit | Raspbian 13 trixie, Kernel 6.18 |
| Python | System-Python aus apt (kein venv) | 3.13.5 |
| GUI | PyQt5 aus apt (`python3-pyqt5`) | PyQt 5.15.11, Qt 5.15.15 |
| Anzeige | `cage` (Wayland-Kiosk), Fallback Qt `eglfs` | cage funktioniert |
| GPIO | `gpiozero` + `lgpio` aus apt | OK |
| Ton | `aplay` (alsa-utils) | OK |
| Start | systemd, `zeitnehmung.service` | gebaut, Test am Koffer offen |

## 11. Kiosk-Betrieb (E23)

| Was | Wo |
|---|---|
| App (nur lesbar) | `/opt/zeitnehmung/app`, `/opt/zeitnehmung/assets`, Version in `/opt/zeitnehmung/VERSION`; Vorversion `/opt/zeitnehmung.old` |
| Konfiguration | `/etc/zeitnehmung/config.toml` (`ZEITNEHMUNG_CONFIG` im Dienst) |
| Zeiten | `/data/zeitnehmung/uebung_NNNN.csv` (gehört `timer`) |
| Benutzer | `timer`: normaler Benutzer ohne Login-Shell und Passwort; Gruppen `gpio audio video input render` |
| Dienst | `zeitnehmung.service`: `User=timer`, `PAMName=login`, `TTYPath=/dev/tty1`, `cage -s -- python3 /opt/zeitnehmung/app/main.py --kiosk` |

Dienst-Details:

- `Conflicts=getty@tty1.service`; `install.sh` schaltet `getty@tty1` ab. Die
  Konsolen tty2–tty6 bleiben (Strg+Alt+F2, cage `-s` erlaubt den Wechsel).
- `After=systemd-user-sessions.service`: vorher verweigert PAM
  (`/run/nologin`) die Sitzung.
- `Restart=always`, `RestartSec=2`, `StartLimitIntervalSec=0`: startet nach
  jedem Absturz neu und gibt nie auf. Ein Neustart beginnt eine neue Übung
  (E20).
- `PYTHONDONTWRITEBYTECODE=1`: kein `__pycache__` zur Laufzeit; `install.sh`
  übersetzt die Module vorab (später ist das Dateisystem schreibgeschützt).
- `timer` ist bewusst **kein** Systembenutzer (UID ≥ 1000) wie das Konto, mit
  dem der Test in Phase 2 lief. [Vermutung] Bei Systembenutzern könnte logind
  der Sitzung keinen Sitz (`seat0`) zuordnen; nicht geprüft.

Erster Start der Test-Unit in Phase 2 (Dienst sofort „Deactivated
successfully“, ohne PAM-Sitzung im Log): Ursache nicht geklärt. [Vermutung]
systemd lief noch mit einer älteren Fassung der Unit-Datei; nach erneutem
Kopieren und `daemon-reload` lief sie. `install.sh` führt `daemon-reload`
immer aus, und `Restart=always` würde ein sofortiges Ende abfangen.
