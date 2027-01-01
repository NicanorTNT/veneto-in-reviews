"""Frasi della guida. I numeri vengono dai risultati; `verifica` ferma tutto se una conclusione non è più vera."""

SEGNAPOSTO = ("__APERTURA__", "__TEMPI__", "__PIATTI__", "__LOCALI__", "__CERCA__", "__CHIEDI__", "__GUARDA__",
              "__PRENOTA__")


def verifica(condizione, conclusione):
    if not condizione:
        raise ValueError(f"i dati non confermano più «{conclusione}»: aggiorna testi.py")


def intero(n):
    return f"{n:,.0f}".replace(",", ".")


def frasi(r):
    media, voci = r["media"], {v["voce"]: v for v in r["voci"]}
    n = {voce: v["negative"] for voce, v in voci.items()}
    verifica(n["Il prezzo"] < media, "il prezzo da solo non rovina la cena")
    for voce in ("L'attesa", "Il piatto freddo", "Lo scontrino"):
        v = voci[voce]
        confronti = (media, v["stessa_lunghezza"], v["stesso_locale"])
        verifica(v["negative"] > 1.8 * max(confronti), f"«{voce}» pesa davvero")
    for v in r["voci"]:
        if v["negative"] >= 2 * media:
            verifica(v["negative"] > 1.3 * max(v["stessa_lunghezza"], v["stesso_locale"]),
                     f"«{v['voce']}» resta sopra la media anche a parità di lunghezza e di locale")
        for periodo in ("fino_2016", "dal_2017"):
            verifica(v["negative"] < 2 * media or v[periodo] > 1.7 * media, f"«{v['voce']}» pesa in ogni periodo")

    attese, coperti = ([q for *_, q in r[serie]] for serie in ("attese", "coperti"))
    verifica(max(attese[:2]) < 45 and min(attese[3:]) > 55 and attese[-1] > 75, "venti minuti sono il limite")
    sopra = r["coperti"][1:]
    da_150 = sum(n_ * q for _, n_, q in sopra) / sum(n_ for _, n_, _ in sopra)
    verifica(coperti == sorted(coperti) and da_150 > 2 * coperti[0], "più costa il coperto, più pesa")

    zone, fasce = r["zone"], r["fasce"]
    cara, economica = fasce["€€€€"], fasce["€"]
    verifica(cara["Media"] < economica["Media"] - 3 and abs(cara["L'attesa"] - economica["L'attesa"]) < 3,
             "l'attesa pesa uguale nei locali cari")
    verifica(max(zone, key=lambda z: zone[z]["L'attesa"]) == "Chioggia", "a Chioggia l'attesa pesa di più")

    spie = ("Il piatto freddo", "Il surgelato", "Lo scontrino")
    verifica(min(n[v] for v in spie) > 60, "tre parole che annunciano una stroncatura")
    agosto, altri = r["attesa_sul_litorale"]
    verifica(agosto > 1.3 * altri, "in agosto sul litorale si aspetta di più")
    return dict(zip(SEGNAPOSTO, (
        "Di solito non il prezzo. Pesano molto di più l'attesa, un piatto arrivato freddo e lo scontrino.",
        f"Chi scrive di aver aspettato meno di un quarto d'ora dà un voto negativo in circa 4 casi su 10. Dai venti "
        f"minuti in poi diventano circa 6, oltre l'ora e mezza {attese[-1] / 10:.0f}.",
        f"Quando la recensione dice quanto costava il coperto, le negative sono {coperti[0]:.0f} su 100 sotto 1,50 € e "
        f"{coperti[-1]:.0f} da 4 € in su.",
        f"Nei locali più cari le recensioni negative sono meno, {cara['Media']:.0f} su 100 contro "
        f"{economica['Media']:.0f}. Ma l'attesa pesa come in quelli economici. A Chioggia pesa più che altrove.",
        "Lo scontrino, il surgelato, un piatto freddo. Quando una recensione ne parla, più di 6 volte su 10 è "
        "negativa. Che parli di prezzo, invece, dice poco.",
        "Sotto il quarto d'ora la maggior parte non dà un voto negativo, dai venti minuti in su invece sì.",
        f"Dall'euro e mezzo in su le recensioni negative sono {da_150:.0f} su 100, più del doppio che sotto.",
        f"In agosto {agosto:.0f} recensioni su 100 parlano di attesa, in primavera e in autunno {altri:.0f}.",
    ), strict=True))


def frasi_esempio(_):
    """Con dati inventati non c'è nessuna conclusione da trarre."""
    return dict.fromkeys(SEGNAPOSTO, "Con i dati reali qui compare un'osservazione.")
