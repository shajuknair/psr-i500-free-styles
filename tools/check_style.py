"""Check the structure of PSR-I500 style files (.sty, SFF1).

Usage:  python tools/check_style.py FILE.sty [MORE.sty ...]
Needs:  pip install mido

A pass means the file is well formed. Only a real keyboard can confirm the sound.
"""
import io
import struct
import sys

import mido

NEEDED = {"Main A", "Main B", "Fill In AA", "Fill In BB", "Intro B", "Ending B"}


def chunks(data):
    pos, found = 0, []
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("broken chunk header")
        size = struct.unpack(">I", data[pos + 4:pos + 8])[0]
        if pos + 8 + size > len(data):
            raise ValueError("a chunk is longer than the file")
        found.append((data[pos:pos + 4], data[pos + 8:pos + 8 + size]))
        pos += 8 + size
    return found


def check(data):
    """Return (time signature, list of problems)."""
    problems = []
    parts = chunks(data)
    if [k for k, _ in parts][:3] != [b"MThd", b"MTrk", b"CASM"]:
        return None, ["not a Yamaha style: no CASM block (a renamed MIDI file?)"]
    if parts[0][1][:4] != b"\0\0\0\1":
        problems.append("not MIDI format 0 with one track")
    midi = mido.MidiFile(file=io.BytesIO(data))
    now, markers, signature, sounding, used = 0, [], None, {}, set()
    for m in midi.tracks[0]:
        now += m.time
        if m.type == "time_signature":
            signature = (m.numerator, m.denominator)
        elif m.type == "marker":
            markers.append((m.text, now))
        elif m.type == "note_on" and m.velocity:
            used.add(m.channel)
            if (m.channel, m.note) in sounding:
                problems.append(f"note {m.note} restarts before it ends")
            sounding[m.channel, m.note] = now
        elif m.type in ("note_on", "note_off"):
            start = sounding.pop((m.channel, m.note), None)
            if start is not None and any(start < t <= now for _, t in markers):
                problems.append(f"note {m.note} crosses into another section")
    if sounding:
        problems.append("some notes never end")
    if signature is None:
        return None, problems + ["no time signature"]
    if [n for n, _ in markers[:2]] != ["SFF1", "SInt"]:
        problems.append("SFF1 and SInt markers missing")
    sections = markers[2:]
    if {n for n, _ in sections} != NEEDED:
        problems.append("sections missing or unknown")
    bar = signature[0] * midi.ticks_per_beat * 4 // signature[1]
    for i, (name, start) in enumerate(sections):
        end = sections[i + 1][1] if i + 1 < len(sections) else now
        if start % bar or (end - start) % bar or end <= start:
            problems.append(f"{name} is not a whole number of bars")
    declared = set()
    for _, body in chunks(dict(parts)[b"CASM"]):
        inner = chunks(body)
        declared |= set(inner[0][1].decode("latin-1").split(","))
        tabs = [d for k, d in inner[1:] if k == b"Ctab"]
        if any(len(d) != 27 for d in tabs):
            problems.append("a Ctab block has the wrong size")
        if not used <= {d[0] for d in tabs}:
            problems.append("a channel has no chord rule")
    if declared != NEEDED:
        problems.append("CASM sections do not match")
    return signature, problems


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    failed = False
    for path in sys.argv[1:]:
        try:
            with open(path, "rb") as f:
                signature, problems = check(f.read())
        except (ValueError, KeyError, EOFError, OSError) as error:
            signature, problems = None, [str(error)]
        failed |= bool(problems)
        print("FAIL" if problems else "PASS", path, "%d/%d" % signature if signature else "", "; ".join(problems))
    sys.exit(failed)
