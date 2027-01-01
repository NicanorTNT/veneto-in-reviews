"""Legge dal database i ristoranti e le loro recensioni in italiano.

Il database SQLite ha due tabelle, `luoghi` e `recensioni`. La colonna `copia` vale 1 quando la stessa
recensione era già stata raccolta: le copie non vengono lette.
"""
import csv
import sqlite3
from pathlib import Path
from typing import NamedTuple

# Prima del 2012 le recensioni sono poche; il 2022 è incompleto perché la raccolta è finita in ottobre.
PRIMO_ANNO, ULTIMO_ANNO = 2012, 2021

ZONE = ["Verona", "Litorale", "Chioggia", "Entroterra"]
FASCE = {"$": "€", "$$ - $$$": "€€ - €€€", "$$$$": "€€€€"}


class Ristorante(NamedTuple):
    zona: str
    fascia: str | None


class Recensione(NamedTuple):
    ristorante: int
    voto: int
    anno: int
    mese: int
    testo: str

    @property
    def negativa(self):
        return self.voto <= 2


def leggi_zone(cartella):
    with open(Path(cartella) / "zone.csv", encoding="utf-8", newline="") as f:
        zone = {int(r["codice_localita"]): r["zona"] for r in csv.DictReader(f)}
    if sconosciute := set(zone.values()) - set(ZONE):
        raise ValueError(f"zone non previste: {sorted(sconosciute)}")
    return zone


def leggi(database, zone):
    """Restituisce ({id: Ristorante}, [Recensione]) per le località in `zone`. Titolo e testo sono uniti."""
    # Sola lettura: il database originale non può essere modificato per errore.
    connessione = sqlite3.connect(f"{Path(database).resolve().as_uri()}?mode=ro&immutable=1", uri=True)
    try:
        ristoranti = {
            id_: Ristorante(zone[localita], FASCE.get(fascia)) for id_, localita, fascia in connessione.execute(
                "SELECT id, localita_id, fascia_prezzo FROM luoghi WHERE genere = 'Ristorante'") if localita in zone}
        # NOT INDEXED: servono quasi tutte le righe, e leggerle in ordine è molto più veloce.
        righe = connessione.execute(
            "SELECT luogo_id, voto, anno_visita, mese_visita, ifnull(titolo, '') || ' . ' || ifnull(testo, '') "
            "FROM recensioni NOT INDEXED "
            "WHERE copia = 0 AND lingua = 'Italian' AND anno_visita BETWEEN ? AND ?", (PRIMO_ANNO, ULTIMO_ANNO))
        recensioni = [Recensione(*r[:4], normalizza(r[4])) for r in righe if r[0] in ristoranti]
    finally:
        connessione.close()
    return ristoranti, recensioni


def normalizza(testo):
    return " ".join(testo.lower().replace("’", "'").split())
