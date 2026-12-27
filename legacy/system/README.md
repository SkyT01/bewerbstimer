# Altsystem: System, Pakete, Konfiguration

Stand der alten SD-Karte (Backup 2026-12-26). Das Image selbst wird nicht
aufbewahrt; hier steht alles, was nötig ist, um das System zu verstehen oder
notfalls nachzubauen. Kennzeichnung wie in
[docs/altsystem.md](../../docs/altsystem.md): Werte aus Dateien belegt.

## Basis

| Eigenschaft | Wert | Quelle |
|---|---|---|
| Hardware | Raspberry Pi 2 Model B Rev 1.1, übertaktet (`arm_freq=1000`, `core_freq=500`, `sdram_freq=500`, `over_voltage=2`) | `boot/config.txt` |
| Betriebssystem | Raspbian GNU/Linux 8 „Jessie“ (Debian 8.0), Basis-Image „Raspberry Pi reference 2016-03-18“, Desktop LXDE | `/etc/os-release`, `boot/issue.txt` |
| Kernel | Paket `raspberrypi-kernel` 1.20161215-1 (Module für 4.4.38-v7+); zusätzlich Module 4.1.13-v7 vom Touch-Treiberpaket | `/lib/modules` |
| Benutzer | `pi`, Programm lief mit `sudo` (GPIO-Zugriff) | `start_JAVA.sh` |
| Hostname | `raspberrypi` | |

## Wichtige Pakete und Bibliotheken

Die vollständige Liste aller 1301 installierten Pakete mit Version steht in
[pakete.txt](pakete.txt) (aus `/var/lib/dpkg/status`).

| Paket / Bibliothek | Version | Wofür |
|---|---|---|
| `oracle-java8-jdk` | 8u65 (Java 1.8.0_65, `/usr/lib/jvm/jdk-8-oracle-arm32-vfp-hflt`) | Laufzeit und Compiler der Java-App |
| Pi4J (nicht als Paket, entpackt in `/opt/pi4j`) | 1.1 (`pi4j-core`, `pi4j-device`, `pi4j-gpio-extension`, `pi4j-service`), Lizenz LGPL | GPIO aus Java (Buzzer) |
| `wiringpi` | 2.32 | native GPIO-Bibliothek unter Pi4J; Pin-Nummern im Code sind wiringPi-Nummern (Buzzer = wiringPi 5 = BCM 24) |
| `pigpio` | 1.30-1 | installiert, von der Java-App nicht genutzt |
| `alsa-utils` | 1.0.28-1 | Ton; Java spielt über `javax.sound.sampled` direkt auf ALSA `hw:0` |
| `pulseaudio` | 5.0-13 | installiert, aber deaktiviert (`autospawn = no`) |
| `bluez`, `pi-bluetooth`, `pulseaudio-module-bluetooth` | 5.23 / 0.1.1 / 5.0-13 | 2016 Bluetooth-Lautsprecher Anker A7910, zuletzt nicht genutzt |
| `matchbox-keyboard` | 0.1+svn20080916-10 | Bildschirmtastatur (`Desktop/keyboard.sh`) |
| `nodejs`, `nodejs-legacy` | 0.10.29 | frühere Node.js-Version der Zeitnehmung (Autostart, siehe unten) |
| `firefox-esr` / `iceweasel` | 45.6.0esr | Oberfläche der Node.js-Version (`localhost:8080`) |
| `xserver-xorg-core`, `lxde-core` | 1.18.4 / 6 | Desktop |
| `python-rpi.gpio`, `python3-rpi.gpio` | 0.6.3 | installiert, für Tests (`pywork/python/readgpio.py`) |
| Touch-Treiber | `RPI_2B_USB_TOUCH_CAP_RASPBIAN-WINDOWS-4.1.13-v7-7.0-1024x600-20151216` | Treiberpaket des Display-Herstellers für Kernel 4.1.13 |

Java-Teile, die die App nutzt: Swing/AWT (Oberfläche), `javax.sound.sampled`
(WAV-Wiedergabe, Startzeit beim Ende des Clips), `javax.imageio` (Wappen),
`java.io.FileWriter` (CSV), HTTP-Aufrufe an die GoPro (`GoProCotroller.java`),
Pi4J (`com.pi4j.io.gpio`).

## Konfigurationsdateien (Kopien in diesem Ordner)

| Datei hier | Original | Inhalt |
|---|---|---|
| `boot/config.txt` | `/boot/config.txt` | Display 1024x600 (`hdmi_cvt=1024 600 60 6 0 0 0`, `hdmi_group=2`, `hdmi_mode=87`, `hdmi_force_hotplug=1`), `max_usb_current=1`, `dtparam=audio=on`, Übertaktung |
| `boot/cmdline.txt` | `/boot/cmdline.txt` | Kernel-Parameter (Standard) |
| `boot/issue.txt` | `/boot/issue.txt` | Basis-Image 2016-03-18 |
| `home-pi/asoundrc` | `/home/pi/.asoundrc` | ALSA-Standardgerät `hw:0` (Analogausgang) |
| `home-pi/lxsession-autostart` | `/home/pi/.config/lxsession/LXDE-pi/autostart` | Desktop-Autostart: Terminal mit `/home/start.sh` |
| `home-pi/mypython.desktop` | `/home/pi/.config/autostart/mypython.desktop` | weiterer Autostart von `start.sh` |
| `home-start.sh` | `/home/start.sh` | startet die **Node.js-Version** (`sudo node server.js`) und Firefox |
| `etc/rc.local` | `/etc/rc.local` | startet ebenfalls `/home/start.sh` beim Booten |
| `etc/modules` | `/etc/modules` | `i2c-dev`, `snd_bcm2835` |
| `devicetree/*.dts` | `/home/pi/pywork/devicetree/` | eigene Overlays: Pull-up für GPIO 8, 18, 24 bzw. 24, 5, 8 (in `config.txt` nicht aktiv) |

Crontab: `pi` mit `@reboot /home/start.sh`, `root` mit
`@reboot /home/pi/Desktop/start.sh` (Datei existiert nicht).

**Nicht archiviert:** `wpa_supplicant.conf` (8 WLAN-Netze mit Passwörtern),
Passwort-Dateien, die Node.js-Version (`pywork/NODE*`, bewusst nicht archiviert, nicht benötigt) und das
Touch-Treiberpaket.

## Ablauf im Betrieb

Beim Booten startete die Node.js-Version automatisch (dreifach: `rc.local`,
Crontab, LXDE-Autostart). Im Training wurde Firefox/Terminal geschlossen und
die Java-App per Doppelklick auf `start_JAVA.sh` am Desktop gestartet (O7).

## Nachbau (nur falls je nötig)

1. Raspbian Jessie 2016-03-18 auf eine SD-Karte schreiben (Archiv:
   downloads.raspberrypi.org, „raspbian_2016-03-18“).
2. `boot/config.txt` übernehmen.
3. `oracle-java8-jdk`, `wiringpi`, `alsa-utils` installieren; Pi4J 1.1 nach
   `/opt/pi4j` entpacken.
4. `java/Timer_V1.13` nach `/home/pi/pywork/JAVA/Timer_V1.13`,
   `Desktop/start_JAVA.sh` auf den Desktop, `home-pi/asoundrc` als
   `~/.asoundrc`.
5. `start_JAVA.sh` ausführen.

Ungetestet; die Paketquellen für Jessie sind nur noch im Archiv verfügbar.
