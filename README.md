# Cosa rovina una cena?

Di solito non il prezzo. Pesano molto di più l'attesa, un piatto arrivato freddo e lo scontrino. Questa guida ai ristoranti di Verona e della costa veneta è ricavata da 299.052 recensioni TripAdvisor in italiano. Non dà voti ai locali: dice a che cosa fare attenzione.

![Il menu: ogni voce ha come prezzo le recensioni negative su 100 che ne parlano](docs/immagini/menu.jpg)

La pagina è [docs/index.html](docs/index.html): un unico file, da scaricare e aprire nel browser. Funziona anche offline e senza JavaScript.

## The story, in English

The idea came from my work, but I built this project on my own. It started with a question everyone has an opinion on: what ruins a dinner?

I had 553,251 TripAdvisor reviews of restaurants and attractions in Verona and along the Venetian coast, collected between July and October 2022. I removed more than 22,000 copies and kept the restaurant reviews written in Italian for visits between 2012 and 2021. That left 299,052. About 13 in 100 give one or two stars.

Then I looked at what people mention, and how often those reviews are negative. Price looks like the obvious answer. It isn't: when a review mentions the price, only 10 in 100 are negative, fewer than average. When it mentions waiting, it is 34. A dish that arrived cold, 71. The receipt, 67.

I tried to prove myself wrong. Angry people write longer reviews, and longer reviews mention more things. So I compared each topic with reviews of the same length, and with the usual score of the same restaurants. The gap stayed.

So the result is a menu. Every topic is a dish, and its price is the number of negative reviews in every 100 that mention it.

A mention is not a cause: people who write down how many minutes they waited are often already annoyed. This is not a ranking of restaurants, and none of them is named.

## Risultati

Una recensione è negativa se dà 1 o 2 stelle. In media lo sono 12,9 su 100.

- **Il prezzo da solo dice poco.** Tra le recensioni che ne parlano, le negative sono 10 su 100, meno della media.
- **L'attesa pesa molto.** Tra quelle che ne parlano, le negative sono 34 su 100.
- **Dai venti minuti in su si perdona meno.** Quando la recensione dice quanto si è aspettato, le negative sono circa 4 su 10 sotto il quarto d'ora, circa 6 da venti minuti in su e 8 da un'ora e mezza in su.
- **Più costa il coperto, più pesa.** Le negative passano da 14 su 100 sotto 1,50 € a 46 da 4 € in su.
- **Tre indizi.** Quando si parla di scontrino, di surgelato o di un piatto freddo, più di 6 recensioni su 10 sono negative.
- **Spendere di più non rende più pazienti.** Nei locali più cari le recensioni negative sono meno, 9 su 100, ma con l'attesa diventano 33, come in quelli economici.
- **A Chioggia l'attesa pesa più che altrove.** Le negative sono 47 su 100, contro le 31-36 delle altre zone.

![Recensioni negative per minuti di attesa e per prezzo del coperto](docs/immagini/attesa_e_coperto.jpg)

### Il risultato regge?

Chi stronca scrive testi più lunghi, che toccano più argomenti. E alcuni argomenti possono comparire soprattutto nei locali peggiori. Per questo ho confrontato ogni voce anche con le recensioni di pari lunghezza e con la media degli stessi ristoranti:

| Voce | Recensioni | Negative su 100 | A pari lunghezza | Negli stessi ristoranti |
|---|---:|---:|---:|---:|
| Il prezzo | 102.971 | 10,1 | 13,9 | 12,6 |
| L'attesa | 21.349 | 33,7 | 17,5 | 16,2 |
| Il conto | 15.431 | 29,3 | 18,8 | 13,7 |
| Il coperto | 2.943 | 30,0 | 19,2 | 15,9 |
| Il surgelato | 2.722 | 64,8 | 18,1 | 22,2 |
| Lo scontrino | 1.314 | 67,3 | 20,7 | 22,5 |
| Il piatto freddo | 819 | 70,6 | 17,2 | 21,2 |

Le voci in rosso nel menu restano sopra la media anche separando le visite del 2012-2016 da quelle del 2017-2021. I numeri di tutte le 25 voci sono in [risultati/veneto.json](risultati/veneto.json).

## Scelte sui dati

- **Copie.** Su 553.251 recensioni raccolte, comprese quelle delle attrazioni, 22.633 erano copie. Contano una volta sola.
- **Lingua.** La guida usa solo le recensioni in italiano, perché gli argomenti sono riconosciuti da parole italiane.
- **Periodo.** Le visite vanno dal 2012 al 2021. Il 2022 è escluso perché la raccolta è finita in ottobre.
- **Zone.** Le località sono riunite con una [tabella](config/zone.csv) in quattro zone: Verona, il litorale (Jesolo, Cavallino-Treporti, Eraclea, Bibione), Chioggia con Sottomarina e l'entroterra veneziano, da Marcon a Portogruaro.
- **Argomenti.** Ogni voce ha un [elenco di parole](config/temi.csv), corretto leggendo gli esempi trovati. «Rendersi conto» non è il conto, «al coperto» non è il coperto e un buffet di piatti freddi non è un piatto arrivato freddo.
- **Attese e coperti.** Minuti e prezzi contano solo quando la recensione li scrive accanto alla parola giusta: 5.389 recensioni per l'attesa, 988 per il coperto.

## Come funziona

| File | Cosa fa |
|---|---|
| [dati.py](veneto/dati.py) | Legge dal database SQLite i ristoranti e le recensioni in italiano |
| [temi.py](veneto/temi.py) | Riconosce gli argomenti, i minuti di attesa e il prezzo del coperto |
| [analisi.py](veneto/analisi.py) | Riduce le recensioni ai totali in [risultati/veneto.json](risultati/veneto.json) |
| [testi.py](veneto/testi.py) | Scrive le frasi con i numeri calcolati e si ferma se una conclusione non è più vera |
| [guida.py](veneto/guida.py) | Disegna la pagina dai totali e dai file in [web](web) |

La pagina pubblicata si rigenera dai totali, senza le recensioni:

```
python -m veneto.guida
```

## Provare il codice con dati inventati

I totali non si possono ricalcolare, perché le recensioni reali non sono incluse. Si può però vedere tutto il codice in funzione con ristoranti, utenti e recensioni **inventati**. Serve Python 3.11 o successivo:

```
pip install -r requirements.txt
python esempio/genera_dati.py
python -m veneto.guida --esempio
python -m pytest
```

Il risultato è in `esempio/dati/index.html`. La pagina pubblicata non cambia.

## Dati, diritti e privacy

- Le recensioni sono state raccolte da TripAdvisor tra luglio e ottobre 2022. I termini del sito non permettono di raccoglierle in automatico né di ridistribuirle senza autorizzazione, quindi **qui non ci sono** né i dati né gli script di raccolta.
- Dei dati reali restano solo i totali e le tabelle di configurazione. Non ci sono testi, utenti o nomi di ristoranti, e ogni percentuale si basa su almeno 50 recensioni.
- L'idea è nata dal mio lavoro, ma ho svolto il progetto per conto mio. Non ha alcun legame con TripAdvisor.

## Limiti

- Parlare di un argomento non vuol dire lamentarsene, e una recensione negativa che cita l'attesa può avere altri motivi. I numeri mostrano due fatti che si presentano insieme, non una causa.
- Chi scrive i minuti di attesa o il prezzo del coperto spesso si sta già lamentando: quelle percentuali sono più alte della media anche per questo.
- Gli argomenti sono trovati con elenchi di parole, quindi con qualche errore. «Non bruciata», per esempio, conta come bruciata.
- Alcuni gruppi sono piccoli: le recensioni con un coperto sotto 1,50 € sono 59.
- Una recensione non è una visita: chi recensisce non rappresenta tutti i clienti.
- Non è tutto il Veneto: la città di Venezia, per esempio, non è compresa.

## Licenza

Il codice è distribuito con [licenza MIT](LICENSE). La licenza non riguarda i dati di TripAdvisor.
