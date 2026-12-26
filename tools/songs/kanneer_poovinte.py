"""Kanneer Poovinte: 5/8 accompaniment.

Positions and lengths count beats of the time signature (eighth notes in 5/8).
The second bar starts at 5. Pitched parts are written for a C chord.
"""
OPEN, MID = 24, 25                      # baya (deep drum), Tabla Kit 1
NA, TIN, TI1, TI2 = 64, 65, 67, 68      # tabla strokes tuned to E
C, G = 36, 43


def tabla(*hits):                       # (position, note, velocity)
    return [(p, n, v, .45) for p, n, v in hits]


def pick(bar, v):
    return [(bar + p, n, q + v, 1.6 if p < 4 else .9)
            for p, n, q in ((0, 55, 62), (1, 60, 44), (2, 64, 58), (3, 60, 44), (4, 67, 56))]


def strum(bar, v):
    return [(bar + p + i * .05, n, q + v, length) for p, q, length in ((0, 66, 1.7), (2, 60, 1.7), (4, 56, .8))
            for i, n in enumerate((55, 60, 64, 67))]


def pad(bar, v, length=4.8):
    return [(bar, n, v, length) for n in (60, 64, 67)]


BASS_A = [(0, C, 84, 1.7), (2, G, 66, 1.7), (5, C, 76, 1.5), (7, G, 64, 1.7)]
BASS_B = [(0, C, 88, 1.7), (2, G, 74, 1.7), (5, C, 80, 1.5), (7, G, 72, 1.7)]

FULL = {                                # section: (bars, parts)
    "Main A": (2, {
        "tabla": tabla((0, OPEN, 116), (0, NA, 104), (1, TI1, 46), (2, NA, 88), (2, MID, 58), (3, TI2, 46),
                       (4, TIN, 66), (4, MID, 64), (5, MID, 86), (5, NA, 100), (7, NA, 94), (7, MID, 62),
                       (8, TI1, 70), (9, TIN, 86)),
        "bass": BASS_A, "guitar": pick(0, 0) + pick(5, -4), "strings": pad(0, 58) + pad(5, 54)}),
    "Main B": (2, {
        "tabla": tabla((0, OPEN, 118), (0, NA, 106), (1, TIN, 84), (2, NA, 96), (2, MID, 74), (3, TIN, 88),
                       (4, TI1, 44), (5, OPEN, 92), (5, NA, 102), (6, TI1, 72), (7, NA, 98), (7, MID, 76),
                       (8, TIN, 90), (9, TI2, 48)),
        "bass": BASS_B, "guitar": strum(0, 4) + strum(5, 0), "strings": pad(0, 68) + pad(5, 64)}),
    "Fill In AA": (1, {
        "tabla": tabla((0, OPEN, 112), (0, NA, 102), (1, TI1, 78), (1.5, TI2, 66), (2, NA, 96), (2, MID, 74),
                       (3, TI1, 84), (3.5, TI2, 74), (4, TIN, 98), (4, MID, 82)),
        "bass": BASS_A[:2], "guitar": pick(0, 2), "strings": pad(0, 58)}),
    "Fill In BB": (1, {
        "tabla": tabla((0, OPEN, 114), (0, NA, 104), (1, NA, 86), (2, MID, 84), (2, NA, 98), (2.5, TI1, 74),
                       (3, NA, 94), (3.5, TI2, 76), (4, OPEN, 98), (4, TIN, 102), (4.5, TI1, 80)),
        "bass": BASS_B[:2], "guitar": strum(0, 6), "strings": pad(0, 68)}),
    "Intro B": (2, {
        "tabla": tabla((0, NA, 84), (2, NA, 90), (4, TIN, 74), (5, MID, 84), (5, NA, 98), (7, NA, 94),
                       (7, MID, 66), (8, TI1, 80), (8.5, TI2, 72), (9, OPEN, 94), (9, TIN, 98))}),
    "Ending B": (2, {
        "tabla": tabla((0, OPEN, 114), (0, NA, 104), (2, NA, 94), (2, MID, 70), (3, TI1, 78), (3.5, TI2, 70),
                       (4, TIN, 94), (4, MID, 80), (5, OPEN, 118), (5, NA, 112)),
        "bass": [(0, C, 82, 1.7), (2, G, 70, 1.7), (5, C, 86, 3)],
        "guitar": pick(0, 0) + strum(5, 4)[:4], "strings": pad(0, 60) + pad(5, 62, 4.5)}),
}
SIMPLE = {name: (bars, {k: v for k, v in parts.items() if k in ("tabla", "bass")})
          for name, (bars, parts) in FULL.items()}

STYLES = {                              # tempo counts quarter notes, as the keyboard displays it
    "Kanneer.sty": {"name": "Kanneer", "time_signature": (5, 8), "tempo": 121, "sections": SIMPLE},
    "Kanneer2.sty": {"name": "Kanneer2", "time_signature": (5, 8), "tempo": 121, "sections": FULL},
}
