# mBot Studio

Offline Blockly visual block-programming studio for the Makeblock mBot on Linux (and cross-platform Python 3 with USB serial). Communicates directly with the factory mBot firmware over USB serial — no Arduino sketch upload required.

## Requirements

- Python 3
- `pyserial` (`pip install -r requirements.txt` or `sudo apt install python3-serial`)
- Makeblock mBot connected over USB serial (with factory firmware; `firmware/mbot_firmware.ino.hex` included)

## Quick Start

### Linux Mint Installer (Desktop Shortcut + `dialout` USB Permissions)
```bash
bash install.sh
```
Log out and back in once after install so the `dialout` serial-port group takes effect, then launch **mBot Studio** from the menu or Desktop shortcut.

### Manual Run
```bash
pip install -r requirements.txt
python3 mbot_studio.py
```
Opens the local Blockly workspace at `http://localhost:8765`.

## Repository Contents

- `mbot_studio.py` — local HTTP server + Makeblock serial protocol bridge (`Bot` class)
- `static/` — offline Blockly editor (`index.html`, compressed Blockly bundles, `msg/en.js`)
- `firmware/mbot_firmware.ino.hex` — factory firmware hex
- `install.sh` — Linux Mint installer script
- `STAND_PLAN.md` — build/stand reference notes

## License

MIT License — see [LICENSE](LICENSE).
