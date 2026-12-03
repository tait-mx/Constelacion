import mido

archivo_entrada = "Feliz_Navidad_melodia_204.mid"
archivo_salida = "Feliz_Navidad_melodia_102.mid"
nuevo_bpm = 102

mid = mido.MidiFile(archivo_entrada)
nuevo_mid = mido.MidiFile(type=mid.type, ticks_per_beat=mid.ticks_per_beat)

for track in mid.tracks:
    nueva_track = mido.MidiTrack()
    for msg in track:
        copia = msg.copy()
        # Divide el tiempo delta entre 2 para que a la mitad del BPM suene igual
        copia.time = int(round(copia.time / 2))

        # Si hay un evento de tempo, lo ajusta a 102 BPM
        if copia.type == "set_tempo":
            copia.tempo = mido.bpm2tempo(nuevo_bpm)

        nueva_track.append(copia)
    nuevo_mid.tracks.append(nueva_track)

nuevo_mid.save(archivo_salida)
print(f"Listo: {archivo_salida} guardado a {nuevo_bpm} BPM.")