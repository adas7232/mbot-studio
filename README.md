# mBot Studio

[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Cross--Platform%20Python-1e3a5f?style=for-the-badge)](#quick-start)
[![Editor](https://img.shields.io/badge/Editor-Offline%20Blockly-2e9e4f?style=for-the-badge)](#two-ways-to-run-programs)
[![License: MIT](https://img.shields.io/badge/License-MIT-047857?style=for-the-badge)](LICENSE)

> **Offline Scratch/Blockly visual programming studio for the Makeblock mBot — run live over USB serial with zero sketch upload, or compile & upload standalone Arduino programs.**

mBot Studio gives students and parents a fast, zero-cloud Blockly workspace that talks directly to the Makeblock mBot's factory firmware over USB serial on `http://localhost:8765`.

---

## Screenshot

![mBot Studio Blockly Workspace with Obstacle Alarm Lesson](docs/screenshots/01-blockly-workspace.png)

---

## Two Ways to Run Programs

1. **Live USB-Serial Mode (`▶ Run`):** Executes Blockly-generated async JavaScript directly against the robot over USB serial (`0xFF 0x55` Makeblock protocol) — instant iteration with no compile wait.
2. **Standalone Upload Mode (`⬆ Upload to robot`):** Translates the same Blockly blocks into Arduino C++ and flashes the mBot so it runs untethered on battery power (with one-click **`↩ Restore live mode`** using the bundled `firmware/mbot_firmware.ino.hex`).

## Built-In Interactive Lessons

1. **Hello, robot!** — RGB LEDs + buzzer notes
2. **Wheels dance** — repeat loops & differential drive (`F/B/L/R`)
3. **Rainbow lights** — timed color sequences
4. **Obstacle alarm** — ultrasonic distance sensor (`< 15 cm`) + `if / else` alarm
5. **Light meter** — onboard light sensor threshold indicator
6. **Stop before the wall** — autonomous drive + sensor-triggered stop

Also includes live **Test the robot** directional buttons, one-click **Distance / Line / Light** sensor readouts, JSON program save/load, and `STAND_PLAN.md`.

---

## Requirements

- Python 3
- `pyserial` (`pip install -r requirements.txt` or `sudo apt install python3-serial`)
- Makeblock mBot connected via USB

## Quick Start

### Linux Mint Installer (Desktop Shortcut + `dialout` USB Permissions)
```bash
git clone https://github.com/adas7232/mbot-studio.git
cd mbot-studio
bash install.sh
```
Log out and back in once after install so the `dialout` serial-port group takes effect, then launch **mBot Studio** from the Desktop or application menu.

### Manual Run
```bash
pip install -r requirements.txt
python3 mbot_studio.py
```
Opens the workspace at `http://localhost:8765`.

## Repository Contents

- `mbot_studio.py` — local Python HTTP server + Makeblock serial protocol (`Bot` class)
- `static/` — offline Blockly workspace (`index.html`, compressed Blockly bundles, `msg/en.js`)
- `firmware/mbot_firmware.ino.hex` — factory mBot firmware hex for restoring live mode
- `install.sh` — Linux Mint desktop shortcut & `dialout` installer
- `STAND_PLAN.md` — robot test-stand notes

## License

MIT License — see [LICENSE](LICENSE).
