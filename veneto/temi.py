"""Riconosce di che cosa parla una recensione: argomenti, minuti di attesa, prezzo del coperto."""
import csv
import re
from pathlib import Path
from typing import NamedTuple

PAROLE = re.compile(r"[a-zà-ù]+")


class Tema(NamedTuple):
    portata: str
    voce: str
    parole: frozenset
    espressione: re.Pattern | None  # se c'è, la parola da sola non basta
    escludi: re.Pattern | None  # modi di dire da togliere, come "rendersi conto"

    def in_testo(self, testo, parole):
        if self.parole.isdisjoint(parole):
            return False
        if self.escludi:
            testo = self.escludi.sub(" ", testo)
        if self.espressione:
            return self.espressione.search(testo) is not None
        return not self.escludi or not self.parole.isdisjoint(PAROLE.findall(testo))


def leggi_temi(cartella):
    with open(Path(cartella) / "temi.csv", encoding="utf-8", newline="") as f:
        return [Tema(r["portata"], r["voce"], frozenset(r["parole"].split()),
                     re.compile(r["espressione"]) if r["espressione"] else None,
                     re.compile(r["escludi"]) if r["escludi"] else None) for r in csv.DictReader(f)]


NUMERI = {"cinque": 5, "dieci": 10, "quindici": 15, "venti": 20, "venticinque": 25, "trenta": 30, "quaranta": 40,
          "quarantacinque": 45, "cinquanta": 50, "sessanta": 60}
# In ordine: "un'ora e mezza" va cercata prima di "un'ora".
DURATE = [(r"un'? ?ora e mezz\w*", 90), (r"un'? ?ora e un quarto", 75), (r"tre quarti d'ora", 45),
          (r"un quarto d'ora", 15), (r"mezz'? ?ora", 30), (r"(?:un )?paio d'ore", 120), (r"(?:due|tre|2|3) ore", 120),
          (r"un'? ?or(?:a|etta)", 60)]
DURATA = re.compile(r"\b(?:" + "|".join(f"({d})" for d, _ in DURATE)
                    + r"|(\d{1,3}) ?(?:minuti|min)|(" + "|".join(NUMERI) + r") minuti)\b")
PRIMA_DELLA_DURATA = re.compile(
    r"\b(?:attes[ao]|atteso|aspettat[oaie]|aspettare|aspettando|aspettavamo|attendere)\b[^.!?]{0,45}$")
DOPO_LA_DURATA = re.compile(r"^(?: di| d')? ?(?:attesa|ritardo)\b|^[^.!?]{0,14}\b(?:ad (?:aspettare|attendere))\b")


def minuti_di_attesa(testo):
    """I minuti che la recensione dice di aver aspettato, o None. Vale la prima durata legata a un'attesa."""
    for m in DURATA.finditer(testo):
        if PRIMA_DELLA_DURATA.search(testo[max(0, m.start() - 60):m.start()]) or DOPO_LA_DURATA.search(
                testo[m.end():m.end() + 30]):
            *fisse, cifre, lettere = m.groups()
            if cifre:
                return int(cifre)
            return NUMERI[lettere] if lettere else next(n for g, (_, n) in zip(fisse, DURATE, strict=True) if g)
    return None


CIFRA = r"(\d(?:[.,]\d{1,2})?)"
COPERTO = re.compile(
    rf"\b{CIFRA} ?(?:€|euro|eur)(?: a testa| a persona| ciascuno| cad\w*)?(?: di| per il| per| solo di)? coperto\b"
    rf"|\bcoperto\b[^.!?\d]{{0,18}}€ ?{CIFRA}|\bcoperto\b[^.!?\d]{{0,18}}{CIFRA} ?(?:€|euro\b|eur\b)")


def prezzo_del_coperto(testo):
    """Gli euro di coperto citati nella recensione, o None."""
    m = COPERTO.search(testo)
    return float(next(g for g in m.groups() if g).replace(",", ".")) if m else None
