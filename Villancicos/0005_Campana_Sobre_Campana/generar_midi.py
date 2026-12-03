import struct


def write_varlen(val):
    out = [val & 0x7F]
    val >>= 7
    while val > 0:
        out.append((val & 0x7F) | 0x80)
        val >>= 7
    out.reverse()
    return bytes(bytearray(out))


def build_single_track_midi(filename, events, default_bpm=116, ticks_per_beat=480, channel=0, program=52, velocity=90):
    data = bytearray()
    name_b = b"Soprano"
    data.extend(write_varlen(0) + b"\xFF\x03" + write_varlen(len(name_b)) + name_b)

    us_per_beat = int(60000000 / default_bpm)
    data.extend(write_varlen(0) + b"\xFF\x51\x03" + struct.pack(">I", us_per_beat)[1:])
    data.extend(write_varlen(0) + b"\xFF\x58\x04\x04\x02\x18\x08")
    data.extend(write_varlen(0) + bytes(bytearray([0xC0 | channel, program])))

    pending = 0
    for item in events:
        if item[0] == "TEMPO":
            us = int(60000000 / item[1])
            data.extend(write_varlen(pending) + b"\xFF\x51\x03" + struct.pack(">I", us)[1:])
            pending = 0
            continue

        note, beats = item
        ticks = int(round(beats * ticks_per_beat))
        if note is None:
            pending += ticks
        else:
            data.extend(write_varlen(pending) + bytes(bytearray([0x90 | channel, note, velocity])))
            pending = 0
            data.extend(write_varlen(ticks) + bytes(bytearray([0x80 | channel, note, 0])))

    data.extend(write_varlen(pending) + b"\xFF\x2F\x00")
    header = b"MThd" + struct.pack(">IHHH", 6, 0, 1, ticks_per_beat)
    track = b"MTrk" + struct.pack(">I", len(data)) + bytes(data)
    with open(filename, "wb") as f:
        f.write(header + track)


intro = [("TEMPO", 116), (None, 1.0), (64, 1.0), (62, 4.0), (None, 1.0), (64, 1.0), (62, 4.0), (None, 1.0), (64, 1.0), (62, 2.0)]

estrofa = [
    (67, 1.0), (67, 0.5), (67, 0.5), (67, 1.0), (65, 0.5), (67, 0.5),
    (69, 1.5), (65, 1.5), (62, 1.0),
    (None, 1.0), (67, 0.5), (67, 0.5), (67, 1.0), (65, 0.5), (67, 0.5),
    (69, 0.5), (72, 0.5), (69, 3.0),
    (None, 1.0), (69, 0.5), (69, 0.5), (70, 1.0), (69, 0.5), (67, 0.5),
    (69, 0.5), (72, 0.5), (69, 3.0),
    (None, 1.0), (69, 0.5), (69, 0.5), (70, 1.0), (69, 0.5), (67, 0.5),
    (65, 0.5), (69, 0.5), (67, 2.0), (74, 1.0),
    (71, 2.0), (None, 0.5), (67, 0.5), (71, 0.5), (74, 0.5),
    (72, 2.0), (None, 0.5), (67, 0.5), (72, 0.5), (76, 0.5),
    (74, 0.5), (76, 0.5), (74, 1.0), ("TEMPO", 96), (72, 0.5), (71, 0.5), (72, 0.5), (74, 0.5),
    ("TEMPO", 84), (72, 3.0), (None, 1.0),
]

coplas_cuerpo = [
    ("TEMPO", 116),
    (67, 1.0), (67, 0.5), (67, 0.5), (69, 1.5), (67, 0.5),
    (67, 1.5), (65, 0.5), (69, 0.5), (72, 0.5), (70, 1.0),
    (None, 1.0), (69, 1.0), (67, 1.0), (65, 1.0),
]

casilla_1 = [(67, 1.0), (69, 0.5), (67, 0.5), (65, 0.5), (64, 0.5), (62, 1.0)]

casilla_2_y_final = [
    (67, 1.0), (69, 0.5), (67, 0.5), (65, 0.5), (64, 0.5), (74, 1.0),
    (71, 2.0), (None, 0.5), (67, 0.5), (71, 0.5), (74, 0.5),
    (72, 2.0), (None, 0.5), (67, 0.5), (72, 0.5), (76, 0.5),
    (74, 0.5), (76, 0.5), (74, 1.0), ("TEMPO", 96), (72, 0.5), (71, 0.5), (72, 0.5), (74, 0.5),
    ("TEMPO", 84), (72, 3.0), (None, 1.0),
]

coda = [
    ("TEMPO", 116),
    (None, 2.0), (64, 1.0), (62, 3.0),
    ("TEMPO", 92), (None, 1.0), (64, 1.0), (62, 3.0),
    ("TEMPO", 72), (None, 1.0), (64, 1.0), (62, 3.0),
]

soprano_completa = intro + estrofa + coplas_cuerpo + casilla_1 + coplas_cuerpo + casilla_2_y_final + intro + estrofa + coda

build_single_track_midi("soprano-campana-sobre-campana.mid", soprano_completa)
print("Archivo generado: soprano-campana-sobre-campana.mid")