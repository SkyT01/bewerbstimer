# Entscheidungen & offene Punkte

## Entscheidungen

| Nr. | Datum | Entscheidung | Begründung |
|---|---|---|---|
| E1 | 2026-12-26 | Raspberry Pi 2B bleibt, Pi 3B+ als Ersatz | Funktioniert; 3B+ ist mechanisch und elektrisch kompatibel |
| E2 | 2026-12-26 | Raspberry Pi OS Lite 32-bit | Pi 2B ist ARMv7; ohne Desktop schneller und schlanker |
| E3 | 2026-12-26 | Python 3 + PyQt5 aus apt | Wartbar ohne Kompilieren; PyQt5 auf dem Pi am längsten erprobt; pip hat keine ARMv7-Wheels |
| E4 | 2026-12-26 | gpiozero (lgpio), BCM-Nummern | Standardbibliothek, Mock für Entwicklung am Mac |
| E5 | 2026-12-26 | Kiosk mit cage, Fallback Qt eglfs | Nur die App sichtbar, kein Desktop |
| E6 | 2026-12-26 | Buzzer/Stop während des Startbefehls **bricht den Lauf ab** | Eindeutiges Verhalten; Altsystem war undefiniert |
| E7 | 2026-12-26 | Standardwerte wie V1.13: Band ±3 s, Mindestzeit 10 s, Zielzeit 40 s (15–60 s) | Bewährt; in `config.toml` änderbar |
| E8 | 2026-12-26 | Touch auf Systemebene deaktiviert, nur Maus | Touch löste Geisterklicks aus |
| E9 | 2026-12-26 | Wegfall: Gruppen, GEMEINDE-Modus, GoPro, Node-Version | Nicht mehr genutzt |
| E10 | 2026-12-26 | Zeiten als CSV-Ereignisprotokoll mit fsync, Read-only-Root | Kein Datenverlust, Ausschalten jederzeit sicher |
| E11 | 2026-12-26 | Keine Übertaktung im neuen System | Stabilität vor Leistung |
| E12 | 2026-12-26 | Privates GitHub-Repository (siehe E24), Doku deutsch, Code englisch | Assets von Dritten; Übergabe an die Gruppe |
| E13 | 2026-12-26 | Standard-Startbefehle: `4.3.038_AID_FLA_Bronze_Silber_Angriffsbefehl_LFLB` und `…_Start_Aktiv_Staffel_synchron` (in `assets/audio/`) | Neueste Fassungen; LFLB ist tonidentisch mit V1.13-Befehl #1 |
| E14 | 2026-12-27 | Zeit startet, **sobald der Befehl vollständig gesagt ist**. Umsetzung: Startbefehl-Dateien werden nach dem letzten Wort abgeschnitten (`tools/trim_start_sound.py`), die App startet die Zeit am Dateiende. | Wie im Altsystem (Dateien von Hand zugeschnitten); ein einziger, einfacher Mechanismus |
| E15 | 2026-12-27 | Targus-Bluetooth-Stick **entfernt**, Bluetooth wird nicht genutzt | Keine Funktion; Bluetooth-Ton wäre für die Zeitnahme zu ungenau; gibt einen USB-Port für die Tastatur frei |
| E16 | 2026-12-27 | Funktion **„Startton AUS“** bleibt: Zeit startet sofort beim Drücken, ohne Startbefehl | Wird von der Gruppe benötigt (wie V1.13) |
| E17 | 2026-12-27 | **Mittelwert über alle Läufe, inklusive Fehler-Läufe** (wie V1.13). Bestzeit weiterhin nur ohne Fehler-Läufe. | Die Fehleranzahl wird nicht notiert, die Laufzeit eines Fehler-Laufs soll daher in den Mittelwert eingehen. (Korrigiert am selben Tag; zuerst „ohne“ entschieden.) |
| E18 | 2026-12-27 | **Alle** Startbefehle aus V1.13 werden zusätzlich zu den neuen übernommen | Wunsch der Gruppe; `Angriffsbefehl_ooe_19.wav` entfällt als Duplikat von LFLB |
| E19 | 2026-12-27 | **Keine Uhrzeit/Datum** in den gespeicherten Zeiten; Dateien fortlaufend nummeriert | Nicht benötigt; Pi hat keine Echtzeituhr, ohne Netz wäre das Datum falsch |
| E20 | 2026-12-27 | **Übungsnummer**: jeder App-Start beginnt eine neue Übung („Übung 1“, „Übung 2“, …, Datei `uebung_000N.csv`); Nummer erst beim ersten gültigen Lauf; **kein** Button „Neue Übung“; ~~Export einmal pro Saison~~ (kein Export, E22) | Wunsch der Gruppe; Neustart mitten in der Übung = neue Übung ist in Ordnung |
| E21 | 2026-12-27 | **Der letzte Lauf ist nach jedem gültigen Lauf automatisch markiert**; solange Läufe vorhanden sind, ist immer genau einer markiert (kein Abwählen). Nach dem Löschen wird der neueste verbleibende Lauf markiert. E17 bleibt unverändert (Bestzeit ohne Fehler-Läufe, Mittelwert mit allen). | Fehler werden fast immer direkt nach dem Lauf eingetragen: ein Klick auf FEHLER genügt. Nachträglich wird praktisch nur eine Fehler-Markierung entfernt. |
| E22 | 2026-12-27 | **Kein USB-Export** in der App (am 2026-12-27 kurz gebaut und wieder entfernt). Die Zeiten bleiben als CSV auf der SD-Karte; bei Bedarf holt die Technik sie per SSH (`scp`, siehe Wartung). | In 15 Jahren Übungsbetrieb wurden die Zeiten nie exportiert; der Knopf rechtfertigt keinen Platz in der Fußleiste |
| E23 | 2026-12-27 | **Kiosk-Betrieb**: eigener Benutzer `timer` (normaler Benutzer ohne Login-Shell und Passwort), App in `/opt/zeitnehmung`, Daten in `/data/zeitnehmung`, Dienst `zeitnehmung.service` mit `Restart=always`. | App-Dateien für den Kiosk-Benutzer nur lesbar; Neustart nach Absturz ohne Eingriff |
| E24 | 2026-12-27 | **Repository `github.com/SkyT01/bewerbstimer`, privat**, mit Startbefehlen und Wappen. Am 2026-12-27 kurz öffentlich, danach auf privat gestellt. Der Pi liest mit einem Deploy-Key (SSH, nur Lesen, nur dieses Repository). Code und Doku stehen unter MIT-Lizenz (`LICENSE`), die Assets nicht. Commits mit `stefanroebl@gmail.com`. | Assets von Dritten dürfen nicht öffentlich weitergegeben werden (siehe Rechte im README); Deploy-Key hängt nicht am persönlichen Konto |

## Offene Punkte

| Nr. | Frage | Wer | Wann |
|---|---|---|---|
| O1 | ~~„Startton AUS“ übernehmen?~~ Erledigt: ja, siehe E16. | – | – |
| O2 | ~~Mittelwert mit oder ohne Fehler-Läufe?~~ Erledigt: **mit**, siehe E17. | – | – |
| O3 | Prellverhalten der echten Pilztaster messen (`buzzer_test.py`); Test vom 2026-12-27 nur mit Hand-Kurzschluss am Kofferport. Vorgeschlagene Entprellung siehe [Architektur](architektur.md#2-zustandsautomat). | Technik | sobald Taster verfügbar |
| O4 | Ausgabelatenz für die Startzeit-Berechnung. **Stand 2026-12-27: `audio_latency_ms = 30`.** Zweite Messung mit `phase1/audio_test.py` (alle Dateien 44,1 kHz): Mehrzeit je Datei 41–156 ms, innerhalb einer Datei stabil. Die Unterschiede erklärt die Wiedergabe in 125-ms-Blöcken (ALSA-Periode): `aplay` füllt den letzten Block mit Stille und endet erst danach. Abzüglich dieser Auffüllung bleiben bei allen Dateien 31,5 ms ± 8 ms (Prozessstart + Puffer). Die App nutzt das Prozessende nicht, daher gilt der Grundwert. Auch die Phase-1-Werte (LFLB 118 ms) waren größtenteils Auffüllung. Periode mit `aplay -v` bestätigt (2026-12-27): `period_size` 5512 Frames = 124,988 ms, `buffer_size` 22050 (500 ms). Offen nur noch: optional akustisch nachmessen (Phase 5). | Technik | Phase 5 |
| O5 | ~~Touch-Controller~~ Erledigt: `0eef:0005` „BYZHYYZHY By ZH851“, udev-Regel installiert, `LIBINPUT_IGNORE_DEVICE=1` gesetzt (2026-12-27). Funktionstest mit der App unter cage bestanden: Berührung ohne Wirkung (2026-12-27). | – | – |
| O6 | ~~Panel meldet 1024x600 selbst?~~ Erledigt: nein (kein Hotplug/EDID), gelöst mit `video=HDMI-A-1:1024x600M@60D`, Bild am Panel geprüft (2026-12-27) | – | – |
| O7 | Wie wurde V1.13 im Betrieb gestartet? Autostart startet die Node-Version, nicht Java. | Gruppe | Phase 1 |
| O8 | Erledigt 2026-12-27 (Fotos, Schema, Verdrahtungsplan in hardware.md): Lautsprecher Anker analog (Micro-USB = Audio und Laden), Powerbank + Micro-USB-Ladegerät, 2 Hirschmann-Buchsen parallel, Kontakt 1+2. Masse: einer der GND-Pins (welcher unbekannt, egal). Offen nur: welcher der Kontakte 1/2 Signal ist (für einfachen Taster egal) | Technik | Phase 1 |
| O9 | ~~Welche alten Startbefehle?~~ Erledigt: alle, siehe E18. | – | – |
| O10 | ~~GitHub-Konto~~ Repository `SkyT01/bewerbstimer` (E24). Offen: weitere Admins der Gruppe | Gruppe | vor Übergabe |
| O11 | Ablageort für SD-Images (Cloud-Ordner der Gruppe?) | Gruppe | vor Übergabe |
| O12 | ~~Uhrzeit benötigt?~~ Erledigt: nein, siehe E19. | – | – |
| O13 | ~~Schnittpunkte der neuen Startbefehle anhören~~ Erledigt: enden genau mit dem letzten Wort (am Koffer geprüft, 2026-12-27). | – | – |
| O14 | Gibt es den Staffel-Startbefehl als Original-WAV? (derzeit aus MP3 umgewandelt) | Gruppe | vor Phase 2 |
| O15 | ~~Targus-Bluetooth-Stick: wofür?~~ Erledigt, siehe E15. | – | – |
| O16 | ~~Was passiert nach einem Neustart?~~ Erledigt: neue Übung, siehe E20. | – | – |
| O17 | WLAN war am 2026-12-27 nach längerer Ruhe weg (`bwgtime.local` nicht auflösbar), nach Neustart wieder da. Vermutung: Energiesparen des Edimax-Sticks (RTL8188CUS). Maßnahme: `wifi.powersave = 2` (Installation, Abschnitt 3). Prüfen, ob die Verbindung über mehrere Stunden Ruhe hält. | Technik | Phase 4 |
| O18 | App soll warnen, wenn `/data` nicht eingehängt ist (Datenpartition fehlt oder defekt, `nofail` in `/etc/fstab`): dann landen die Zeiten im Overlay (RAM) und sind nach dem Ausschalten weg. **Erledigt 2026-12-27** (`storage.mount_point`, gelber Balken „Datenpartition fehlt“); am Koffer getestet: Balken erscheint bei ausgehängtem `/data` und verschwindet nach dem Einhängen. Erweitert nach dem Overlay-Test: warnt auch, wenn `/data` ein Overlay oder tmpfs ist („Datenpartition nur im Arbeitsspeicher“), siehe O19. | Entwicklung | Phase 4 |
| O19 | Overlay (`raspi-config`, overlayroot) legte am 2026-12-27 auch über `/data` ein RAM-Overlay (Standard `recurse=1`): Zeiten wären nach dem Ausschalten weg. Lösung: `overlayroot=tmpfs:recurse=0` in `cmdline.txt`, dann `/data` direkt ext4 rw. Behoben, geprüft (`/data` = `/dev/mmcblk0p3` ext4 rw). Ein- und Ausschalten nur noch mit `deploy/overlay.sh`. Stromausfall-Test am 2026-12-27 bestanden. Erledigt. | Technik | Phase 4 |
