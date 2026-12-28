"""Teamnamen uit het programma en de ledenlijst op één sleutel brengen."""
import re


def sleutel(naam, uitzonderingen=None):
    """'M16-1*' en 'MU16-1' geven allebei '16-1'; 'MSE-1' geeft 'SE-1'."""
    if not naam:
        return ""
    naam = str(naam).strip()
    for van, naar in (uitzonderingen or {}).items():
        if naam.casefold() == van.casefold():
            naam = naar
            break
    kaal = re.sub(r"[*\s]", "", naam).upper()
    m = re.fullmatch(r"[MVXG]?U?(\d{1,2})-?(\d+)", kaal)
    if m:
        return f"{int(m[1])}-{int(m[2])}"
    m = re.fullmatch(r"[MVXG]?SE-?(\d+)", kaal)
    if m:
        return f"SE-{int(m[1])}"
    return kaal
