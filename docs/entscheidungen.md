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
| E12 | 2026-12-26 | GitHub-Repository (öffentlich seit 2026-12-28, siehe E24), Doku deutsch, Code englisch | Übergabe an die Gruppe |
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
| E24 | 2026-12-27, geändert 2026-12-28 | **Repository `github.com/SkyT01/bewerbstimer`, öffentlich**, mit Startbefehlen und Wappen. Zuerst privat (Zugang des Pi per Deploy-Key), seit 2026-12-28 öffentlich. Der Pi klont per HTTPS ohne Schlüssel. Code und Doku stehen unter MIT-Lizenz (`LICENSE`), die Assets nicht. Commits mit `stefanroebl@gmail.com`. | Assets stammen aus öffentlich zugänglichen Quellen und dürfen privat genutzt werden (siehe Rechte im README); ohne Deploy-Key entfällt die Schlüsselverwaltung pro SD-Karte |
| E25 | 2026-12-27 | **Übergabe = nur der Koffer, so wie er ist** (mit Übergabe-Faltblatt). Keine SD-Karten, Images oder Backups. Aktuelles System und Archiv des Java-Altsystems (alle Versionen V1.1–V1.13, Paketliste, Konfiguration in `legacy/`) liegen im Repository; Images des neuen Systems auf dem OneDrive der Feuerwehr Rainbach (O11). Das Image des Altsystems wird nicht aufbewahrt. | Alles Nötige ist im Repository reproduzierbar; nichts muss physisch mitgegeben und gepflegt werden |

## Offene Punkte

| Nr. | Frage | Wer | Wann |
|---|---|---|---|
| O3 | Prellverhalten der echten Buzzer messen (`phase1/buzzer_test.py`); Test vom 2026-12-27 nur mit Hand-Kurzschluss an der Seitenplatte. Vorgeschlagene Entprellung siehe [Architektur](architektur.md#2-zustandsautomat). | Technik | sobald Buzzer verfügbar |
| O10 | Weitere Admins der Gruppe für das Repository `SkyT01/bewerbstimer` (E24). | Gruppe | vor Übergabe |

Außerdem offen: Wartungskonsole Strg+Alt+F2 (B11 in
[Test Phase 3](test-koffer-phase3.md)).

## Erledigte Punkte

| Nr. | Frage und Ergebnis |
|---|---|
| O1 | „Startton AUS“ übernehmen? Ja, siehe E16. |
| O2 | Mittelwert mit oder ohne Fehler-Läufe? **Mit**, siehe E17. |
| O4 | Ausgabelatenz für die Startzeit-Berechnung: **`audio_latency_ms = 30`** (2026-12-27). Messung mit `phase1/audio_test.py` (alle Dateien 44,1 kHz): Mehrzeit je Datei 41–156 ms, innerhalb einer Datei stabil. Die Unterschiede erklärt die Wiedergabe in 125-ms-Blöcken (ALSA-Periode, `period_size` 5512 Frames, mit `aplay -v` bestätigt): `aplay` füllt den letzten Block mit Stille. Abzüglich dieser Auffüllung bleiben 31,5 ms ± 8 ms (Prozessstart + Puffer). Optional: akustisch nachmessen beim Praxistest. |
| O5 | Touch-Controller: `0eef:0005` „BYZHYYZHY By ZH851“, per udev-Regel ignoriert, am Koffer geprüft (2026-12-27). |
| O6 | Panel meldet 1024x600 nicht selbst (kein Hotplug/EDID), gelöst mit `video=HDMI-A-1:1024x600M@60D` (2026-12-27). |
| O7 | Start von V1.13 im Betrieb: über ein **Skript am Desktop** (Angabe Besitzer 2026-12-27). |
| O8 | Hardware dokumentiert (2026-12-27, Fotos, Schema, Verdrahtungsplan in [Hardware](hardware.md)): Lautsprecher Anker analog (Micro-USB = Audio und Laden), Powerbank + Micro-USB-Ladegerät, 2 Hirschmann-Buchsen parallel, Kontakt 1 + 2. Masse: einer der GND-Pins. Welcher der Kontakte 1/2 das Signal ist, ist für einen einfachen Taster egal. |
| O9 | Welche alten Startbefehle? Alle, siehe E18. |
| O11 | Ablageort für SD-Images: **OneDrive der Feuerwehr Rainbach** (Angabe Besitzer 2026-12-27). |
| O12 | Uhrzeit benötigt? Nein, siehe E19. |
| O13 | Schnittpunkte der neuen Startbefehle: enden genau mit dem letzten Wort (am Koffer geprüft, 2026-12-27). |
| O14 | Staffel-Startbefehl als Original-WAV? **Nein**, es bleibt die aus MP3 umgewandelte Datei (2026-12-27). |
| O15 | Targus-Bluetooth-Stick: entfernt, siehe E15. |
| O16 | Was passiert nach einem Neustart? Neue Übung, siehe E20. |
| O17 | WLAN war nach längerer Ruhe weg. Maßnahme `wifi.powersave = 2` (Installation, Abschnitt 3); Verbindung hält seither (Angabe Besitzer 2026-12-27). |
| O18 | App warnt, wenn `/data` fehlt oder nur im Arbeitsspeicher liegt (gelber Balken „Datenpartition fehlt“ bzw. „… nur im Arbeitsspeicher“), am Koffer getestet (2026-12-27). |
| O19 | `raspi-config` legte auch über `/data` ein RAM-Overlay (`recurse=1`). Gelöst mit `overlayroot=tmpfs:recurse=0`, Ein/Aus nur mit `deploy/overlay.sh`. Stromausfall-Test bestanden (2026-12-27). |
