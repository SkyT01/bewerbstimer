# Plan: Zeitnehmungskoffer Neuaufbau (Bewerbsgruppe Rainbach)

Created: 2026-12-26. Status (2026-12-27): Phase 1 done on the real case (mushroom buttons still to be measured); Phase 2 waits for the group's go. The German docs (`README.md`, `docs/`) are authoritative where they differ from this plan.
Project documentation (German): see `README.md` and `docs/`. Decisions and
open points are maintained in `docs/entscheidungen.md`.

## 1. Current system (findings from SD-card backup)

Backup location: `~/Downloads/raspi_backup/extracted/` (keep untouched).

- Hardware: **Raspberry Pi 2 Model B Rev 1.1** (from boot logs), overclocked to
  1000 MHz (`arm_freq=1000`, `over_voltage=2`).
- OS: Raspbian 8 "Jessie" (2015), unsupported.
- Display: 7" HDMI 1024x600 with USB touch (`hdmi_cvt=1024 600 60 6 0 0 0`), touch
  driver package from 2015 (`pywork/RPI_2B_USB_TOUCH_CAP_...`). Touch works poorly,
  a mouse is used.
- Audio: Pi onboard audio (`dtparam=audio=on`) to speakers in the case.
- Software in use: **Java Swing app `pywork/JAVA/Timer_V1.13`**, started via
  `Desktop/start_JAVA.sh` (`sudo java -classpath '.:classes:*:classes:/opt/pi4j/lib/*' MyTimer`).
  Uses Pi4J 1.1 (`/opt/pi4j/lib`). Node version (`pywork/NODE`) was only an experiment.
- A Mac test copy with GPIO fallback and space-bar start/stop exists in
  `~/Downloads/raspi_backup/timer_test/` (`start_mac.sh`).

### GPIO wiring

| Function | wiringPi | BCM | Physical pin | Status |
|---|---|---|---|---|
| Start buzzer (input, pull-up, active LOW, 1 s debounce; toggles start/stop) | 5 | 24 | 18 | **Confirmed wired** |
| Wand links (GEMEINDE, input) | 4 | 23 | 16 | Not used anymore |
| Wand rechts (GEMEINDE, input) | 6 | 25 | 22 | Not used anymore |
| Lampe links (GEMEINDE, output) | 2 | 27 | 13 | Not used anymore |
| Lampe rechts (GEMEINDE, output) | 3 | 22 | 15 | Not used anymore |
| Unknown (pull-up in old overlay only) | - | 8, 18 | 24, 12 | Ignore |

### V1.13 features

- Start/stop via buzzer or on-screen Start/Stop buttons.
- 8 selectable start sounds (Angriffsbefehl variants) with coat-of-arms icons;
  timing starts when the start sound finishes.
- Feedback sounds: applause (good), bad.wav (bad), anton.wav (new best below mean).
- Threshold slider 15-60 s (default 40 s), good/bad = threshold -/+ 3 s.
- Runs shorter than 10 s are discarded.
- Best and mean time; time list with penalty (right-click) and delete
  (double-click / long press).
- Group logos per time (dropped), GoPro HERO3 control via 10.5.5.9 (dropped).

### Weaknesses of V1.13

- Busy-wait timer loop, one CPU core at 100 %.
- Swing UI updated from a non-UI thread (caused NullPointerException in test).
- Times only in memory, lost on crash or power-off.
- Sounds, groups, competition names hard-coded.
- Start depends on "sound stopped" event latency; buzzer press during the start
  sound leads to undefined behavior.

## 2. Scope of the new system

| Keep | Drop |
|---|---|
| Start/stop via buzzer (pin 18 / BCM 24) and on-screen buttons | Groups and group labels |
| Start sound selection; timing starts when the sound ends | GEMEINDE mode (wall sensors, lamps) |
| Feedback sounds for good, bad, and new best times | GoPro |
| Best/mean, threshold slider, time list with penalty and delete | Node experiment |
| Runs under 10 s are ignored | Touch input (**disabled**, mouse only) |

Hardware decision: **keep the Pi 2B**. Pi 3B+ is a drop-in replacement (same
full-size HDMI, micro-USB power, GPIO header, mounting holes) if the board fails.

## 3. Software stack

| Layer | Choice | Rationale |
|---|---|---|
| OS | Raspberry Pi OS Lite, 32-bit (current release) | Pi 2B is ARMv7; Lite = no desktop, more resources, faster boot. Verify Pi 2B support of the current release when flashing. |
| Language | Python 3 | Maintainable, no compile step, good Pi support. |
| GPIO | gpiozero (lgpio backend) | Standard library; pull-up, debounce, edge events; mock pin factory for development on the Mac. |
| UI | PyQt from apt (PyQt5 or PyQt6, check availability), fullscreen kiosk | Native app is much lighter than a browser on a Pi 2B; pip has no ARMv7 wheels. |
| Display without desktop | `cage` kiosk compositor; fallback Qt `eglfs` | Shows only the timer app fullscreen. |
| Audio | Preloaded WAVs via Qt sound effects or ALSA | Low latency; reuse existing WAVs. |
| Start | systemd service with `Restart=always` | Boots straight into the timer, auto-restart on crash. |

## 4. Improvements

1. **Precise timing**: monotonic clock; stop timestamp taken from the GPIO edge
   event, not from UI processing; start computed from the known WAV duration
   instead of relying on the playback-finished event.
2. **Explicit state machine**: idle -> start sound -> running -> finished.
   Buzzer press during the start sound cancels the run (to confirm with the team).
3. **Low CPU load**: display refresh ~30 fps, measured time stays exact.
4. **Persistent times**: each result appended to CSV immediately (flush + fsync),
   reloaded on restart, exportable to a USB stick.
5. **SD card protection**: read-only root via overlay FS (`raspi-config`), small
   separate data partition for times, so hard power-off is safe.
6. **Config file** (TOML/YAML): sounds + icons, threshold, minimum valid time,
   debounce, good/bad margin. New Angriffsbefehl = copy WAV + one config line.
7. **Mouse-only UI**: large buttons, no touch gestures like long-press.
   **Touch input is disabled** at system level (avoids ghost clicks from the
   unreliable touch panel): udev rule with `ENV{LIBINPUT_IGNORE_DEVICE}="1"`
   matched on the touch controller's USB vendor/product ID, so libinput (cage,
   Qt eglfs) ignores it while the USB mouse keeps working. Do not blacklist
   `usbhid`, the mouse needs it.
8. Space bar as additional start/stop key (keyboard optional).

## 5. Phases

### Phase 0: Protect what exists
- Keep the old SD card unchanged as fallback (backup already exists).
- Use a new, good-quality SD card for the new system.

### Phase 1: Hardware check on the real case
- Flash Pi OS Lite 32-bit, enable SSH.
- Display: with KMS the old `hdmi_cvt` no longer applies; if needed add
  `video=HDMI-A-1:1024x600@60` to `cmdline.txt`. Check whether the panel EDID
  already reports 1024x600.
- Audio: route to the analog jack, test speakers, set volume.
- Buzzer: small gpiozero test script on BCM 24 with pull-up, log press/release
  timestamps (wiring, bounce, press duration).
- Mouse: check it works.
- Touch: identify the touch controller (`lsusb`, `libinput list-devices`), add the
  udev ignore rule, reboot, verify touches have no effect and the mouse still works.

### Phase 2: App development on the Mac
- Mock GPIO + space bar.
- Unit tests for timing logic: valid/invalid runs, cancel during start sound,
  best/mean with penalties, threshold classification.
- Copy assets (WAVs, coat-of-arms PNGs) from `Timer_V1.13`, remove duplicates
  (e.g. `LUX.wav` = `2016_Angriffsbefehl_LUX.wav`, `OOE.wav` = `Angriffsbefehl-OOE.wav`,
  `Lasberg.wav` = `Angriff_Lasberg.wav`, `WKC.wav` = `Angriffsbefehl-WKC.wav`,
  two copies of the BBL Niedermayr 2018 file).

### Phase 3: Kiosk integration on the Pi
- systemd service + cage, boot directly into the timer.
- Deployment via Git repo + install script so the system can be rebuilt anytime.

### Phase 4: Hardening
- Read-only root with overlay, data partition, auto-restart test (kill app).
- Power-off test while the timer is running.

### Phase 5: Field test
- At a practice session: compare against a handheld stopwatch, collect UI
  feedback from the group.

## 6. Risks and open points

- Pi 2B performance with cage + Qt: probably fine for a simple UI; eglfs fallback.
  Phase 1 reveals this early.
- 2015 touch driver is obsolete; HDMI output should work without it. Touch is
  disabled anyway. If the touch controller shares a USB ID with another needed
  device, match the udev rule on device name instead.
- Pi 2B analog audio is basic but was sufficient before.
- Only pin 18 is confirmed wired; ignore old pull-ups on BCM 8/18.
- Pi 2B age (2015): Pi 3B+ as drop-in spare, software runs unchanged.
- To confirm with the team: the decisions below.

## 7. Decisions (2026-12-26)

- Buzzer/Stop press during the start sound **cancels the run** (back to idle,
  no time recorded).
- UI binding: **PyQt5** (apt `python3-pyqt5`).
- Defaults kept from V1.13: good/bad margin threshold +/- 3 s, minimum valid
  run 10 s (both configurable).
- Phase 1 scripts implemented in `phase1/` (see `phase1/README.md`).
- Start WAVs use mixed sample rates (44.1 kHz, 48 kHz, 11.025 kHz for
  `Angriffsbefehl_ooe_19.wav`): play via ALSA `plughw` or resample in Phase 2.
