# Altsystem V1.13 (Java) – Archiv

Unveränderte Kopie des alten Zeitnehmungs-Programms, wie es bis 2026 im
Koffer lief. Quelle: SD-Karten-Backup vom 2026-12-26 (Raspbian 8 „Jessie“,
Benutzer `pi`). Beschreibung des Altsystems: [docs/altsystem.md](../docs/altsystem.md).

| Ordner/Datei | Herkunft auf der alten Karte | Inhalt |
|---|---|---|
| `Timer_V1.13/` | `/home/pi/pywork/JAVA/Timer_V1.13` | Java-Quellen (`*.java`), kompilierte Klassen (`*.class`), Töne (`audio/`), Wappen und Bilder (`img/`) |
| `Desktop/start_JAVA.sh` | `/home/pi/Desktop/start_JAVA.sh` | Start im Betrieb: per Doppelklick am Desktop (O7) |
| `Desktop/keyboard.sh` | `/home/pi/Desktop/keyboard.sh` | Bildschirmtastatur (`matchbox-keyboard`) |

Start im Altsystem (`start_JAVA.sh`):

```sh
cd /home/pi/pywork/JAVA/Timer_V1.13
sudo java -classpath '.:classes:*:classes:/opt/pi4j/lib/*' MyTimer
```

Benötigt Java 8 und Pi4J (`/opt/pi4j/lib`, GPIO über wiringPi). Auf dem neuen
System (Raspberry Pi OS trixie) läuft es **nicht** mehr ohne Weiteres; es dient
nur als Nachschlagewerk und Archiv.

Ältere Versionen (V1.1 bis V1.12, Variante „GEMEINDE“) und die frühere
Node-Version liegen nur im vollständigen SD-Karten-Image (OneDrive der
Feuerwehr Rainbach, siehe [Wartung](../docs/wartung.md#vorhandene-backups)).

Rechte: Töne und Wappen stammen von Dritten (siehe
[QUELLEN](../assets/audio/QUELLEN.md)); die MIT-Lizenz des Repositorys gilt
für diesen Ordner nicht.
