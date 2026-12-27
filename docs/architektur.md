# Architektur der neuen Timer-App **[geplant]**

Dieses Dokument beschreibt den Soll-Entwurf für Phase 2. Es wird bei der
Umsetzung aktualisiert. Entscheidungen und ihre Begründung stehen in
[entscheidungen.md](entscheidungen.md).

## 1. Überblick

```
 Buzzer (BCM 24) --gpiozero--> InputSource --+
 Start/Stop-Buttons, Leertaste --> (Qt) -----+--> RunController --> ResultStore --> CSV (/data)
                                             |   (Zustandsautomat)       |
                                SoundPlayer <-+                          v
                                (ALSA, vorgeladene WAVs)           UI (PyQt5, Vollbild)
```

| Modul | Aufgabe | Abhängig von Qt? |
|---|---|---|
| `config` | `config.toml` laden und prüfen | nein |
| `clock` | monotone Zeit (`time.monotonic_ns`) | nein |
| `run_controller` | Zustandsautomat, Bewertung | nein |
| `results` | Zeitenliste, Best/Mittel, Fehler, Löschen, CSV-Persistenz | nein |
| `gpio_input` | Buzzer über gpiozero, Mock am Mac | nein |
| `sound` | Töne abspielen, WAV-Dauer ermitteln | nein |
| `ui` | Hauptfenster, Anzeige, Maus-/Tastatureingaben | ja |
| `main` | Verdrahtung, Start | ja |

Die Logik (`run_controller`, `results`) ist ohne Qt und ohne Hardware
testbar. Eingaben kommen als Ereignisse mit Zeitstempel an.

## 2. Zustandsautomat

```
            Taste/Buzzer                 Ende Startbefehl
  IDLE ------------------> START_SOUND ---------------------> RUNNING
   ^                          |                                  |
   |     Taste/Buzzer         |                                  | Taste/Buzzer
   +------- (Abbruch) --------+                                  v
   |                                                          FINISHED
   +---------------- Ergebnis gespeichert, Ton gespielt ---------+
```

| Zustand | Ereignis | Aktion | Folgezustand |
|---|---|---|---|
| IDLE | press | Startbefehl abspielen, `t_start = t_press + Dauer_WAV + Latenz` | START_SOUND |
| IDLE | press, Startton AUS (E16) | `t_start = t_press` | RUNNING |
| START_SOUND | Zeit erreicht `t_start` | – | RUNNING |
| START_SOUND | press | Ton stoppen, Lauf verwerfen | IDLE |
| RUNNING | press | `t_stop = t_press`, Dauer berechnen | FINISHED |
| FINISHED | Dauer < Mindestzeit | verwerfen | IDLE |
| FINISHED | sonst | speichern, bewerten, Feedback-Ton | IDLE |

- Start-Button wirkt nur in IDLE, Stop-Button nur in START_SOUND/RUNNING.
  Buzzer und Leertaste schalten um (wie im Altsystem).
- Entprellung (Buzzer): **Zeitstempel = erste fallende Flanke** (Kontakt
  berührt zum ersten Mal, maximale Genauigkeit). Danach werden alle Flanken
  ignoriert, bis die Leitung **ununterbrochen `rearm_ms` (Standard 500 ms)
  HIGH** war. Ein fester Sperrzeitraum (V1.13: 1000 ms) reicht nicht: Bei
  langem Drücken oder Flattern würde nach Ablauf ein zweiter Druck erkannt und
  z. B. der Lauf während des Startbefehls abgebrochen. Grundlage: Test vom
  2026-12-27 (Lücken innerhalb eines Drucks bis 187 ms, Abstand zwischen
  Drücken ≥ 330 ms); Wert nach Test mit echten Tastern prüfen (O3).

## 3. Zeitmessung

- Uhr: `time.monotonic_ns()`. Unabhängig von Systemzeit-Änderungen (NTP).
- **Stopp-Zeitpunkt** = Zeitstempel des GPIO-Ereignisses, genommen im
  gpiozero-Callback, nicht beim Zeichnen der UI.
- **Start-Zeitpunkt** = Druckzeitpunkt + WAV-Dauer + gemessene
  Ausgabelatenz (aus Phase 1, `audio_test.py`). Die WAV-Dateien enden genau
  mit dem letzten Wort des Befehls (zugeschnitten). Nicht vom
  „Wiedergabe-beendet“-Ereignis abhängig (das war im Altsystem ungenau).
- Anzeige: Aktualisierung ~30 Bilder/s per `QTimer`; die angezeigte Zeit wird
  bei jedem Bild aus den Zeitstempeln berechnet. Die gemessene Zeit hängt
  nicht von der Bildrate ab. Kein Dauerschleifen-Thread (Altsystem: 100 %
  CPU auf einem Kern).
- Anzeigeformat `SS,hh` (Hundertstel, abgeschnitten wie im Altsystem).

## 4. Bewertung

Mit Zielzeit `T` (Schieberegler), Band `m` (Standard 3 s), Dauer `d`, Mittelwert
`M` (inkl. aktuellem Lauf und Fehler-Läufen):

| Bedingung | Bewertung | Ton |
|---|---|---|
| `d < T − m` | gut | `applause.wav` |
| `d > T + m` | schlecht | `bad.wav` |
| sonst und `d < M` | besser als Mittel | `anton.wav` |
| sonst | – | keiner |

Listenfarbe: grün wenn `d ≤ T`, rot wenn `d > T`, blau wenn als Fehler
markiert. **Bestzeit: nur Läufe ohne Fehler-Markierung. Mittelwert: alle
Läufe, inklusive Fehler-Läufe** (E17, wie V1.13). Sind alle Läufe als Fehler
markiert, zeigt die Bestzeit „–“; der Mittelwert wird normal angezeigt.

## 5. Konfiguration

Datei im TOML-Format (Python `tomllib`, ab Python 3.11 eingebaut). Pfad über
Umgebungsvariable `ZEITNEHMUNG_CONFIG`, Standard
`/etc/zeitnehmung/config.toml`. Entwurf:

```toml
[timing]
min_valid_s = 10          # shorter runs are discarded
rearm_ms = 500            # buzzer re-armed after the line was HIGH this long
audio_latency_ms = 0      # measured with phase1/audio_test.py

[rating]
threshold_default_s = 40
threshold_min_s = 15
threshold_max_s = 60
margin_s = 3

[gpio]
buzzer_bcm = 24

[audio]
device = "plughw:CARD=Headphones"
good = "applause.wav"
bad = "bad.wav"
better_than_mean = "anton.wav"

[storage]
data_dir = "/data/zeitnehmung"

[[start_sounds]]
name = "Angriffsbefehl LFLB (Bronze/Silber)"
wav = "4.3.038_AID_FLA_Bronze_Silber_Angriffsbefehl_LFLB.wav"
icon = "OOE_klein.png"

[[start_sounds]]
name = "Staffel Start Aktiv (synchron)"
wav = "4.3.038_AID_FLA_Bronze_Silber_Start_Aktiv_Staffel_synchron.wav"
icon = "OOE_Staffel.png"

# Further start sounds from V1.13 (E18: all are kept). Trim before use, see
# assets/audio/QUELLEN.md. Angriffsbefehl_ooe_19.wav is omitted (= LFLB).
[[start_sounds]]
name = "BBL Niedermayr 2018"
wav = "Angriffsbefehl_Loeschangriff_BBL_Niedermayr_2018_v02.wav"
icon = "OOE_klein.png"

[[start_sounds]]
name = "OÖ"
wav = "Angriffsbefehl-OOE.wav"
icon = "OOE_small_alt.png"

[[start_sounds]]
name = "LUX"
wav = "2016_Angriffsbefehl_LUX.wav"
icon = "LUX.png"

[[start_sounds]]
name = "WKC"
wav = "Angriffsbefehl-WKC.wav"
icon = "NOE.png"

[[start_sounds]]
name = "Lasberg 2016"
wav = "Angriff_Lasberg.wav"
icon = "Lasberg.png"

[[start_sounds]]
name = "Lasberg 2017"
wav = "lakup-2017.wav"
icon = "Lasberg.png"

[[start_sounds]]
name = "Staffellauf 2012"
wav = "Staffellauf_Start_Aktiv_2012.wav"
icon = "OOE_Staffel.png"
```

Die Zeit startet am Ende der Datei. Startbefehle werden deshalb vorab so
zugeschnitten, dass die Datei endet, sobald der Befehl vollständig gesagt ist
(Entscheidung E14, Werkzeug `tools/trim_start_sound.py`, Details in
[assets/audio/QUELLEN.md](../assets/audio/QUELLEN.md)). Die App prüft beim
Start, dass jede Startbefehl-Datei lesbar ist, und zeigt sonst einen Hinweis.

Fehlerhafte Konfiguration: App startet mit Standardwerten und zeigt einen
Hinweis, statt in einer Neustart-Schleife zu hängen.

## 6. Datenablage

- **Keine Uhrzeit, kein Datum** (E19). Dateien sind fortlaufend nummeriert:
  `/data/zeitnehmung/uebung_0001.csv`, `uebung_0002.csv`, …
- **Jeder App-Start = neue Übung** (E20): Die Nummer N ist die höchste
  vorhandene Nummer + 1. Die Datei wird erst beim ersten gültigen Lauf
  angelegt (keine leeren Dateien, keine Lücken). Ein Neustart mitten in der
  Übung (Absturz, Stromausfall) beginnt eine neue Übung; die bisherigen Zeiten
  bleiben in der vorigen Datei erhalten. Kein Button „Neue Übung“.
- Die Anzeige zeigt „Übung N“. Bestzeit und Mittelwert beziehen sich nur auf
  die aktuelle Übung.
- Export einmal pro Saison: alle `uebung_*.csv` auf den USB-Stick. Bei
  ~50 Läufen pro Übung sind die Dateien wenige kB groß; Platz ist auch über
  viele Saisonen kein Thema.
- Die Zeitmessung selbst nutzt die monotone Uhr und braucht keine Uhrzeit.
- Jede Änderung wird sofort geschrieben (`flush` + `fsync`).
- Neue Zeit: Zeile anhängen. Fehler-Markierung / Löschen: als eigene Zeile
  protokolliert (Ereignisprotokoll), damit nie bestehende Daten überschrieben
  werden. Bei der Anzeige wird der Zustand der Übung aus dem Protokoll
  rekonstruiert.

```csv
event,run_id,duration_ms,start_sound,threshold_s
run,1,38127,4.3.038_AID_FLA_Bronze_Silber_Angriffsbefehl_LFLB.wav,40
run,2,41070,4.3.038_AID_FLA_Bronze_Silber_Angriffsbefehl_LFLB.wav,40
penalty_on,2,,,
delete,1,,,
```

Bei Startton AUS steht in `start_sound` der Wert `none`.

## 7. Geplante Verzeichnisstruktur

```
app/
  main.py
  zeitnehmung/
    config.py  clock.py  run_controller.py  results.py
    gpio_input.py  sound.py  ui.py
assets/
  audio/   audio/original/   img/
tools/
  trim_start_sound.py
deploy/
  install.sh  zeitnehmung.service  99-ignore-touchscreen.rules  config.toml
tests/
  test_run_controller.py  test_results.py  test_config.py
```

## 8. Laufzeitumgebung

| Komponente | Wahl |
|---|---|
| Betriebssystem | Raspberry Pi OS Lite 32-bit |
| Python | System-Python aus apt (kein venv auf dem Pi) |
| GUI | PyQt5 aus apt (`python3-pyqt5`) |
| Anzeige | `cage` (Wayland-Kiosk), Fallback Qt `eglfs` |
| GPIO | `gpiozero` + `lgpio` aus apt |
| Ton | ALSA, WAVs beim Start vorgeladen |
| Start | systemd, `Restart=always` |
