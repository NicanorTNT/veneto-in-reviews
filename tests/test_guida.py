import copy
import json
import re

import genera_dati
import numpy as np
import pytest

from veneto import analisi, dati, guida, temi, testi

CONFIG = guida.RADICE / "config"
ELENCO = {t.voce: t for t in temi.leggi_temi(CONFIG)}


@pytest.fixture(scope="module")
def database(tmp_path_factory):
    percorso = tmp_path_factory.mktemp("esempio") / "recensioni.db"
    genera_dati.genera(percorso)
    return percorso


@pytest.fixture(scope="module")
def letti(database):
    return dati.leggi(database, dati.leggi_zone(CONFIG))


@pytest.fixture(scope="module")
def reali():
    return json.loads(analisi.RISULTATI.read_text(encoding="utf-8"))


def parla_di(voce, testo):
    testo = dati.normalizza(testo)
    return ELENCO[voce].in_testo(testo, set(temi.PAROLE.findall(testo)))


def test_lettura(letti):
    ristoranti, recensioni = letti
    assert len(ristoranti) == sum(len(nomi) for _, nomi in genera_dati.ZONE.values())  # senza il locale fuori zona
    assert {r.zona for r in ristoranti.values()} == set(dati.ZONE)
    assert all(dati.PRIMO_ANNO <= r.anno <= dati.ULTIMO_ANNO for r in recensioni)
    assert not any("copia inventata" in r.testo for r in recensioni)


def test_il_database_non_viene_modificato(database):
    prima = database.read_bytes()
    dati.leggi(database, dati.leggi_zone(CONFIG))
    assert database.read_bytes() == prima
    assert [f.name for f in database.parent.iterdir()] == [database.name]


@pytest.mark.parametrize(("voce", "testo", "atteso"), [
    ("Il conto", "Alla fine il conto era giusto", True),
    ("Il conto", "Mi sono reso conto tardi", False),
    ("Il conto", "Tieni conto della fila. Il conto era alto", True),
    ("Il coperto", "Due euro di coperto", True),
    ("Il coperto", "Un locale con pochi posti, tutti al coperto", False),
    ("Il piatto freddo", "La pizza è arrivata fredda", True),
    ("Il piatto freddo", "Le patate erano quasi fredde", True),
    ("Il piatto freddo", "I piatti erano freddi", True),
    ("Il piatto freddo", "Un buffet di piatti freddi", False),
    ("Il piatto freddo", "Fuori era freddo", False),
    ("Un ordine sbagliato", "Hanno sbagliato l’ordine", True),
    ("Un ordine sbagliato", "Ho sbagliato strada", False),
    ("La fila", "C'era gente in fila", True),
    ("La fila", "Ottima la coda di rospo", False),
    ("Il bagno", "Il bagno era sporco", True),
    ("Il bagno", "Dopo un bagno in mare", False),
])
def test_temi(voce, testo, atteso):
    assert parla_di(voce, testo) is atteso


@pytest.mark.parametrize(("testo", "minuti"), [
    ("abbiamo aspettato 40 minuti", 40), ("un'attesa di quasi mezz'ora", 30), ("dopo venti minuti di attesa", 20),
    ("attesa di un'ora e mezza", 90), ("aspettato più di un ora", 60), ("atteso tre quarti d'ora", 45),
    ("aspettare due ore", 120), ("a 10 minuti dal centro", None), ("attesa breve. a 10 minuti dal centro", None),
    ("poca attesa", None),
])
def test_minuti_di_attesa(testo, minuti):
    assert temi.minuti_di_attesa(testo) == minuti


@pytest.mark.parametrize(("testo", "euro"), [
    ("2,50 euro di coperto", 2.5), ("3€ a testa di coperto", 3), ("coperto a persona: 2 euro", 2),
    ("coperto € 1.50", 1.5), ("coperto caro. 20 euro in due", None), ("il coperto si paga", None),
])
def test_prezzo_del_coperto(testo, euro):
    assert temi.prezzo_del_coperto(testo) == euro


def test_quota_e_medie():
    m = np.array([True] * 25 + [False] * 75)
    assert analisi.quota(m) == 25
    assert analisi.quota(m, np.arange(100) < 10) is None  # troppo poche
    assert analisi.medie_di_gruppo(np.array([1, 0, 1, 1]), np.array([7, 7, 9, 9])).tolist() == [.5, .5, 1, 1]


def test_risultati_senza_nomi_ne_testi(reali):
    assert set(reali) == {"recensioni", "ristoranti", "negative", "media", "caratteri", "voci", "attese", "coperti",
                          "zone", "fasce", "attesa_sul_litorale"}
    assert [v["voce"] for v in reali["voci"]] == list(ELENCO)
    assert min(v["recensioni"] for v in reali["voci"]) >= analisi.MINIMO
    assert min(n for serie in ("attese", "coperti") for _, n, _ in reali[serie]) >= analisi.MINIMO


def test_pagina_pubblicata_aggiornata(reali):
    pagina = (guida.RADICE / "docs" / "index.html").read_text(encoding="utf-8")
    assert pagina == guida.crea(reali), "rigenera la pagina con: python -m veneto.guida"
    assert not re.search(r'<script|(?:src|href)=(?!"data:image/svg\+xml,)|@import|url\(', pagina)


def test_esempio(database):
    risultati = analisi.analizza(database, CONFIG)
    pagina = guida.crea(risultati, esempio=True)
    assert "Dati inventati" in pagina and not re.search(r"__[A-Z]+__", pagina)
    for vietato in ("utente_", "inventato.", "Osteria del Collaudo"):
        assert vietato not in pagina + json.dumps(risultati)


def test_una_conclusione_falsa_ferma_la_pagina(reali):
    cambiati = copy.deepcopy(reali)
    next(v for v in cambiati["voci"] if v["voce"] == "Il prezzo")["negative"] = 40
    with pytest.raises(ValueError, match="il prezzo"):
        testi.frasi(cambiati)


def test_riempi_non_tocca_i_testi_inseriti():
    assert guida.riempi("__A__ __B__", {"__A__": "scrivo __B__", "__B__": "fine"}) == "scrivo __B__ fine"
    with pytest.raises(ValueError, match="__B__"):
        guida.riempi("__A__ __B__", {"__A__": ""})
