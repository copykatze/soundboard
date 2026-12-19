# NeoTrellis Soundboard
# Schalter an Pin 5:
#   Stellung A = normal: Taste spielt den Sound einmal
#   Stellung B = Loop:   Taste startet Endlosschleife, nochmal drücken stoppt
# Sound-App (USB): Sounds anhören, hochladen, löschen.
#   Im Upload-Modus leuchten leere Tasten schwach blau.
#   Reset-Knopf drücken = zurück zum normalen Modus.
import os, time, json, board, busio, digitalio, audiobusio, audiocore, audiomixer
import storage, microcontroller, usb_cdc
from adafruit_neotrellis.neotrellis import NeoTrellis

SOUND_DIR = "/sounds"
UPLOAD_MODE = not storage.getmount("/").readonly

i2c = busio.I2C(board.SCL, board.SDA)
trellis = NeoTrellis(i2c)
trellis.pixels.brightness = 0.25

audio = audiobusio.I2SOut(board.D1, board.D10, board.D11)

# Lautstärke aus /sounds/settings.json (wird von der App gesetzt), 0.0 - 1.0
VOLUME = 0.8
try:
    with open(SOUND_DIR + "/settings.json") as f:
        VOLUME = max(0.0, min(1.0, float(json.load(f).get("volume", VOLUME))))
except (OSError, ValueError):
    pass

mixer = audiomixer.Mixer(voice_count=1, sample_rate=22050, channel_count=1,
                         bits_per_sample=16, samples_signed=True, buffer_size=4096)
mixer.voice[0].level = VOLUME
audio.play(mixer)
direct = False  # True, wenn eine WAV in anderem Format ohne Mixer läuft

switch = digitalio.DigitalInOut(board.D5)
switch.switch_to_input(pull=digitalio.Pull.UP)

data = usb_cdc.data
if data:
    data.timeout = 0.05

COLORS = [(255,0,0),(255,80,0),(255,200,0),(0,255,0),
          (0,255,120),(0,200,255),(0,0,255),(120,0,255),
          (255,0,200),(255,0,80),(255,120,120),(120,255,120),
          (120,120,255),(255,255,120),(120,255,255),(255,120,255)]
WHITE = (255, 255, 255)
EMPTY_UPLOAD = (0, 0, 25)

if UPLOAD_MODE:
    try:
        os.mkdir(SOUND_DIR)
    except OSError:
        pass

def read_files():
    try:
        return os.listdir(SOUND_DIR)
    except OSError:
        return []

files = read_files()
current_file = None
looping_key = None
loop_mode = None

def dim(c):
    return (c[0] // 6, c[1] // 6, c[2] // 6)

def has_sound(n):
    return ("%d.wav" % n) in files

def base_color(n):
    if UPLOAD_MODE:
        return COLORS[n] if has_sound(n) else EMPTY_UPLOAD
    return dim(COLORS[n]) if loop_mode else COLORS[n]

def show_colors():
    for i in range(16):
        trellis.pixels[i] = base_color(i)
    if looping_key is not None:
        trellis.pixels[looping_key] = WHITE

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
    global current_file, direct
    if not has_sound(n):
        return False
    stop_audio()
    current_file = open(SOUND_DIR + "/%d.wav" % n, "rb")
    wave = audiocore.WaveFile(current_file)
    if wave.sample_rate == 22050 and wave.channel_count == 1 and wave.bits_per_sample == 16:
        mixer.voice[0].play(wave, loop=loop)
    else:
        # fremdes Format: ohne Lautstärkeregelung abspielen
        audio.stop()
        audio.play(wave, loop=loop)
        direct = True
    return True

def on_key(event):
    global looping_key
    n = event.number
    if loop_mode and not UPLOAD_MODE:
        if event.edge != NeoTrellis.EDGE_RISING:
            return
        if looping_key == n:
            stop_audio()
        elif play(n, loop=True):
            looping_key = n
            trellis.pixels[n] = WHITE
    else:
        if event.edge == NeoTrellis.EDGE_RISING:
            trellis.pixels[n] = WHITE
            play(n)
        elif event.edge == NeoTrellis.EDGE_FALLING:
            trellis.pixels[n] = base_color(n)

def check_switch():
    global loop_mode
    new_mode = not switch.value
    if new_mode != loop_mode:
        loop_mode = new_mode
        stop_audio()
        show_colors()

# ---------- Dateiserver für die Sound-App ----------
rx = b""

def send(s):
    data.write(s.encode() if isinstance(s, str) else s)

def valid_name(name):
    if name in ("labels.json", "settings.json"):
        return True
    if name.endswith(".wav") and name[:-4].isdigit():
        return 0 <= int(name[:-4]) < 16
    return False

def slot_of(name):
    if name.endswith(".wav"):
        return int(name[:-4])
    return None

def free_bytes():
    st = os.statvfs("/")
    return st[0] * st[3]

def file_size(path):
    try:
        return os.stat(path)[6]
    except OSError:
        return 0

def cmd_list():
    send("OK %d %s\n" % (free_bytes(), "upload" if UPLOAD_MODE else "normal"))
    for name in read_files():
        if valid_name(name):
            send("%s %d\n" % (name, file_size(SOUND_DIR + "/" + name)))
    send("END\n")

def cmd_get(name):
    path = SOUND_DIR + "/" + name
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

def cmd_put(name, size):
    global rx, files
    if not UPLOAD_MODE:
        send("ERR readonly\n")
        return
    path = SOUND_DIR + "/" + name
    if size > free_bytes() + file_size(path) - 4096:
        send("ERR voll\n")
        return
    stop_audio()
    n = slot_of(name)
    if n is not None:
        trellis.pixels[n] = (255, 180, 0)
    tmp = SOUND_DIR + "/_tmp"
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
    files = read_files()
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
    files = read_files()
    n = slot_of(name)
    if n is not None:
        trellis.pixels[n] = base_color(n)
    send("OK\n")

def restart(upload):
    send("OK\n")
    stop_audio()
    for i in range(16):
        trellis.pixels[i] = (0, 0, 0)
    time.sleep(0.3)
    microcontroller.nvm[0] = 1 if upload else 0
    microcontroller.reset()

def handle(line):
    parts = line.split()
    if not parts:
        return
    cmd = parts[0]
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

if UPLOAD_MODE:
    loop_mode = False
    show_colors()
else:
    check_switch()

while True:
    if not UPLOAD_MODE:
        check_switch()
    trellis.sync()
    poll_usb()
    time.sleep(0.02)
