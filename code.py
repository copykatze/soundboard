# NeoTrellis Soundboard
# Der Schalter an Pin 5 hat eine einstellbare Funktion (in der App wählbar).
# Links = aus / Bank A, rechts = an / Bank B (mit USB oben gesehen; falls
# verkehrt herum verlötet: in der App "Seiten tauschen").
#   loop  (Standard) rechts: Taste startet Endlosschleife, nochmal drücken stoppt
#   bank  rechts: zweite Sound-Bank (/sounds/b), eigene Farben
#   quiet rechts: deutlich leiser (30 % der eingestellten Lautstärke)
#   midi  rechts: Tasten senden MIDI-Noten per USB statt Sounds abzuspielen
#   none  Schalter ohne Funktion
# Beim Umlegen läuft ein Lichtstreifen in Schalterrichtung über die Tasten.
#
# Modeselector: Steht der Schalter beim Einschalten rechts, sagt eine
# Roboterstimme "Mode selector". Die Tasten 1-5 wählen dann die Funktion
# des Schalters (Ansage des Namens). Schalter nach links = zurück zum Spielen.
# Ansagen liegen in /voice (selector, loop, bank, quiet, midi, none .wav).
# Sound-App (USB): Sounds anhören, hochladen, löschen, Einstellungen ändern.
#   Im Upload-Modus leuchten leere Tasten schwach blau.
#   Reset-Knopf drücken = zurück zum normalen Modus.
import os, time, json, board, busio, digitalio, audiobusio, audiocore, audiomixer
import storage, microcontroller, usb_cdc, supervisor
from adafruit_neotrellis.neotrellis import NeoTrellis
try:
    import usb_midi
    MIDI_OUT = usb_midi.ports[1] if usb_midi.ports else None
except (ImportError, IndexError):
    MIDI_OUT = None

SOUND_DIR = "/sounds"
BANK_DIRS = (SOUND_DIR, SOUND_DIR + "/b")
UPLOAD_MODE = not storage.getmount("/").readonly
MODES = ("loop", "bank", "quiet", "midi", "none")
QUIET = 0.3

i2c = busio.I2C(board.SCL, board.SDA)
trellis = NeoTrellis(i2c)
trellis.pixels.brightness = 0.25

audio = audiobusio.I2SOut(board.D1, board.D10, board.D11)

# ---------- Einstellungen ----------
# nvm[1] = Lautstärke in Prozent, nvm[3] = Schalterfunktion (Index in MODES),
# nvm[5] = Schalterseiten getauscht (1) oder nicht (0).
# Per USB-Kabel setzt die App beides sofort (VOL / SWITCH), ohne Neustart.
# Über das Laufwerk schreibt die App /sounds/settings.json; eine geänderte
# Datei (erkannt über eine Prüfsumme in nvm[2]) hat dann Vorrang.
nvm = microcontroller.nvm

def load_settings():
    try:
        with open(SOUND_DIR + "/settings.json", "rb") as f:
            raw = f.read()
    except OSError:
        raw = b""
    if raw:
        check = (sum(raw) + len(raw)) % 255
        if nvm[2] != check:
            try:
                s = json.loads(raw.decode())
                if "volume" in s:
                    nvm[1] = int(max(0.0, min(1.0, float(s["volume"]))) * 100 + 0.5)
                if s.get("switch") in MODES:
                    nvm[3] = MODES.index(s["switch"])
                if "swap" in s:
                    nvm[5] = 1 if s["swap"] else 0
            except Exception:
                pass
            nvm[2] = check

load_settings()
volume = nvm[1] / 100 if nvm[1] <= 100 else 0.8
mode = MODES[nvm[3]] if nvm[3] < len(MODES) else "loop"
swap = nvm[5] == 1

mixer = audiomixer.Mixer(voice_count=1, sample_rate=22050, channel_count=1,
                         bits_per_sample=16, samples_signed=True, buffer_size=4096)
audio.play(mixer)
direct = False  # True, wenn eine WAV in anderem Format ohne Mixer läuft

switch = digitalio.DigitalInOut(board.D5)
switch.switch_to_input(pull=digitalio.Pull.UP)
switch_on = None  # True = rechts (an / Bank B)
selector = False  # Modeselector aktiv
VOICE_DIR = "/voice"
# Modeselector: Taste mit Nummer 1-5 (USB oben, oben links beginnend) -> Funktion
SEL_MODES = ("loop", "bank", "quiet", "midi", "none")
SEL_COLORS = {"loop": (255, 120, 0), "bank": (0, 200, 255), "quiet": (0, 255, 80),
              "midi": (90, 0, 255), "none": (90, 90, 90)}

data = usb_cdc.data
if data:
    data.timeout = 0.05

# ---------- Farben ----------
DEFAULT = [(255,0,0),(255,80,0),(255,200,0),(0,255,0),
           (0,255,120),(0,200,255),(0,0,255),(120,0,255),
           (255,0,200),(255,0,80),(255,120,120),(120,255,120),
           (120,120,255),(255,255,120),(120,255,255),(255,120,255)]
COLORS = [list(DEFAULT), list(reversed(DEFAULT))]  # Bank A, Bank B
WHITE = (255, 255, 255)
EMPTY_UPLOAD = (0, 0, 25)
MIDI_COLOR = (90, 0, 255)

def parse_hex(v):
    v = v.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))

def load_colors():
    # /sounds/labels.json: {"colors": {"0": "#ff0000"}, "b": {"colors": {...}}}
    COLORS[0] = list(DEFAULT)
    COLORS[1] = list(reversed(DEFAULT))
    try:
        with open(SOUND_DIR + "/labels.json") as f:
            j = json.load(f)
        for bank, part in ((0, j), (1, j.get("b", {}))):
            for k, v in part.get("colors", {}).items():
                COLORS[bank][int(k)] = parse_hex(v)
    except Exception:
        pass

load_colors()

if UPLOAD_MODE:
    for d in BANK_DIRS:
        try:
            os.mkdir(d)
        except OSError:
            pass

def read_files(bank):
    try:
        return os.listdir(BANK_DIRS[bank])
    except OSError:
        return []

files = [read_files(0), read_files(1)]
current_file = None
looping_key = None

# ---------- Zustand je nach Schalter ----------
def sw():
    # Schalter rechts und nicht im Modeselector
    return bool(switch_on) and not selector

def bank():
    return 1 if (mode == "bank" and sw()) else 0

def loop_active():
    return mode == "loop" and sw() and not UPLOAD_MODE

def midi_active():
    return mode == "midi" and sw() and not UPLOAD_MODE and MIDI_OUT is not None

def apply_volume():
    q = QUIET if (mode == "quiet" and sw()) else 1.0
    mixer.voice[0].level = volume * q

def dim(c):
    return (c[0] // 6, c[1] // 6, c[2] // 6)

def has_sound(n, b=None):
    return ("%d.wav" % n) in files[bank() if b is None else b]

def base_color(n):
    c = COLORS[bank()][n]
    if UPLOAD_MODE:
        return c if has_sound(n) else EMPTY_UPLOAD
    if midi_active():
        return MIDI_COLOR
    if loop_active() or (mode == "quiet" and sw()):
        return dim(c)
    return c

def sel_key(k):
    # interner Tastenindex für die Taste mit Nummer k (1-16)
    return 16 - k

def show_colors():
    if selector:
        for i in range(16):
            trellis.pixels[i] = (0, 0, 0)
        for k, m in enumerate(SEL_MODES, 1):
            c = SEL_COLORS[m]
            trellis.pixels[sel_key(k)] = c if m == mode else dim(c)
        return
    for i in range(16):
        trellis.pixels[i] = base_color(i)
    if looping_key is not None:
        trellis.pixels[looping_key] = WHITE

# ---------- Abspielen ----------
def stop_audio():
    global current_file, looping_key, direct
    mixer.voice[0].stop()
    if direct:
        audio.stop()
        audio.play(mixer)
        direct = False
    if current_file:
        current_file.close()
        current_file = None
    if looping_key is not None:
        old = looping_key
        looping_key = None
        trellis.pixels[old] = base_color(old)

def play(n, loop=False):
    if not has_sound(n):
        return False
    return play_file(BANK_DIRS[bank()] + "/%d.wav" % n, loop)

def play_file(path, loop=False):
    global current_file, direct
    stop_audio()
    try:
        current_file = open(path, "rb")
    except OSError:
        return False
    wave = audiocore.WaveFile(current_file)
    if wave.sample_rate == 22050 and wave.channel_count == 1 and wave.bits_per_sample == 16:
        mixer.voice[0].play(wave, loop=loop)
    else:
        # fremdes Format: ohne Lautstärkeregelung abspielen
        audio.stop()
        audio.play(wave, loop=loop)
        direct = True
    return True

def midi_note(n, on):
    # Taste mit Nummer 1 (USB oben, oben links) = Note 36 (C2), dann aufwärts
    note = 36 + (15 - n)
    MIDI_OUT.write(bytes((0x90 if on else 0x80, note, 100 if on else 0)))

def speak(name):
    # Ansage der Roboterstimme, Lautstärke mindestens 40 %
    mixer.voice[0].level = max(volume, 0.4)
    play_file(VOICE_DIR + "/" + name + ".wav")

def on_key(event):
    global looping_key, mode
    n = event.number
    pressed = event.edge == NeoTrellis.EDGE_RISING
    if selector:
        k = 16 - n
        if pressed and 1 <= k <= len(SEL_MODES):
            mode = SEL_MODES[k - 1]
            nvm[3] = MODES.index(mode)
            show_colors()
            trellis.pixels[n] = WHITE
            speak(mode)
        elif not pressed and 1 <= k <= len(SEL_MODES):
            show_colors()
        return
    if midi_active():
        midi_note(n, pressed)
        trellis.pixels[n] = WHITE if pressed else base_color(n)
    elif loop_active():
        if not pressed:
            return
        if looping_key == n:
            stop_audio()
        elif play(n, loop=True):
            looping_key = n
            trellis.pixels[n] = WHITE
    else:
        if pressed:
            trellis.pixels[n] = WHITE
            play(n)
        else:
            trellis.pixels[n] = base_color(n)

def refresh_state():
    stop_audio()
    apply_volume()
    show_colors()

def wipe(to_right):
    # Lichtstreifen in Schalterrichtung. Mit USB oben liegt die linke Spalte
    # bei den Tasten mit Nummer % 4 == 3.
    cols = (3, 2, 1, 0) if to_right else (0, 1, 2, 3)
    color = WHITE if mode != "none" else (40, 40, 40)
    for col in cols:
        for r in range(4):
            trellis.pixels[r * 4 + col] = color
        time.sleep(0.035)

def check_switch():
    global switch_on, selector
    on = switch.value != swap
    if on != switch_on:
        first = switch_on is None
        switch_on = on
        if selector and not on:
            selector = False  # Modeselector verlassen, ab jetzt normal spielen
        if not first:
            wipe(on)
        refresh_state()

def start_selector():
    global selector, switch_on
    selector = True
    switch_on = True
    stop_audio()
    show_colors()
    speak("selector")

# ---------- Dateiserver für die Sound-App ----------
rx = b""

def send(s):
    data.write(s.encode() if isinstance(s, str) else s)

def split_name(name):
    # "3.wav" -> (0, 3), "b/3.wav" -> (1, 3), sonst (None, None)
    b = 0
    if name.startswith("b/"):
        b, name = 1, name[2:]
    if name.endswith(".wav") and name[:-4].isdigit() and 0 <= int(name[:-4]) < 16:
        return b, int(name[:-4])
    return None, None

def valid_name(name):
    return name in ("labels.json", "settings.json") or split_name(name)[0] is not None

def free_bytes():
    st = os.statvfs("/")
    return st[0] * st[3]

def file_size(path):
    try:
        return os.stat(path)[6]
    except OSError:
        return 0

def cmd_list():
    send("OK %d %s %d %s %d %s\n" % (free_bytes(), "upload" if UPLOAD_MODE else "normal",
                                     int(volume * 100 + 0.5), mode, 1 if swap else 0,
                                     "rechts" if switch_on else "links"))
    for b in (0, 1):
        prefix = "b/" if b else ""
        for name in read_files(b):
            if valid_name(prefix + name):
                send("%s%s %d\n" % (prefix, name, file_size(BANK_DIRS[b] + "/" + name)))
    send("END\n")

def cmd_get(name):
    cmd_get_path(SOUND_DIR + "/" + name)

def cmd_get_path(path):
    try:
        f = open(path, "rb")
    except OSError:
        send("ERR fehlt\n")
        return
    stop_audio()
    send("OK %d\n" % file_size(path))
    buf = bytearray(512)
    mv = memoryview(buf)
    while True:
        n = f.readinto(buf)
        if not n:
            break
        data.write(mv[:n])
    f.close()

def led_slot(name):
    b, n = split_name(name)
    return n if (n is not None and b == bank()) else None

def cmd_put(name, size):
    put_path(SOUND_DIR + "/" + name, size, led_slot(name))

def put_path(path, size, n=None):
    global rx, files
    if not UPLOAD_MODE:
        send("ERR readonly\n")
        return
    if size > free_bytes() + file_size(path) - 4096:
        send("ERR voll\n")
        return
    stop_audio()
    make_dirs(path)
    if n is not None:
        trellis.pixels[n] = (255, 180, 0)
    tmp = "/_tmp"
    remaining = size
    last = time.monotonic()
    send("READY\n")
    with open(tmp, "wb") as f:
        if rx:
            part = rx[:remaining]
            rx = rx[len(part):]
            f.write(part)
            remaining -= len(part)
        while remaining > 0:
            chunk = data.read(min(remaining, 1024))
            if chunk:
                f.write(chunk)
                remaining -= len(chunk)
                last = time.monotonic()
            elif time.monotonic() - last > 3:
                break
    if remaining:
        os.remove(tmp)
        send("ERR timeout\n")
        if n is not None:
            trellis.pixels[n] = base_color(n)
        return
    try:
        os.remove(path)
    except OSError:
        pass
    os.rename(tmp, path)
    files = [read_files(0), read_files(1)]
    if path == SOUND_DIR + "/labels.json":
        load_colors()
        show_colors()
    send("OK\n")
    if n is not None:
        trellis.pixels[n] = (0, 255, 0)
        time.sleep(0.25)
        trellis.pixels[n] = base_color(n)

def cmd_del(name):
    global files
    if not UPLOAD_MODE:
        send("ERR readonly\n")
        return
    stop_audio()
    try:
        os.remove(SOUND_DIR + "/" + name)
    except OSError:
        pass
    files = [read_files(0), read_files(1)]
    n = led_slot(name)
    if n is not None:
        trellis.pixels[n] = base_color(n)
    send("OK\n")

# ---------- Zugriff auf das ganze Laufwerk (für Sicherung/Wiederherstellung) ----------
JUNK = (".fseventsd", ".Trashes", ".metadata_never_index", "System Volume Information",
        "LOST.DIR", "boot_out.txt", "_tmp", ".Spotlight-V100")

def valid_path(p):
    return p.startswith("/") and ".." not in p and "\n" not in p

def make_dirs(path):
    d = ""
    for part in path.split("/")[1:-1]:
        d += "/" + part
        try:
            os.mkdir(d)
        except OSError:
            pass

def walk(path):
    try:
        names = os.listdir(path or "/")
    except OSError:
        return
    for name in names:
        if name.startswith("._") or name in JUNK:
            continue
        p = path + "/" + name
        st = os.stat(p)
        if st[0] & 0x4000:
            walk(p)
        else:
            send("F %d %s\n" % (st[6], p))

def cmd_flist():
    send("OK %d\n" % free_bytes())
    walk("")
    send("END\n")

def cmd_fdel(path):
    global files
    if not UPLOAD_MODE:
        send("ERR readonly\n")
        return
    stop_audio()
    try:
        os.remove(path)
    except OSError:
        pass
    files = [read_files(0), read_files(1)]
    send("OK\n")

def restart(upload):
    send("OK\n")
    stop_audio()
    for i in range(16):
        trellis.pixels[i] = (0, 0, 0)
    time.sleep(0.3)
    nvm[0] = 1 if upload else 0
    nvm[6] = 1  # Neustart durch die App: kein Modeselector
    microcontroller.reset()

def handle(line):
    global volume, mode, swap, switch_on
    parts = line.split()
    if not parts:
        return
    cmd = parts[0]
    if cmd in ("FGET", "FPUT", "FDEL"):
        # Pfad darf Leerzeichen enthalten: FGET <pfad> / FPUT <größe> <pfad> / FDEL <pfad>
        rest = line[len(cmd):].strip()
        size = 0
        if cmd == "FPUT":
            s, rest = rest.split(" ", 1)
            size = int(s)
        if not valid_path(rest):
            send("ERR name\n")
        elif cmd == "FGET":
            cmd_get_path(rest)
        elif cmd == "FPUT":
            put_path(rest, size)
        else:
            cmd_fdel(rest)
        return
    if cmd == "FLIST":
        cmd_flist()
        return
    name = parts[1] if len(parts) > 1 else ""
    if cmd == "PING":
        send("PONG %s\n" % ("upload" if UPLOAD_MODE else "normal"))
    elif cmd == "LIST":
        cmd_list()
    elif cmd in ("GET", "PUT", "DEL") and not valid_name(name):
        send("ERR name\n")
    elif cmd == "GET":
        cmd_get(name)
    elif cmd == "PUT" and len(parts) == 3:
        cmd_put(name, int(parts[2]))
    elif cmd == "DEL":
        cmd_del(name)
    elif cmd == "VOL" and len(parts) == 2:
        volume = max(0.0, min(1.0, float(parts[1])))
        nvm[1] = int(volume * 100 + 0.5)
        apply_volume()
        send("OK\n")
    elif cmd == "SWITCH" and name in MODES:
        mode = name
        nvm[3] = MODES.index(name)
        refresh_state()
        send("OK\n")
    elif cmd == "SWAP" and name in ("0", "1"):
        swap = name == "1"
        nvm[5] = 1 if swap else 0
        switch_on = None
        check_switch()
        send("OK\n")
    elif cmd == "STATE":
        send("OK %s %s\n" % ("rechts" if switch_on else "links", mode))
    elif cmd == "COLOR" and len(parts) in (3, 4):
        b = int(parts[1]) if len(parts) == 4 else 0
        k = int(parts[-2])
        COLORS[b][k] = parse_hex(parts[-1])
        if b == bank() and looping_key != k:
            trellis.pixels[k] = base_color(k)
        send("OK\n")
    elif cmd == "UPLOAD":
        restart(True)
    elif cmd == "EXIT":
        restart(False)
    else:
        send("ERR ?\n")

def poll_usb():
    global rx
    if not data or not data.in_waiting:
        return
    rx += data.read(data.in_waiting)
    while b"\n" in rx:
        line, rx = rx.split(b"\n", 1)
        try:
            handle(line.decode().strip())
        except Exception as e:
            send("ERR %s\n" % e)
    if len(rx) > 256:
        rx = b""

# ---------- Start ----------
for i in range(16):
    trellis.activate_key(i, NeoTrellis.EDGE_RISING)
    trellis.activate_key(i, NeoTrellis.EDGE_FALLING)
    trellis.callbacks[i] = on_key

# Modeselector nur beim echten Einschalten/Reset, nicht nach einem Neustart
# durch die App oder beim Neuladen nach Dateiänderungen
app_reset = nvm[6] == 1
if app_reset:
    nvm[6] = 0
if (not UPLOAD_MODE and not app_reset and switch.value != swap
        and supervisor.runtime.run_reason == supervisor.RunReason.STARTUP):
    start_selector()
else:
    check_switch()

while True:
    check_switch()
    trellis.sync()
    poll_usb()
    time.sleep(0.02)
