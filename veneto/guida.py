"""Disegna la guida in un unico file HTML, senza JavaScript, a partire dai totali.

Uso:
    python -m veneto.guida               risultati reali, in docs/index.html
    python -m veneto.guida --esempio     dati inventati, in esempio/dati/index.html (esclusa da Git)
"""
import argparse
import json
import re
from html import escape
from pathlib import Path

from . import analisi, dati, testi

RADICE = Path(__file__).resolve().parent.parent
ESEMPIO = RADICE / "esempio" / "dati"
AVVISO = '<p class="avviso"><strong>Dati inventati.</strong> Questa pagina serve solo a provare il codice.</p>'


def tondo(n):
    return "n.d." if n is None else f"{n:.0f}"


def menu(risultati):
    """Le voci divise in portate, dalla meno alla più "cara". In rosso quelle ad almeno il doppio della media."""
    portate = {}
    for v in risultati["voci"]:
        if v["negative"] is not None:
            portate.setdefault(v["portata"], []).append(v)
    blocchi = []
    for portata, voci in portate.items():
        righe = "".join(
            f'<li{" class=caro" if v["negative"] >= 2 * risultati["media"] else ""}><span>{escape(v["voce"])}</span>'
            f'<b>{tondo(v["negative"])}</b></li>' for v in sorted(voci, key=lambda v: v["negative"]))
        blocchi.append(f"<section><h2>{escape(portata)}</h2><ul>{righe}</ul></section>")
    return "\n".join(blocchi)


def tempi(risultati):
    """Una colonna per durata dell'attesa, alta quanto la quota di recensioni negative."""
    colonne = "".join(f'<li><b style="height:{q or 0}%"><span>{tondo(q)}</span></b><span>{escape(minuti)}</span></li>'
                      for minuti, _, q in risultati["attese"])
    return f'<ol class="tempi">{colonne}</ol>'


def piatti(risultati):
    """Un piatto per prezzo del coperto: la parte rossa è la quota di recensioni negative."""
    voci = "".join(f'<li><i style="--q:{q or 0}%"></i><b>{tondo(q)}</b><span>{escape(prezzo)}</span></li>'
                   for prezzo, _, q in risultati["coperti"])
    return f'<ol class="piatti">{voci}</ol>'


def tabella(risultati):
    colonne = ("Media", *analisi.A_CONFRONTO)
    testa = "".join(f'<th scope="col">{c}</th>' for c in colonne)
    corpi = []
    for titolo, gruppo in (("Zona", "zone"), ("Fascia di prezzo", "fasce")):
        righe = "".join(f'<tr><th scope="row">{nome}</th>' + "".join(f"<td>{tondo(v[c])}</td>" for c in colonne)
                        + "</tr>" for nome, v in risultati[gruppo].items())
        corpi.append(f'<tbody><tr><th class="gruppo" scope="rowgroup" colspan="{len(colonne) + 1}">{titolo}</th></tr>'
                     f"{righe}</tbody>")
    return (f"<table><caption>Recensioni negative su 100</caption><thead><tr><td></td>{testa}</tr></thead>"
            f'{"".join(corpi)}</table>')


def campione(righe):
    """Su quante recensioni si basa ogni gruppo."""
    quante = [n for _, n, _ in righe]
    return f"da {testi.intero(min(quante))} a {testi.intero(max(quante))} recensioni"


def scontrino(risultati):
    righe = [("Recensioni", testi.intero(risultati["recensioni"])),
             ("Ristoranti", testi.intero(risultati["ristoranti"])),
             ("Visite", f"{dati.PRIMO_ANNO}-{dati.ULTIMO_ANNO}"), ("Lingua", "italiano"),
             ("Con 1 o 2 stelle", testi.intero(risultati["negative"]))]
    totale = f"{risultati['media']:.1f}".replace(".", ",")
    return ("<dl>" + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in righe)
            + f'<div class="totale"><dt>Negative su 100</dt><dd>{totale}</dd></div></dl>')


def crea(risultati, esempio=False):
    web = RADICE / "web"
    parti = {
        "__CSS__": (web / "stile.css").read_text(encoding="utf-8"),
        "__AVVISO__": AVVISO if esempio else "",
        "__MENU__": menu(risultati),
        "__COLONNE__": tempi(risultati),
        "__COPERTI__": piatti(risultati),
        "__NATTESE__": campione(risultati["attese"]),
        "__NCOPERTI__": campione(risultati["coperti"]),
        "__TABELLA__": tabella(risultati),
        "__SCONTRINO__": scontrino(risultati),
        "__RECENSIONI__": testi.intero(risultati["recensioni"]),
        "__MEDIA__": tondo(risultati["media"]),
        **(testi.frasi_esempio if esempio else testi.frasi)(risultati),
    }
    return riempi((web / "template.html").read_text(encoding="utf-8"), parti)


def riempi(modello, parti):
    """Sostituisce i segnaposto in un solo passaggio, senza toccare i testi appena inseriti."""
    presenti = set(re.findall(r"__[A-Z]+__", modello))
    if presenti != parti.keys():
        raise ValueError(f"segnaposto non corrispondenti: {sorted(presenti ^ parti.keys())}")
    return re.sub(r"__[A-Z]+__", lambda m: parti[m.group()], modello)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--esempio", action="store_true", help="usa il database di esempio/genera_dati.py")
    args = parser.parse_args()
    if args.esempio:
        database, uscita = ESEMPIO / "recensioni.db", ESEMPIO / "index.html"
        if not database.is_file():
            parser.error("prima va eseguito: python esempio/genera_dati.py")
        risultati = analisi.analizza(database, RADICE / "config")
    else:
        uscita = RADICE / "docs" / "index.html"
        risultati = json.loads(analisi.RISULTATI.read_text(encoding="utf-8"))
    uscita.parent.mkdir(parents=True, exist_ok=True)
    uscita.write_text(crea(risultati, args.esempio), encoding="utf-8", newline="\n")
    print(f"Creata {uscita} ({uscita.stat().st_size / 1e3:.0f} KB)")


if __name__ == "__main__":
    main()
