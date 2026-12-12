#!/usr/bin/env python3
"""mBot Studio - block programming for the Makeblock mBot on Linux.
Talks to the factory mBot firmware over USB serial (no upload needed).
Run:  python3 mbot_studio.py   -> opens http://localhost:8765
"""
import glob, json, os, shutil, struct, subprocess, sys, threading, time, webbrowser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
try:
    import serial
except ImportError:
    sys.exit("Missing pyserial. Run: sudo apt install python3-serial")

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8765


class Bot:
    def __init__(self):
        self.ser = None
        self.lock = threading.Lock()
        self.idx = 0

    def ports(self):
        return sorted(glob.glob("/dev/ttyUSB*") + glob.glob("/dev/ttyACM*") + glob.glob("/dev/rfcomm*"))

    def connect(self, path):
        self.close()
        self.ser = serial.Serial(path, 115200, timeout=0.3)
        time.sleep(3.0)  # board resets when port opens
        self.ser.reset_input_buffer()

    def close(self):
        if self.ser:
            try:
                self.stop()
                self.ser.close()
            except Exception:
                pass
        self.ser = None

    def _send(self, action, device, *data):
        if not self.ser:
            raise RuntimeError("Not connected")
        self.idx = (self.idx + 1) % 250
        body = bytes([self.idx, action, device]) + bytes(data)
        self.ser.write(b"\xff\x55" + bytes([len(body)]) + body)

    def run(self, device, *data):
        with self.lock:
            self._send(2, device, *data)
            time.sleep(0.02)

    def motor(self, port, speed):
        speed = max(-255, min(255, int(speed)))
        self.run(0x0A, port, *struct.pack("<h", speed))

    def drive(self, left, right):  # mBot: M1 is mounted reversed
        self.motor(9, -left)
        self.motor(10, right)

    def stop(self):
        self.drive(0, 0)

    def led(self, idx, r, g, b):  # idx 0 = both, 1 = left, 2 = right
        self.run(0x08, 7, 2, idx, int(r), int(g), int(b))

    def buzzer(self, hz, ms):
        self.run(0x22, *struct.pack("<hh", int(hz), int(ms)))

    def read(self, device, port):
        with self.lock:
            self.ser.reset_input_buffer()
            self._send(1, device, port)
            buf = b""
            for _ in range(4):  # skip text lines, find the 0xff 0x55 reply
                buf = self.ser.read_until(b"\r\n")
                if b"\xff\x55" in buf:
                    break
        i = buf.find(b"\xff\x55")
        if i < 0 or len(buf) < i + 4:
            return None
        d = buf[i + 2:]
        t = d[1]
        if t == 2 and len(d) >= 6:
            return round(struct.unpack("<f", d[2:6])[0], 1)
        if t == 1:
            return d[2]
        if t == 3 and len(d) >= 4:
            return struct.unpack("<h", d[2:4])[0]
        return None


bot = Bot()

# ---------- Upload to robot (arduino-cli) ----------
HOME = os.path.expanduser("~")
SHARED = "/opt/mbot-tools"
FQBN = "arduino:avr:uno"


def tool_env():
    """Return (cli, libs, env). Shared install in /opt/mbot-tools, else the dev copy in ~."""
    env = dict(os.environ)
    if os.path.exists(SHARED + "/arduino-cli"):
        cli, libs = SHARED + "/arduino-cli", SHARED + "/libraries"
        data = os.path.join(HOME, ".cache", "mbot-studio", "arduino15")
        if not os.path.isdir(data):  # first use: private writable copy of the tools
            os.makedirs(os.path.dirname(data), exist_ok=True)
            shutil.copytree(SHARED + "/arduino15", data)
    else:
        cli, libs = os.path.join(HOME, "bin", "arduino-cli"), os.path.join(HOME, "Arduino", "libraries")
        data = os.path.join(HOME, ".arduino15")
    if not os.path.exists(cli):
        raise RuntimeError("Upload tools are not installed on this computer")
    env["ARDUINO_DIRECTORIES_DATA"] = data
    env["ARDUINO_DIRECTORIES_DOWNLOADS"] = os.path.join(data, "staging")
    return cli, libs, env


def run_cmd(args, env, timeout):
    p = subprocess.run(args, env=env, capture_output=True, text=True, timeout=timeout)
    out = (p.stdout + "\n" + p.stderr).strip()
    if p.returncode != 0:
        raise RuntimeError(out[-1500:])
    return out


def pick_port(port):
    port = port or (bot.ports() or [None])[0]
    if not port:
        raise RuntimeError("No robot found on USB")
    return port


def upload_sketch(code, port):
    port = pick_port(port)
    bot.close()
    cli, libs, env = tool_env()
    d = os.path.join(HOME, ".cache", "mbot-studio", "sketch", "mbot_program")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "mbot_program.ino"), "w") as f:
        f.write(code)
    run_cmd([cli, "compile", "--fqbn", FQBN, "--libraries", libs, d], env, 240)
    run_cmd([cli, "upload", "-p", port, "--fqbn", FQBN, d], env, 120)
    return "Uploaded. Press the robot's button to start the program."


def restore_live(port):
    port = pick_port(port)
    bot.close()
    cli, libs, env = tool_env()
    hexf = os.path.join(HERE, "firmware", "mbot_firmware.ino.hex")
    run_cmd([cli, "upload", "-p", port, "--fqbn", FQBN, "--input-file", hexf], env, 120)
    return "Live mode restored. Click Connect."


def handle(cmd):
    c = cmd.get("c")
    if c == "ports":
        return {"ports": bot.ports(), "connected": bot.ser is not None}
    if c == "connect":
        bot.connect(cmd["port"])
        return {"ok": True}
    if c == "disconnect":
        bot.close()
        return {"ok": True}
    if c == "upload":
        return {"ok": True, "log": upload_sketch(cmd["code"], cmd.get("port"))}
    if c == "restore":
        return {"ok": True, "log": restore_live(cmd.get("port"))}
    if c == "drive":
        bot.drive(cmd["l"], cmd["r"])
    elif c == "stop":
        bot.stop()
    elif c == "led":
        bot.led(cmd["i"], cmd["r"], cmd["g"], cmd["b"])
    elif c == "buzzer":
        bot.buzzer(cmd["hz"], cmd["ms"])
    elif c == "distance":
        return {"v": bot.read(1, 3)}
    elif c == "line":
        return {"v": bot.read(0x11, 2)}
    elif c == "light":
        return {"v": bot.read(3, 6)}
    return {"ok": True}


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=os.path.join(HERE, "static"), **k)

    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        try:
            out = handle(json.loads(self.rfile.read(n)))
        except Exception as e:
            out = {"error": str(e)}
        body = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    except OSError:  # already running: just open the page again
        webbrowser.open(f"http://localhost:{PORT}")
        sys.exit(0)
    print(f"mBot Studio running at http://localhost:{PORT}  (Ctrl+C to quit)")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(f"http://localhost:{PORT}")).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        bot.close()
