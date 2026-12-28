"""Klein venster dat de app draait; het pictogram op Windows opent dit.

Sluiten van het venster (of geforceerd stoppen) beëindigt ook de server, want die
draait in hetzelfde proces. pythonw heeft geen uitvoer; die gaat naar het logbestand.
"""
import argparse
import os
import sys
import threading
import webbrowser
from pathlib import Path

from . import start as S


def toon_melding(tekst):
    import tkinter
    from tkinter import messagebox
    wortel = tkinter.Tk()
    wortel.withdraw()
    messagebox.showerror("Takenindeling", tekst)
    wortel.destroy()


def _maak_server(poort, data):
    from werkzeug.serving import make_server

    from . import config as C
    from .dienst import Dienst
    from .opslag import Opslag
    from .web import maak_app
    return make_server("127.0.0.1", poort, maak_app(Dienst(C.laad(), Opslag(data))), threaded=True)


def _uitvoer_naar(log):
    if sys.stdout is None or sys.stderr is None:
        log.parent.mkdir(parents=True, exist_ok=True)
        uit = open(log, "w", encoding="utf-8", buffering=1)
        sys.stdout = sys.stdout or uit
        sys.stderr = sys.stderr or uit


def main(argv=None, openen=webbrowser.open, melding=toon_melding, bij_venster=None, log=S.LOG):
    p = argparse.ArgumentParser(description="Takenindeling in een venster")
    p.add_argument("--poort", type=int, default=S.POORT)
    p.add_argument("--data", default=str(S.DATA))
    a = p.parse_args(argv)
    url = S.adres(a.poort)
    status = S.poortstatus(a.poort)
    if status == "eigen":
        openen(url)
        return
    if status == "bezet":
        melding(f"Poort {a.poort} is in gebruik door een ander programma.\n\n"
                "Draait er nog een eerder gestarte Takenindeling in de terminal, "
                "stop die dan eerst met Ctrl+C.")
        return
    try:
        _uitvoer_naar(Path(log))
        import tkinter
        server = _maak_server(a.poort, a.data)
    except (Exception, SystemExit) as e:
        melding(f"Takenindeling kan niet starten.\n\n{e}")
        return
    threading.Thread(target=server.serve_forever, daemon=True).start()
    S.open_als_klaar(a.poort, openen=openen)

    wortel = tkinter.Tk()
    wortel.title("Takenindeling")
    wortel.resizable(False, False)
    if os.name == "nt":
        wortel.iconbitmap(str(Path(__file__).parent / "pictogram" / "takenindeling.ico"))
    tkinter.Label(wortel, text="Takenindeling draait.\nSluit dit venster om te stoppen.",
                  padx=30, pady=16).pack()
    knoppen = tkinter.Frame(wortel, pady=12)
    knoppen.pack()
    tkinter.Button(knoppen, text="Openen", width=12, command=lambda: openen(url)).pack(side="left", padx=6)
    tkinter.Button(knoppen, text="Afsluiten", width=12, command=wortel.destroy).pack(side="left", padx=6)
    if bij_venster:
        bij_venster(wortel)
    wortel.mainloop()
    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
