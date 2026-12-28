# Altsystem (Java) – Archiv

Archiv der alten Zeitnehmung, wie sie von 2016 bis 2026 im Koffer lief.
Quelle: SD-Karten-Backup vom 2026-12-26. Das vollständige SD-Karten-Image
wird **nicht** aufbewahrt; dieser Ordner ist der einzige Rest des
Altsystems. Funktionsbeschreibung: [docs/altsystem.md](../docs/altsystem.md).

| Ordner/Datei | Inhalt |
|---|---|
| `java/` | Alle Java-Versionen V1.1 bis V1.13 und die Variante GEMEINDE, unverändert aus `/home/pi/pywork/JAVA/` (Quellen, kompilierte Klassen, Töne, Bilder, alte Zeiten als CSV) |
| `Desktop/start_JAVA.sh` | Start im Betrieb per Doppelklick am Desktop (O7), aus `/home/pi/Desktop/` |
| `Desktop/keyboard.sh` | Bildschirmtastatur (`matchbox-keyboard`) |
| `system/` | System, Pakete und Konfiguration, siehe [system/README.md](system/README.md) |

## Versionen

Datum = letzte Änderung von `MyTimer.java`. Betrieben wurde zuletzt
**V1.13** (laut `start_JAVA.sh`).

| Ordner | Datum | Besonderheiten |
|---|---|---|
| `Timer_V1.1` | 2016-05-04 | erste Version: Swing-Oberfläche, Pi4J, GoPro-Steuerung, Zeiten als CSV, Töne noch direkt im Programmordner |
| `Timer_V1.2` | 2016-05-11 | Startbild (`Splash*.java`) |
| `Timer_V1.3` | 2016-06-10 | |
| `Timer_V1.4_BACKUP` | 2016-07-19 | Sicherung vor V1.4 |
| `Timer_V1.4` | 2017-01-21 | |
| `Timer_V1.5` | 2017-02-04 | Töne im Ordner `audio/`, Feedback-Töne (`Constant.java`) |
| `Timer_V1.6` | 2017-03-03 | |
| `Timer_V1.7` | 2017-03-10 | Video `vid/cantina.mp4` |
| `Timer_V1.8` | 2017-03-23 | `ListObject.java` |
| `Timer_V1.9` | 2017-03-25 | `TimeObject.java` (Zeit mit Fehler-Markierung) |
| `Timer_V1.10_KUPPELCUP` | 2017-03-25 | Variante, laut Name für den Kuppelcup 2017 |
| `Timer_V1.11` | 2017-04-11 | |
| `Timer_V1.12_Kuppelcup18` | 2018-03-24 | Variante, laut Name für den Kuppelcup 2018; Startbefehl OÖ 2019 nachgerüstet |
| `Timer_V1.13` | 2020-01-11 | **zuletzt im Betrieb**; gegenüber V1.12 zusätzlich Startbefehle BBL Niedermayr 2018 und Staffellauf 2012 |
| `GEMEINDE` | 2017-09-15 | Variante mit zwei Wandsensoren und zwei Lampen (BCM 23/25 Eingänge, 27/22 Ausgänge) |

Die Spalte „Besonderheiten“ ist aus Dateinamen und -daten abgeleitet, nicht
aus einem Vergleich des Quellcodes. Die CSV-Dateien in V1.1 bis V1.8 sind
Zeiten aus Trainings 2016–2017: Zeit in ms, `ok`/`fail` = unter/über der eingestellten Zielzeit (in Klammern, ms), **keine** Fehler-Markierung. Ab V1.9 (März 2017) war das Speichern im Code auskommentiert; danach wurden keine Zeiten mehr gespeichert.

## Starten (nur Altsystem)

```sh
cd /home/pi/pywork/JAVA/Timer_V1.13
sudo java -classpath '.:classes:*:classes:/opt/pi4j/lib/*' MyTimer
```

Benötigt Java 8 und Pi4J 1.1 mit wiringPi (siehe
[system/README.md](system/README.md)). Auf dem neuen System läuft es **nicht**
ohne Weiteres; der Ordner dient als Nachschlagewerk und Archiv.

## Rechte

Töne, Wappen und das Video stammen aus öffentlich zugänglichen Quellen (siehe
[QUELLEN](../assets/audio/QUELLEN.md)); die Rechte bleiben bei den Urhebern.
Die MIT-Lizenz des Repositorys gilt für diesen Ordner nicht.
