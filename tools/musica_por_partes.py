#!/usr/bin/env python3
"""musica_por_partes.py - música de fondo que cambia según el ánimo de cada parte de la historia.

PASO 1 - preparar: convierte tu historia en un archivo para MoneyPrinterTurbo (sin música)
    python tools/musica_por_partes.py preparar historias/mi_cuento.txt

PASO 2 - generar el video con MoneyPrinterTurbo (lo imprime el paso 1)

PASO 3 - mezclar: pone la música por partes sobre el video terminado
    python tools/musica_por_partes.py mezclar <carpeta de la tarea de MPT> historias/mi_cuento.secciones.json

FORMATO DE LA HISTORIA (archivo .txt en UTF-8):
    titulo: El dragón que tenía miedo a la oscuridad
    clips: dragon, dark cave, candle light, forest night
    voz: es-MX-JorgeNeural-Male          (opcional)

    [música: calma] Había una vez un dragón enorme...
    [música: comico] Pero tenía un secreto ridículo...

Las marcas [música: X] usan la carpeta musica/X (o otra con --musica <carpeta>). Las pausas de MPT ([pausa: 0.5s]) también funcionan.
"""
import json, os, random, re, subprocess, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUSICA = os.path.join(RAIZ, "musica")
AUDIO_EXT = (".mp3", ".m4a", ".wav", ".ogg", ".flac", ".aac")

TAG_MUSICA = re.compile(r"\[\s*m[uú]sica\s*:\s*([^\]]+?)\s*\]", re.I)
TAG_PAUSA = re.compile(r"[\[\(]\s*(?:pause|pausa|silence|silencio)[^\]\)]*[\]\)]", re.I)


def sin_acentos(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def carpeta(animo):
    return re.sub(r"[^a-z0-9_-]", "", sin_acentos(animo.lower()).replace(" ", "_"))


def palabras(t):
    return re.findall(r"[a-z0-9ñ]+", sin_acentos(TAG_PAUSA.sub(" ", t).lower()))


# ---------------------------------------------------------------- preparar
def preparar(ruta, salida=None):
    raw = open(ruta, encoding="utf-8-sig").read()
    meta, cuerpo = {}, []
    for linea in raw.splitlines():
        m = re.match(r"^\s*(titulo|título|clips|voz)\s*:\s*(.+)$", linea, re.I)
        if m and not cuerpo:
            meta[sin_acentos(m.group(1).lower())] = m.group(2).strip()
        else:
            cuerpo.append(linea)
    texto = " ".join(" ".join(cuerpo).split())
    if not TAG_MUSICA.search(texto):
        sys.exit("La historia no tiene ninguna marca [música: ...]. Pon al menos una al principio.")

    # Partir en secciones por marca de música
    secciones, pos, animo = [], 0, None
    for m in TAG_MUSICA.finditer(texto):
        if animo is not None or texto[pos:m.start()].strip():
            secciones.append({"animo": animo or carpeta(m.group(1)), "texto": texto[pos:m.start()].strip()})
        animo, pos = carpeta(m.group(1)), m.end()
    secciones.append({"animo": animo, "texto": texto[pos:].strip()})
    secciones = [s for s in secciones if s["texto"]]

    guion = " ".join(s["texto"] for s in secciones)
    total = len(palabras(guion))
    idx = 0
    for s in secciones:
        s["palabra_inicio"] = idx
        idx += len(palabras(s["texto"]))

    faltan = [s["animo"] for s in secciones if not _pistas(s["animo"])]
    base = os.path.splitext(ruta)[0]
    salida = salida or base + ".mpt.json"
    tarea = {
        "video_subject": meta.get("titulo", os.path.basename(base)),
        "video_script": guion,
        "video_terms": [t.strip() for t in meta.get("clips", "").split(",") if t.strip()] or None,
        "video_aspect": "9:16",
        "video_source": "pixabay",
        "video_concat_mode": "sequential",
        "video_clip_duration": 4,
        "video_language": "es",
        "bgm_type": "",
        "bgm_volume": 0.0,
        "subtitle_enabled": True,
        "subtitle_position": "custom",
        "custom_position": 70.0,
    }
    if meta.get("voz"):
        tarea["voice_name"] = meta["voz"]
    if not tarea["video_terms"]:
        del tarea["video_terms"]
        print("  aviso: sin línea 'clips:', MPT usará su LLM para elegir los clips.")
    json.dump([tarea], open(salida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sec_path = base + ".secciones.json"
    json.dump({"total_palabras": total, "secciones": secciones},
              open(sec_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"\n  {len(secciones)} partes, {total} palabras (~{total / 150 * 60:.0f} s)")
    for s in secciones:
        print(f"    [{s['animo']:<9}] {s['texto'][:60]}...")
    if total / 150 * 60 > 58:
        print("  aviso: puede pasar de 60 s, el límite de un Short. Recorta o revisa la duración real.")
    if faltan:
        print(f"\n  FALTA MÚSICA en: {', '.join(sorted(set(faltan)))}  (carpetas en {MUSICA})")
    print(f"\n  MPT:      {salida}\n  Partes:   {sec_path}\n")
    print("  Siguiente paso:\n    cd C:\\MPT\\MoneyPrinterTurbo")
    print(f"    C:\\MPT\\lib\\python\\python.exe cli.py --batch-file \"{os.path.abspath(salida)}\"\n")


# ---------------------------------------------------------------- mezclar
def _pistas(animo):
    d = os.path.join(MUSICA, animo)
    if not os.path.isdir(d):
        return []
    return sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith(AUDIO_EXT))


def _srt(path):
    cues = []
    bloques = re.split(r"\n\s*\n", open(path, encoding="utf-8-sig").read().strip())
    for b in bloques:
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->", b)
        if not m:
            continue
        t = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000
        texto = " ".join(l for l in b.splitlines() if "-->" not in l and not l.strip().isdigit())
        cues.append((t, len(palabras(texto))))
    return cues


def _duracion(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path], capture_output=True, text=True)
    return float(out.stdout.strip())


def mezclar(tarea, sec_path, volumen=0.3, salida=None, semilla=None):
    video = next((os.path.join(tarea, f) for f in ("final-1.mp4", "combined-1.mp4")
                  if os.path.exists(os.path.join(tarea, f))), None)
    voz = os.path.join(tarea, "audio.mp3")
    srt = os.path.join(tarea, "subtitle.srt")
    for p in (video, voz, srt):
        if not p or not os.path.exists(p):
            sys.exit(f"No encuentro {p or 'final-1.mp4'} en {tarea}")
    data = json.load(open(sec_path, encoding="utf-8"))
    secs, total = data["secciones"], data["total_palabras"]
    cues = _srt(srt)
    total_cues = sum(n for _, n in cues) or 1
    D = _duracion(video)

    # Tiempo de inicio de cada parte: la frase de subtítulo donde cae su primera palabra
    inicios = []
    for s in secs:
        objetivo = s["palabra_inicio"] * total_cues / max(total, 1)
        acc, t0 = 0, cues[0][0] if cues else 0.0
        for t, n in cues:
            if acc + n > objetivo:
                t0 = t
                break
            acc += n
        inicios.append(0.0 if s is secs[0] else t0)

    rnd = random.Random(semilla if semilla is not None else os.path.basename(sec_path))
    elegidas, previa = [], None
    for s in secs:
        pistas = _pistas(s["animo"])
        if not pistas:
            sys.exit(f"La carpeta musica/{s['animo']} está vacía. Pon al menos una canción ahí.")
        opciones = [p for p in pistas if p != previa] or pistas
        previa = rnd.choice(opciones)
        elegidas.append(previa)

    XF = 1.5  # segundos de transición entre canciones
    args = ["ffmpeg", "-y", "-v", "error", "-i", video, "-i", voz]
    filtros, etiquetas = [], []
    for i, (s, pista) in enumerate(zip(secs, elegidas)):
        ini = inicios[i]
        fin = inicios[i + 1] if i + 1 < len(secs) else D
        a = max(0.0, ini - (XF / 2 if i else 0))
        b = min(D, fin + (XF / 2 if i + 1 < len(secs) else 0))
        dur = max(0.5, b - a)
        fi = 1.0 if i == 0 else XF
        fo = 2.0 if i + 1 == len(secs) else XF
        args += ["-stream_loop", "-1", "-i", pista]
        k = i + 2
        ms = int(a * 1000)
        filtros.append(
            f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d={min(fi, dur / 2):.2f},afade=t=out:st={max(0, dur - fo):.3f}:d={min(fo, dur / 2):.2f},"
            f"volume={volumen},adelay={ms}|{ms}[m{i}]")
        etiquetas.append(f"[m{i}]")
    filtros.append(f"{''.join(etiquetas)}amix=inputs={len(etiquetas)}:normalize=0:duration=longest[musica]")
    filtros.append("[1:a]aresample=44100,aformat=channel_layouts=stereo,asplit=2[voz][guia]")
    # La música baja sola cuando hay voz (ducking) y vuelve a subir en las pausas
    filtros.append("[musica][guia]sidechaincompress=threshold=0.03:ratio=6:attack=30:release=500[bajo]")
    filtros.append("[voz][bajo]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[aout]")

    salida = salida or os.path.join(RAIZ, "videos",
                                    os.path.basename(sec_path).replace(".secciones.json", "") + ".mp4")
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    args += ["-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[aout]",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{D:.3f}", salida]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg falló:\n" + r.stderr[-1500:])
    print(f"\n  {D:.1f} s de video, {len(secs)} cambios de música\n")
    for i, (s, p) in enumerate(zip(secs, elegidas)):
        print(f"    {inicios[i]:6.1f}s  [{s['animo']:<9}] {os.path.basename(p)}")
    print(f"\n  Listo: {salida}\n")


def main():
    global MUSICA
    a = sys.argv[1:]
    if "--musica" in a:
        MUSICA = os.path.abspath(a[a.index("--musica") + 1])
    if len(a) >= 2 and a[0] == "preparar":
        preparar(a[1], a[a.index("--salida") + 1] if "--salida" in a else None)
    elif len(a) >= 3 and a[0] == "mezclar":
        vol = float(a[a.index("--volumen") + 1]) if "--volumen" in a else 0.3
        sal = a[a.index("--salida") + 1] if "--salida" in a else None
        sem = int(a[a.index("--semilla") + 1]) if "--semilla" in a else None
        mezclar(a[1], a[2], vol, sal, sem)
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
