"""Start de app: python -m taken"""
import argparse
import sys

from . import config as C
from . import start as S
from .dienst import Dienst
from .opslag import Opslag
from .web import maak_app


def argumenten(argv=None):
    p = argparse.ArgumentParser(description="Takenindeling")
    p.add_argument("--poort", type=int, default=S.POORT)
    p.add_argument("--data", default=str(S.DATA))
    p.add_argument("--geen-browser", action="store_true")
    p.add_argument("--ouder", type=int, help="stop als dit proces verdwijnt (voor de Mac-app)")
    return p.parse_args(argv)


def main(argv=None):
    a = argumenten(argv)
    url = S.adres(a.poort)
    status = S.poortstatus(a.poort)
    if status == "eigen":
        print(f"Takenindeling draait al op {url}")
        if not a.geen_browser:
            S.webbrowser.open(url)
        return
    if status == "bezet":
        sys.exit(f"Poort {a.poort} is in gebruik door een ander programma "
                 "(of door een eerder gestarte Takenindeling: stop die eerst)")
    app = maak_app(Dienst(C.laad(), Opslag(a.data)))
    if a.ouder:
        S.bewaak_ouder(a.ouder)
    print(f"Takenindeling draait op {url} (stoppen met Ctrl+C)", flush=True)
    if not a.geen_browser:
        S.open_als_klaar(a.poort)
    app.run(host="127.0.0.1", port=a.poort, threaded=True)


if __name__ == "__main__":
    main()
