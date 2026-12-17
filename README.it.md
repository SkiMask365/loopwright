![Loopwright](docs/cover.svg)

# Loopwright in italiano

[English](README.md) · [Scarica la skill](https://github.com/SkiMask365/loopwright/releases/latest/download/loopwright.zip) · [Istruzioni per il modello](skills/loopwright/SKILL.md)

Un modello può riscrivere dieci volte una risposta senza correggere l’errore che conta. Loopwright gli chiede di fissare prima i criteri di riuscita, verificare ogni bozza e usare gli errori trovati per decidere cosa cambiare.

## Installazione in Codex

Estrai lo ZIP in `~/.codex/skills/` oppure, su Windows, in `%USERPROFILE%\.codex\skills\`. Verifica che il percorso finale termini con `loopwright/SKILL.md`. Apri una nuova sessione e prova questo messaggio.

> $loopwright Migliora la bozza «Sabato museo aperto» in massimo 3 giri. Serve un avviso di massimo 9 parole con Museo Civico, sabato, 10–18 e ingresso gratuito.

**Museo Civico aperto sabato 10–18, ingresso gratuito.**

La bozza iniziale vale come primo giro. Mancano il nome completo, l’orario e la gratuità. La seconda versione contiene tutti i dati in sette parole. Qui il ciclo si ferma.

## Come sceglie la versione migliore

La skill usa il modello della sessione. Di base concede quattro tentativi e si ferma dopo due tentativi consecutivi senza miglioramenti oppure quando ricompare una bozza identica. Una versione che viola un vincolo obbligatorio viene esclusa. Tra quelle ammesse vince chi supera più controlli. A parità di risultato resta la prima.

Per il codice indica il comando di test. Per un testo informativo allega le fonti. Per una valutazione di stile chiedi di motivare le scelte citando i passaggi modificati. Il modello può ripetere lo stesso errore anche in fase di revisione.

## Prova locale senza API

Dalla radice del repository, con Python 3.10 o successivo, esegui questi comandi.

```sh
python skills/loopwright/scripts/loop.py examples/task.txt examples/worker.py examples/check.py
python -m unittest discover -s tests -v
```

![La prima bozza supera tre controlli. Aggiungendo l’orario supera anche il quarto.](docs/run.svg)

La demo usa un generatore prestabilito. Per collegare un modello sostituisci [worker.py](examples/worker.py) con uno script che legga il JSON da stdin, chiami il modello e scriva solo la bozza su stdout. Adatta [check.py](examples/check.py) al compito. Il [protocollo completo](README.md#connect-a-model) include gli esempi JSON.

Puoi regolare il numero di tentativi con `--rounds`, i giri senza progressi con `--patience` e il tempo complessivo con `--seconds`. Il codice di uscita 0 indica successo, 1 un ciclo incompleto e 2 un errore. In caso di errore il programma non restituisce risultati parziali.

Gli script operano con i permessi del tuo account. Controlla il codice e la destinazione dei dati prima di avviarli. Imposta i limiti di spesa presso il fornitore del modello. Esegui eventuali pubblicazioni una sola volta a verifiche concluse.
