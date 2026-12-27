# Startbefehle und Töne: Herkunft

Alle Dateien: 16-bit PCM WAV. Rechte bei den jeweiligen Urhebern, nur für das
private Repository der Bewerbsgruppe (siehe [README](../../README.md#rechte)).

## Regel: Datei endet, wenn der Befehl vollständig gesagt ist

Die Zeit startet am **Ende der Datei** (Entscheidung E14). Deshalb wird jeder
Startbefehl so zugeschnitten, dass die Datei direkt nach dem letzten Wort
endet: Nachhall und Stille am Ende werden entfernt. So wurde es auch im
Altsystem gemacht (damals von Hand).

- `assets/audio/` – zugeschnittene Dateien, **diese verwendet die App**.
- `assets/audio/original/` – unveränderte Originale, zum erneuten Zuschneiden.
- Werkzeug: [`tools/trim_start_sound.py`](../../tools/trim_start_sound.py)
  (Schnitt am Ende des letzten 10-ms-Fensters über −30 dB bezogen auf das
  lauteste Fenster, 10 ms Ausblenden gegen Knackser).

## Aktuelle Startbefehle (Standard)

| Datei | Format | Original | Schnitt bei | Entfernt | Herkunft |
|---|---|---|---|---|---|
| `4.3.038_AID_FLA_Bronze_Silber_Angriffsbefehl_LFLB.wav` | 2 ch, 11,025 kHz | 17,512 s | **16,812 s** | 0,700 s Nachhall | Original-WAV, 2026-12-26 |
| `4.3.038_AID_FLA_Bronze_Silber_Start_Aktiv_Staffel_synchron.wav` | 1 ch, 44,1 kHz | 10,214 s | **8,850 s** | 1,364 s Rauschen | aus MP3 umgewandelt (`afconvert -f WAVE -d LEI16`), 2026-12-26 |

Zugeschnitten am 2026-12-27 mit den Standardwerten:

```sh
python3 tools/trim_start_sound.py assets/audio/original/<datei>.wav assets/audio/<datei>.wav
```

Schnittpunkte geprüft anhand des Pegelverlaufs (letztes Wort endet, danach
nur gleichmäßig abfallender Nachhall bzw. Grundrauschen um −55 dB).
**Am Koffer angehört (2026-12-27, O13):** Beide Dateien enden genau mit dem
letzten Wort. Falls künftig ein Schnitt nicht passt: mit `--end-s <sekunden>`
von Hand setzen.

Hinweise:

- Das LFLB-Original ist **tonidentisch** mit `Angriffsbefehl_ooe_19.wav` aus
  V1.13 (gleiche PCM-Daten). Diese alte Datei war nicht zugeschnitten
  (0,5–0,65 s Nachhall); im Altsystem startete die Zeit bei diesem Befehl
  also entsprechend später.
- Die Staffel-Datei gab es nur als MP3. Falls ein Original-WAV verfügbar ist,
  dieses verwenden und neu zuschneiden (O14).

## Prüfsummen (SHA-256)

| Datei | SHA-256 |
|---|---|
| `…_Angriffsbefehl_LFLB.wav` (zugeschnitten) | `3aac47c3d3758dab8da2d2712c43f0994a4898d68be47a1559336c038a489aac` |
| `…_Start_Aktiv_Staffel_synchron.wav` (zugeschnitten) | `3ef488eb42b7400acbc374d9cf08625b8356eaf39919e5af6e0ab86f6f48f30b` |
| `original/…_Angriffsbefehl_LFLB.wav` | `9c9439f051cff590a8802683e2b02de657d470a7dad17b55df3fa6473fa2d385` |
| `original/…_Start_Aktiv_Staffel_synchron.wav` (aus MP3) | `3fcae97f67cbd4392b31ed8f8b376100d23d7a56f63d3282247d62cacd55caf2` |
| Quelle `…_Start_Aktiv_Staffel_synchron.mp3` | `97ac900b86d9acf04f237ee7ccfd893e02a682c95e41ab186dcabd0673136df1` |
| Quelle `…_Angriffsbefehl_LFLB.mp3` (nicht übernommen) | `078f0ab08b17a20fda4ba10596aa233b18376b9587440d41a2b532edd661ae32` |

## Alte Startbefehle aus V1.13

**Alle werden übernommen (E18)**, in Phase 2. Zustand des Zuschnitts (Nachhall am
Ende über −40 dB):

| Datei | Nachhall | Zuschnitt nötig? |
|---|---|---|
| `OOE.wav`, `LUX.wav`, `WKC.wav`, `Lasberg.wav` | 0,00–0,01 s | nein, von Hand zugeschnitten |
| `Staffellauf_Start_Aktiv_2012.wav` | 0,10 s | prüfen |
| `Angriffsbefehl_Loeschangriff_BBL_Niedermayr_2018_v02.wav` | 0,30 s | ja |
| `lakup-2017.wav` | 0,75 s | ja |
| `Angriffsbefehl_ooe_19.wav` | 0,51 s | entfällt (= LFLB) |

Feedback-Töne (`applause.wav`, `bad.wav`, `anton.wav`) werden nicht
zugeschnitten, sie beeinflussen die Zeitmessung nicht.

## Feedback-Töne

Unverändert aus `Timer_V1.13/audio` übernommen (2026-12-27), alle 2 ch, 44,1 kHz.

| Datei | Dauer | Verwendung | SHA-256 |
|---|---|---|---|
| `applause.wav` | 2,00 s | gut (Zeit < Zielzeit − Band) | `4535d50434ea108a9b10d83f8bb7168197af55af11d22644a4b8d46ff0aec816` |
| `bad.wav` | 1,57 s | schlecht (Zeit > Zielzeit + Band) | `b547353492978a14d62fa78b83b3da1ae29dad7de865f1e0d469602c5c1b70ef` |
| `anton.wav` | 1,70 s | im Band und besser als Mittelwert | `a905bd654d2b227dd3d06e077282f7663c08c195db0c918417ca560429c5c18e` |
