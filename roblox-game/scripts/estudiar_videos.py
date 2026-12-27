#!/usr/bin/env python3
"""Busca videos de YouTube por tema y guarda sus transcripciones en estudio/.

Uso:
  pip install yt-dlp youtube-transcript-api
  python scripts/estudiar_videos.py              # 20 videos entre todos los temas
  python scripts/estudiar_videos.py --solo-lista # solo la lista, sin transcripciones
"""
import argparse
import re
import sys
import time
from pathlib import Path

TEMAS = {
    "desarrollo": "roblox game design tips developer",
    "retencion": "roblox player retention developers",
    "ciclos": "roblox gameplay loop core loop game design",
    "interfaz": "roblox UI design tutorial developer",
    "monetizacion": "roblox monetization game passes developer products strategy",
    "diversion": "what makes a roblox game fun game design",
}


def buscar(consulta):
    from yt_dlp import YoutubeDL

    opciones = {"extract_flat": True, "quiet": True, "no_warnings": True}
    with YoutubeDL(opciones) as ydl:
        entradas = ydl.extract_info(f"ytsearch20:{consulta}", download=False)["entries"]
    utiles = [v for v in entradas if v and 150 < (v.get("duration") or 0) < 4000]
    return sorted(utiles, key=lambda v: v.get("view_count") or 0, reverse=True)


def elegir(por_tema, total):
    """Reparte el cupo entre temas, por vistas y sin repetir videos."""
    elegidos, vistos = [], set()
    colas = {tema: list(videos) for tema, videos in por_tema.items()}
    while len(elegidos) < total and any(colas.values()):
        for tema, cola in colas.items():
            while cola and cola[0]["id"] in vistos:
                cola.pop(0)
            if cola and len(elegidos) < total:
                video = cola.pop(0)
                vistos.add(video["id"])
                elegidos.append((tema, video))
    return elegidos


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--total", type=int, default=20)
    ap.add_argument("--solo-lista", action="store_true")
    ap.add_argument("--salida", type=Path, default=Path(__file__).parent.parent / "estudio")
    args = ap.parse_args()

    elegidos = elegir({t: buscar(q) for t, q in TEMAS.items()}, args.total)
    args.salida.mkdir(parents=True, exist_ok=True)
    lista = ["# Videos para estudiar", ""]
    for tema, v in elegidos:
        lista.append(
            f"- [{tema}] {v['title']} ({v.get('channel')}, {v.get('view_count') or 0:,} vistas) "
            f"https://www.youtube.com/watch?v={v['id']}"
        )
    (args.salida / "LISTA.md").write_text("\n".join(lista) + "\n", encoding="utf-8")
    print(f"{len(elegidos)} videos en {args.salida / 'LISTA.md'}")
    if args.solo_lista:
        return 0

    from youtube_transcript_api import IpBlocked, RequestBlocked, YouTubeTranscriptApi

    api, guardados = YouTubeTranscriptApi(), 0
    for tema, v in elegidos:
        try:
            texto = " ".join(s.text for s in api.fetch(v["id"], languages=["en", "es"]))
        except (IpBlocked, RequestBlocked):
            print("YouTube bloqueó esta conexión. Prueba más tarde o desde tu casa.", file=sys.stderr)
            break
        except Exception as e:
            print(f"Sin transcripción: {v['title']} ({type(e).__name__})", file=sys.stderr)
            continue
        nombre = re.sub(r"[^\w-]+", "-", v["title"]).strip("-")[:60]
        (args.salida / f"{tema}_{nombre}_{v['id']}.md").write_text(
            f"# {v['title']}\n\nhttps://www.youtube.com/watch?v={v['id']}\n\n{texto}\n", encoding="utf-8"
        )
        guardados += 1
        time.sleep(2)
    print(f"{guardados} de {len(elegidos)} transcripciones guardadas")
    return 0 if guardados else 1


if __name__ == "__main__":
    sys.exit(main())
