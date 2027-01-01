"""Crea un piccolo database di ristoranti, utenti e recensioni inventati, in esempio/dati.

Uso:
    python esempio/genera_dati.py

Serve a provare il codice senza distribuire recensioni reali. Le tabelle hanno le stesse colonne usate con
i dati veri. Le località esistono, perché servono ad assegnare la zona; tutto il resto è inventato.
"""
import random
import sqlite3
from contextlib import closing
from pathlib import Path

DATABASE = Path(__file__).resolve().parent / "dati" / "recensioni.db"

# zona: (codice della località, ristoranti)
ZONE = {
    "Verona": (187871, ["Osteria del Collaudo", "Trattoria Ipotetica", "Pizzeria Variabile", "Enoteca Provvisoria"]),
    "Litorale": (580246, ["Ristorante Onda Finta", "Pizzeria Sabbia Teorica", "Chiosco del Test"]),
    "Chioggia": (194738, ["Trattoria Congettura", "Osteria del Granchio Astratto", "Bragozzo di Prova"]),
    "Entroterra": (1028926, ["Agriturismo Fantasia", "Locanda del Dato Mancante", "Pizzeria Alfa Beta"]),
}
FASCE = ["$", "$$ - $$$", "$$$$"]
FUORI_ZONA = "Trattoria Fuori Zona"
RECENSIONI, COPIE = 9000, 15

# (frase inventata, quanto è facile che accompagni una recensione negativa)
FRASI = [
    ("Comodo il parcheggio.", .1), ("Avevamo la prenotazione.", .1), ("Eravamo in fila fuori.", .2),
    ("Adatto ai bambini.", .1), ("Sala con molto rumore.", .3), ("Il bagno era al piano di sotto.", .3),
    ("Il cameriere passava ogni tanto.", .4), ("Lunga attesa.", .5), ("Hanno sbagliato l'ordine.", .8),
    ("Ci ha risposto il titolare.", .8), ("Bene i dolci.", .05), ("Bene il vino della casa.", .05),
    ("La carne era cotta giusta.", .1), ("Il pesce era fresco.", .1), ("La pizza era sottile.", .1),
    ("Poco pane.", .3), ("La carne è arrivata fredda.", .8), ("Il bordo era bruciato.", .8),
    ("Il contorno era surgelato.", .8), ("Prezzi nella norma.", .1), ("Ci hanno portato il conto.", .3),
    ("Hanno tolto un piccolo sconto.", .4), ("Si paga solo in contanti.", .6), ("Mancava lo scontrino.", .8),
]
ATTESE = [(5, .3), (10, .4), (15, .5), (20, .6), (30, .6), (40, .7), (60, .7), (90, .9)]
COPERTI = [("1", .1), ("1,50", .3), ("2", .4), ("3", .4), ("4", .6)]


def frase(caso):
    scelta = caso.random()
    if scelta < .1:
        minuti, peso = caso.choice(ATTESE)
        return f"Abbiamo aspettato {minuti} minuti.", peso
    if scelta < .17:
        euro, peso = caso.choice(COPERTI)
        return f"Il conto comprende {euro} euro di coperto.", peso
    return caso.choice(FRASI)


def genera(database):
    caso = random.Random(42)
    luoghi, recensioni = [], []
    for localita, nomi in [*ZONE.values(), (0, [FUORI_ZONA])]:
        for nome in nomi:
            luoghi.append((len(luoghi) + 1, "Ristorante", nome, localita, caso.choice(FASCE)))

    for numero in range(RECENSIONI):
        frasi = [frase(caso) for _ in range(caso.choice([1, 1, 2, 3]))]
        negativa = caso.random() < sum(peso for _, peso in frasi) / len(frasi)
        voto = caso.choice([1, 2] if negativa else [3, 4, 5])
        recensioni.append((
            caso.randrange(len(luoghi)) + 1, f"utente_inventato_{numero:05d}", voto,
            "Titolo inventato", " ".join(t for t, _ in frasi), caso.randint(2011, 2022), caso.randint(1, 12),
            "Italian" if caso.random() < .9 else "English", 0))
    copia = (1, "utente_inventato_copia", 1, "Titolo inventato", "Copia inventata.", 2018, 6, "Italian", 1)
    senza_data = (1, "utente_inventato_senza_data", 4, "Titolo inventato", "Senza data.", None, None, "Italian", 0)
    recensioni += [copia] * COPIE + [senza_data]

    database = Path(database)
    database.parent.mkdir(parents=True, exist_ok=True)
    database.unlink(missing_ok=True)
    with closing(sqlite3.connect(database)) as db, db:
        db.execute("CREATE TABLE luoghi (id INTEGER PRIMARY KEY, genere TEXT, nome TEXT, localita_id INTEGER, "
                   "fascia_prezzo TEXT)")
        db.execute("CREATE TABLE recensioni (luogo_id INTEGER, utente TEXT, voto INTEGER, titolo TEXT, testo TEXT, "
                   "anno_visita INTEGER, mese_visita INTEGER, lingua TEXT, copia INTEGER)")
        db.executemany("INSERT INTO luoghi VALUES (?, ?, ?, ?, ?)", luoghi)
        db.executemany("INSERT INTO recensioni VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", recensioni)


if __name__ == "__main__":
    genera(DATABASE)
    print(f"Creato {DATABASE}")
