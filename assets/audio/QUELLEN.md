# Startbefehle und Töne: Herkunft

Alle Dateien: 16-bit PCM WAV. Rechte bei den jeweiligen Urhebern; im
öffentlichen Repository nur für den Betrieb der Zeitnehmung (E24, siehe
[README](../../README.md#rechte)).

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
| `4.3.038_AID_FLA_Bronze_Silber_Angriffsbefehl_LFLB.wav` | 2 ch, 44,1 kHz (Original 11,025 kHz) | 17,512 s | **16,812 s** | 0,700 s Nachhall | Original-WAV, 2026-12-26; auf 44,1 kHz umgewandelt 2026-12-27 |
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
| `…_Angriffsbefehl_LFLB.wav` (zugeschnitten, 44,1 kHz) | `5d06966da61c0499d376e47f85a3f786f133cfef03de205f4102ca149e9e23f8` |
| `…_Angriffsbefehl_LFLB.wav` (zugeschnitten, 11,025 kHz, bis 2026-12-27) | `3aac47c3d3758dab8da2d2712c43f0994a4898d68be47a1559336c038a489aac` |
| `…_Start_Aktiv_Staffel_synchron.wav` (zugeschnitten) | `3ef488eb42b7400acbc374d9cf08625b8356eaf39919e5af6e0ab86f6f48f30b` |
| `original/…_Angriffsbefehl_LFLB.wav` | `9c9439f051cff590a8802683e2b02de657d470a7dad17b55df3fa6473fa2d385` |
| `original/…_Start_Aktiv_Staffel_synchron.wav` (aus MP3) | `3fcae97f67cbd4392b31ed8f8b376100d23d7a56f63d3282247d62cacd55caf2` |
| Quelle `…_Start_Aktiv_Staffel_synchron.mp3` | `97ac900b86d9acf04f237ee7ccfd893e02a682c95e41ab186dcabd0673136df1` |
| Quelle `…_Angriffsbefehl_LFLB.mp3` (nicht übernommen) | `078f0ab08b17a20fda4ba10596aa233b18376b9587440d41a2b532edd661ae32` |

## Einheitlich 44,1 kHz

Alle Startbefehle liegen seit 2026-12-27 mit **44,1 kHz** vor (O4). Anlass
war die Phase-1-Messung (LFLB mit 11,025 kHz 118–124 ms `aplay`-Mehrzeit,
Staffel mit 44,1 kHz 50–56 ms). Die zweite Messung zeigte, dass dieser
Unterschied größtenteils von der Wiedergabe in 125-ms-Blöcken kommt (Details
in [entscheidungen.md](../../docs/entscheidungen.md), O4), nicht von der
Abtastrate. Die einheitliche Rate bleibt trotzdem sinnvoll: Die App rechnet
mit **einem** Latenzwert, und ALSA muss nicht mehr umrechnen. Umwandlung am Mac:

```sh
afconvert -f WAVE -d LEI16@44100 --src-complexity bats -r 127 <ein>.wav <aus>.wav
```

Die Dauer bleibt dabei auf die Millisekunde gleich, der Schnittpunkt also
erhalten. Reihenfolge bei neuen Dateien: erst umwandeln, dann zuschneiden.

## Alte Startbefehle aus V1.13

**Alle übernommen (E18)**, 2026-12-27. Quelle: `Timer_V1.13/audio` aus dem
SD-Karten-Backup. Duplikate (siehe [Entwicklung](../../docs/entwicklung.md#7-assets-übernehmen-phase-2))
nicht übernommen.

| Datei | Original | Bearbeitung | Dauer | Anhören |
|---|---|---|---|---|
| `Angriffsbefehl-OOE.wav` | 44,1 kHz, 20,297 s | keine (damals von Hand zugeschnitten; Automatik würde nur 17 ms entfernen) | 20,297 s | – |
| `2016_Angriffsbefehl_LUX.wav` | 44,1 kHz, 24,085 s | keine (Automatik: 5 ms) | 24,085 s | – |
| `Angriffsbefehl-WKC.wav` | 44,1 kHz, 18,651 s | keine (Automatik: 21 ms) | 18,651 s | – |
| `Angriff_Lasberg.wav` | **48 kHz**, 24,504 s | auf 44,1 kHz umgewandelt, nicht geschnitten (Automatik: 14 ms) | 24,504 s | – |
| `Staffellauf_Start_Aktiv_2012.wav` | 44,1 kHz, 9,000 s | zugeschnitten bei **8,860 s** (−0,140 s) | 8,860 s | OK (Koffer, 2026-12-27) |
| `Angriffsbefehl_Loeschangriff_BBL_Niedermayr_2018_v02.wav` | 44,1 kHz, 20,715 s | zugeschnitten bei **20,400 s** (−0,315 s) | 20,400 s | OK (Koffer, 2026-12-27) |
| `lakup-2017.wav` | **48 kHz**, 30,487 s | auf 44,1 kHz umgewandelt, zugeschnitten bei **29,670 s** (−0,817 s) | 29,670 s | OK (Koffer, 2026-12-27) |

Zugeschnitten mit den Standardwerten (−30 dB, 10 ms Ausblenden). Unter 25 ms
Abweichung wird nicht geschnitten: das liegt in der Messauflösung (10-ms-
Fenster) und die Dateien wurden damals bereits von Hand zugeschnitten.

In `original/` liegen die unveränderten Originale der bearbeiteten Dateien
(Lasberg, Staffellauf 2012, BBL 2018, lakup 2017). OOE, LUX und WKC sind
unverändert übernommen und liegen nur in `assets/audio/` (Prüfsummen unten
= Originale aus V1.13).

Nicht übernommen: `Angriffsbefehl_ooe_19.wav` (= LFLB), `special.wav`
(„Didi Special“, in V1.13 deaktiviert).

| Datei | SHA-256 |
|---|---|
| `Angriffsbefehl-OOE.wav` | `668c5a36ced8480fe53db2032f80a3b165d97a202c9c92c6df44cee362fa60a9` |
| `2016_Angriffsbefehl_LUX.wav` | `0c845374461ef2c486465bc0ee69af0caa8ee4bb8e6b0463460fb807cc962e84` |
| `Angriffsbefehl-WKC.wav` | `68b44913a8b794de243803ab023e8ef94cce511600cd4ad3aad49906aea03954` |
| `Angriff_Lasberg.wav` (44,1 kHz) | `e1c9940ca579c9657c6a2d4b940a1417d367df42e05eb3d1bdd2b1df2df23262` |
| `Staffellauf_Start_Aktiv_2012.wav` (zugeschnitten) | `db0292bdd1552f4e7b6b3fd5a4b3a3b6c90bfc1b88399f912b0eda330250b188` |
| `Angriffsbefehl_Loeschangriff_BBL_Niedermayr_2018_v02.wav` (zugeschnitten) | `1146f4f0ac36250a13b0737ec15cc523145feba1de0461380e7f038f74729054` |
| `lakup-2017.wav` (44,1 kHz, zugeschnitten) | `b82b8a6e4ce48ca94926c2370ef15cbf7c990b77c0782307af200a4a482ec0bd` |
| `original/Angriff_Lasberg.wav` | `34330baf4f8f80db8f24b642cd72c39e53ba4a01ef58fb75bcc272dd2bb5689c` |
| `original/Staffellauf_Start_Aktiv_2012.wav` | `253eb52eaa16d23ed023f0e0932b12f5ba34dbe6fcd91ec247e465244088281c` |
| `original/Angriffsbefehl_Loeschangriff_BBL_Niedermayr_2018_v02.wav` | `f6675150b0d548ec9ad05076c52284f3883fd3a2800f555ed55304fd84e13e10` |
| `original/lakup-2017.wav` | `2c804f564e741eee550a8ce7120e25525e3f7f4f3026a9cb95a788ed3410d32e` |

Feedback-Töne (`applause.wav`, `bad.wav`, `anton.wav`) werden nicht
zugeschnitten, sie beeinflussen die Zeitmessung nicht.

## Feedback-Töne

Unverändert aus `Timer_V1.13/audio` übernommen (2026-12-27), alle 2 ch, 44,1 kHz.

| Datei | Dauer | Verwendung | SHA-256 |
|---|---|---|---|
| `applause.wav` | 2,00 s | gut (Zeit < Zielzeit − Band) | `4535d50434ea108a9b10d83f8bb7168197af55af11d22644a4b8d46ff0aec816` |
| `bad.wav` | 1,57 s | schlecht (Zeit > Zielzeit + Band) | `b547353492978a14d62fa78b83b3da1ae29dad7de865f1e0d469602c5c1b70ef` |
| `anton.wav` | 1,70 s | im Band und besser als Mittelwert | `a905bd654d2b227dd3d06e077282f7663c08c195db0c918417ca560429c5c18e` |
