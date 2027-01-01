"""Riduce le recensioni ai totali della guida, in risultati/veneto.json.

Il file non contiene recensioni, utenti o nomi di ristoranti.

Uso:
    python -m veneto.analisi --db FILE
"""
import argparse
import json
from pathlib import Path

import numpy as np

from . import dati, temi

RADICE = Path(__file__).resolve().parent.parent
RISULTATI = RADICE / "risultati" / "veneto.json"

MINIMO = 50  # sotto questa soglia una quota sarebbe poco affidabile
# (etichetta, da, fino a prima di)
ATTESE = [("1-9", 1, 10), ("10-14", 10, 15), ("15-19", 15, 20), ("20-29", 20, 30), ("30-39", 30, 40),
          ("40-59", 40, 60), ("60-89", 60, 90), ("90 e più", 90, 181)]
COPERTI = [("Fino a 1,49 €", 0.01, 1.5), ("1,50-1,99 €", 1.5, 2), ("2-2,99 €", 2, 3), ("3-3,99 €", 3, 4),
           ("4 € e più", 4, 10)]
A_CONFRONTO = ("Il prezzo", "Il conto", "L'attesa")  # le voci divise per zona e per fascia
GRUPPI_LUNGHEZZA = 20


def quota(maschera, dove=None):
    """Quante volte su 100 la maschera è vera, tra le righe scelte. None se sono troppo poche."""
    scelte = maschera if dove is None else maschera[dove]
    return round(100 * float(scelte.mean()), 1) if len(scelte) >= MINIMO else None


def attese_per_lunghezza(negativa, lunghezza):
    """Per ogni recensione, la quota di negative tra quelle lunghe più o meno uguale.

    Chi stronca scrive di più, e un testo lungo tocca più argomenti: senza questo confronto ogni argomento
    sembrerebbe legato alle recensioni negative.
    """
    gruppi = np.digitize(lunghezza, np.quantile(lunghezza, np.arange(1, GRUPPI_LUNGHEZZA) / GRUPPI_LUNGHEZZA))
    return medie_di_gruppo(negativa, gruppi)


def medie_di_gruppo(valori, gruppi):
    _, indice = np.unique(gruppi, return_inverse=True)
    return (np.bincount(indice, valori) / np.bincount(indice))[indice]


def fasce(valori, negativa, limiti):
    """[[etichetta, recensioni, quota di negative], ...] per intervalli di minuti o di euro."""
    righe = []
    for etichetta, inizio, fine in limiti:
        dentro = (valori >= inizio) & (valori < fine)
        righe.append([etichetta, int(dentro.sum()), quota(negativa, dentro)])
    return righe


def analizza(database, cartella_config):
    ristoranti, recensioni = dati.leggi(database, dati.leggi_zone(cartella_config))
    elenco = temi.leggi_temi(cartella_config)

    negativa = np.array([r.negativa for r in recensioni])
    citati = np.zeros((len(elenco), len(recensioni)), bool)
    minuti, coperto = np.zeros(len(recensioni)), np.zeros(len(recensioni))
    for i, r in enumerate(recensioni):
        parole = set(temi.PAROLE.findall(r.testo))
        citati[:, i] = [t.in_testo(r.testo, parole) for t in elenco]
        minuti[i] = temi.minuti_di_attesa(r.testo) or 0
        if "coperto" in parole:
            coperto[i] = temi.prezzo_del_coperto(r.testo) or 0

    lunghezza = np.array([len(r.testo) for r in recensioni])
    locale = np.array([r.ristorante for r in recensioni])
    anno, mese = (np.array([getattr(r, campo) for r in recensioni]) for campo in ("anno", "mese"))
    zona = np.array([ristoranti[r.ristorante].zona for r in recensioni])
    fascia = np.array([ristoranti[r.ristorante].fascia or "" for r in recensioni])
    per_lunghezza, per_locale = attese_per_lunghezza(negativa, lunghezza), medie_di_gruppo(negativa, locale)

    voci = []
    for tema, m in zip(elenco, citati, strict=True):
        voci.append({
            "portata": tema.portata, "voce": tema.voce, "recensioni": int(m.sum()), "negative": quota(negativa, m),
            "stessa_lunghezza": quota(per_lunghezza, m), "stesso_locale": quota(per_locale, m),
            "fino_2016": quota(negativa, m & (anno <= 2016)), "dal_2017": quota(negativa, m & (anno >= 2017)),
            "tra_le_negative": quota(m, negativa)})

    indice = {t.voce: i for i, t in enumerate(elenco)}
    attesa = citati[indice["L'attesa"]]

    def confronto(gruppi, nomi):
        return {n: {"recensioni": int((gruppi == n).sum()), "Media": quota(negativa, gruppi == n),
                    **{v: quota(negativa, citati[indice[v]] & (gruppi == n)) for v in A_CONFRONTO}} for n in nomi}

    costa = zona == "Litorale"
    return {
        "recensioni": len(recensioni),
        "ristoranti": len(np.unique(locale)),
        "negative": int(negativa.sum()),
        "media": quota(negativa),
        "caratteri": [int(np.median(lunghezza[negativa])), int(np.median(lunghezza[~negativa]))],
        "voci": voci,
        "attese": fasce(minuti, negativa, ATTESE),
        "coperti": fasce(coperto, negativa, COPERTI),
        "zone": confronto(zona, dati.ZONE),
        "fasce": confronto(fascia, dati.FASCE.values()),
        # Quante recensioni parlano dell'attesa: in agosto, poi in primavera e in autunno.
        "attesa_sul_litorale": [quota(attesa, costa & np.isin(mese, mesi)) for mesi in ((8,), (4, 5, 9, 10))],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, required=True, help="database SQLite")
    parser.add_argument("--config", type=Path, default=RADICE / "config")
    parser.add_argument("--out", type=Path, default=RISULTATI)
    args = parser.parse_args()
    if not args.db.is_file():
        parser.error(f"{args.db} non esiste")
    risultati = analizza(args.db, args.config)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(risultati, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"Creato {args.out}: {risultati['recensioni']} recensioni ridotte a "
          f"{args.out.stat().st_size / 1e3:.0f} KB di totali")


if __name__ == "__main__":
    main()
