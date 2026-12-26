"""Build Yamaha PSR-I500 style files (.sty, SFF1) from a song definition.

Usage:  python tools/build_style.py tools/songs/kanneer_poovinte.py OUTPUT_FOLDER
Needs:  pip install mido
"""
import io
import os
import runpy
import struct
import sys

import mido

PPQ = 480
SECTIONS = ["Fill In AA", "Main A", "Fill In BB", "Main B", "Intro B", "Ending B"]

# channel (0-based), name, bank MSB, bank LSB, program (0-based), volume, pan, reverb, chord rule
PARTS = {
    "tabla":   (9, "Tabla", 126, 0, 115, 100, 64, 24, "drums"),
    "bass":    (10, "Bass", 0, 112, 32, 72, 64, 0, "bass"),
    "guitar":  (11, "Guitar", 0, 112, 24, 78, 46, 30, "chord"),
    "strings": (13, "Strings", 0, 112, 48, 52, 82, 45, "chord"),
}
# Chord-following rules (end of each 27-byte Ctab), the same values Yamaha's own styles use
RULES = {
    "drums": "010fff07ffffffff0002010006007f0100",
    "bass":  "010fff03ffffffff00130003031c7f0200",
    "chord": "010fff03ffffffff0002010207007f0100",
}
SYSEX = [(0, "7E7F0901"), (240, "43104C00007E00"), (360, "43104C0201000100"),
         (365, "43104C0201204100"), (370, "43104C08090702")]


def chunk(tag, data):
    return tag + struct.pack(">I", len(data)) + data


def build(style, path):
    num, den = style["time_signature"]
    step = PPQ * 4 // den                 # ticks in one beat of the time signature
    bar = num * step
    used = [k for k in PARTS if any(k in s for _, s in style["sections"].values())]
    events = []

    def add(tick, order, msg):
        events.append((tick, order, len(events), msg))

    meta = mido.MetaMessage
    add(0, 0, meta("time_signature", numerator=num, denominator=den, clocks_per_click=24))
    add(0, 0, meta("set_tempo", tempo=round(60e6 / style["tempo"])))
    add(0, 0, meta("marker", text="SFF1"))
    add(0, 0, meta("track_name", name=style["name"]))
    add(0, 0, meta("marker", text="SInt"))
    for tick, data in SYSEX:
        add(tick, 1, mido.Message("sysex", data=list(bytes.fromhex(data))))

    tick = 380

    def control(number, column):
        nonlocal tick
        for k in used:
            value = 127 if number == 11 else 0 if number == 93 else PARTS[k][column]
            add(tick, 1, mido.Message("control_change", channel=PARTS[k][0], control=number, value=value))
            tick += 2

    control(0, 2)
    control(32, 3)
    for k in used:
        add(tick, 1, mido.Message("program_change", channel=PARTS[k][0], program=PARTS[k][4]))
        tick += 2
    for number, column in ((7, 5), (10, 6), (91, 7), (93, 0), (11, 0)):
        control(number, column)
    if tick >= bar:
        raise ValueError("The setup does not fit in the first bar")

    pos = bar
    for name in SECTIONS:
        bars, parts = style["sections"][name]
        end = pos + bars * bar
        add(pos, 3, meta("marker", text=name))
        for k in used:
            for beat, note, velocity, length in parts.get(k, []):
                on = pos + round(beat * step)
                off = min(on + round(length * step), end - 1)
                add(on, 4, mido.Message("note_on", channel=PARTS[k][0], note=note, velocity=velocity))
                add(off, 2, mido.Message("note_off", channel=PARTS[k][0], note=note, velocity=64))
        pos = end

    track, now = mido.MidiTrack(), 0
    for t, _, _, msg in sorted(events, key=lambda e: e[:3]):
        track.append(msg.copy(time=t - now))
        now = t
    track.append(meta("end_of_track", time=pos - now))
    midi = mido.MidiFile(type=0, ticks_per_beat=PPQ)
    midi.tracks.append(track)
    out = io.BytesIO()
    midi.save(file=out)

    ctabs = b""
    for k in used:
        ch, label = PARTS[k][0], PARTS[k][1]
        ctabs += chunk(b"Ctab", bytes([ch]) + label.ljust(8).encode() + bytes([ch]) + bytes.fromhex(RULES[PARTS[k][8]]))
    casm = b"".join(chunk(b"CSEG", chunk(b"Sdec", names) + ctabs)
                    for names in (b"Main A,Main B,Fill In AA,Fill In BB", b"Intro B,Ending B"))
    with open(path, "wb") as f:
        f.write(out.getvalue() + chunk(b"CASM", casm))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    os.makedirs(sys.argv[2], exist_ok=True)
    for filename, style in runpy.run_path(sys.argv[1])["STYLES"].items():
        build(style, os.path.join(sys.argv[2], filename))
        print("built", filename)
