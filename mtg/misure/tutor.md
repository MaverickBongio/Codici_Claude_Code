# Misura dei tutor e della regola M1

Autore: `mtg-math`, 30 dicembre 2026. Goal `ramp:2,selfmill:2,payoff:2`. Rapporto integrale, senza la sezione sui file temporanei.

Impronta: `lista=d807b7c9 modello=99b0912a tag=12355b25`. `sim.py`, `tags.py`, `muldrotha.json` e `test_sim.py` risultavano già modificati e non committati. Non li ho toccati.

**In breve:** nel modello i tutor sono PAREGGIO sul danno, in ogni prova su minaccia T8 e vittoria T10. La regola M1 non risulta confermata, ma il modello non valuta la flessibilità (vedi i limiti).

## 0. Baseline, lista invariata (10.000 partite, % cumulata)
I numeri coincidono con quelli precedenti.

| | minaccia T8 | vittoria T10 | forza 6+ T4 | 6+ T6 | ramp T4 (almeno 1 / almeno 2) | goal T8 / T9 / T10 |
|---|---|---|---|---|---|---|
| con Muldrotha | 57,4 | 64,7 | 4,0 | 27,2 | 88,3 / 58,9 | 31,6 / 50,0 / 66,5 |
| senza (costo {40}{B}{G}{U}) | 44,6 | 42,1 | 5,4 | 36,4 | 88,3 / 58,9 | 20,4 / 29,4 / 39,1 |

## 1. Il tutor gioca in modo sensato?
Ogni tutor al posto di Eternal Witness, 10.000 partite. Le percentuali di mancato lancio sono sulle partite in cui la carta è vista.

| Tutor | mai pagabile % | pagabile ma non lanciato % | cosa cerca di più |
|---|---|---|---|
| Demonic Counsel | 23,6 | 9,2 (manca delirium) | Konrad 34,5, Craterhoof 18,9, Teval 15,4 |
| Diabolic Intent | 23,6 | 2,9 (manca la creatura) | Konrad 34,6, Teval 15,5, Wurm 13,5 |
| Grim Tutor | 29,9 | 0 | Konrad 35,5, Craterhoof 15,6, Teval 13,9 |
| Diabolic Tutor | 35,7 | 0 | Konrad 36,7, Craterhoof 16,5, Teval 15,0 |
| Final Parting | 8,0 | 0 | cimitero: Wurm 59,6, Gray 15,7; mano: Konrad 26,8, Teval 18,4 |
| Jarad's Orders | 7,6 | 1,3 | cimitero: Wurm 61,6, Gray 16,2; mano: Konrad 30,9 |
| Sidisi, Undead Vizier | 41,9 | 0 | Konrad 34,7, Craterhoof 22,1, Teval 14,8 |
| Gravebreaker Lamia | 7,6 | 0 | cimitero: Wurm 49,8, Gray 18,8 |
| Unmarked Grave | 7,7 | 3,2 | cimitero: Wurm 57,8, Gray 14,7, Archfiend 11,7 |

- **Turno di lancio:** mediana al turno 8 per Counsel, Sidisi e Lamia, al turno 7 o 8 per gli altri. Grim e Diabolic sono lanciati entro T4 solo nel 16% e 10% dei lanci.
- **Sensatezza:** nel campione non ho visto scelte assurde. A mana 4 cerca spesso Sol Ring, poi Teval o Konrad, poi chiusure. Le carte cercate in mano vengono lanciate nel 69-79% dei casi.

Difetti da segnalare (non ho modificato nulla):
1. **Ricerca nel cimitero senza modo di usarla.** Succede senza Muldrotha in gioco né rianimazione in mano: Final Parting 12,1%, Jarad's Orders 15,4%, Lamia 7,9%. La creatura migliore viene sepolta comunque. Sfavorisce questi tutor.
2. **Scelta per il cimitero.** Prende la creatura con la "minaccia" più alta. Non guarda il mana e non sceglie mai terre, artefatti o incantesimi da rigiocare con Muldrotha.
3. **Scelta in mano.** Insegue i tag del goal. Non cerca mai pescate (Palantír), rimozioni, sweeper o counter.
4. **Massacre Wurm.** È il bersaglio principale del cimitero anche per il drain di 3 per avversario, stimato e senza `opp` sull'hit.

## 2. Regola M1 (20.000 partite)
**Criterio:** per ogni ruolo ho preso carte vicine alla mediana della perdita (minaccia T8 più vittoria T10) quando sostituite da un vuoto. Escluse interazioni, protezioni e le 4 carte dell'utente.
- **A:** Golgari Signet, Perpetual Timepiece, Craterhoof Behemoth.
- **B:** Nature's Lore, Stitcher's Supplier, Archfiend of Despair.

"Recupero" = (c − b) / (a − b). "Su vuoti" = c − b, in punti.

| Terna, metrica | (a) intera | (b) 3 vuoti | valore terna | Diabolic: su vuoti; recupero | Grim: su vuoti; recupero |
|---|---|---|---|---|---|
| A, minaccia T8 | 57,3 | 52,0 | +5,3±0,5 | +0,2±0,2; 4%±3 | +0,5±0,2; 10%±4 |
| A, vittoria T10 | 64,6 | 57,5 | +7,1±0,5 | +0,4±0,2; 6%±3 | +0,7±0,2; 10%±3 |
| A, goal T10 | 66,1 | 61,9 | +4,2±0,4 | +2,0±0,2; 49%±7 | +2,3±0,2; 54%±7 |
| A, 6+ T6 | 27,8 | 26,4 | +1,3±0,3 | +0,1±0,1; 10%±8 | +0,2±0,1; 17%±10 |
| B, minaccia T8 | 57,3 | 52,0 | +5,3±0,5 | +0,4±0,2; 7%±3 | +0,6±0,2; 12%±4 |
| B, vittoria T10 | 64,6 | 56,9 | +7,6±0,5 | +0,6±0,2; 7%±3 | +0,7±0,2; 10%±3 |
| B, goal T10 | 66,1 | 63,5 | +2,6±0,4 | +1,9±0,2; 71%±13 | +2,2±0,2; 83%±14 |
| B, 6+ T6 | 27,8 | 24,3 | +3,4±0,3 | +0,1±0,1; 4%±3 | +0,3±0,1; 8%±3 |

- **Tutor contro terna intera:** su minaccia il tutor con due vuoti resta a −4,7 / −5,1 (±0,5), su vittoria a −6,4 / −7,1 (±0,5). Sono differenze reali.
- **Tutor contro vuoti:** ogni guadagno "su vuoti" è sotto i 3 punti, quindi PAREGGIO con una carta che non fa nulla in questa prova.
- **Una sola carta della terna con due vuoti**, per confronto:

| Carta tenuta | recupero minaccia T8 | recupero vittoria T10 |
|---|---|---|
| Craterhoof (A) | 55%±5 | 57%±4 |
| Timepiece (A) | 35%±5 | 35%±4 |
| Golgari Signet (A) | 12%±5 | 10%±3 |
| Archfiend (B) | 58%±5 | 68%±4 |
| Stitcher's (B) | 32%±5 | 27%±4 |
| Nature's Lore (B) | 10%±4 | 7%±3 |

## 3. Scambi uno a uno (10.000 partite, stessi semi)
**Carta tolta:** Eternal Witness. Messa a vuoto dà −0,2±0,2 su minaccia T8 e +0,2±0,3 su vittoria T10. Non è un'interazione né una protezione (il simulatore le valuterebbe zero).
- Il suo zero è in parte artificiale: il modello non le fa riprendere la carta in mano.
- Mystic Remora risulta ancora "peggio di un vuoto" (+2,9 / +3,2 mettendola a vuoto). L'ho scartata come posto perché avrebbe regalato quel guadagno al tutor.

| Entra | minaccia T8, con | vittoria T10, con | minaccia T8, senza Muldrotha | vittoria T10, senza | Esito |
|---|---|---|---|---|---|
| Demonic Counsel | +0,1±0,3 | +0,5±0,3 | +0,9±0,3 | +1,7±0,4 | PAREGGIO |
| Diabolic Intent | +0,1±0,3 | +0,4±0,4 | +0,6±0,4 | +1,1±0,4 | PAREGGIO |
| Grim Tutor | +0,8±0,3 | +0,9±0,3 | +1,0±0,4 | +1,8±0,4 | PAREGGIO |
| Diabolic Tutor | +0,3±0,3 | +0,6±0,3 | +0,7±0,4 | +1,3±0,4 | PAREGGIO |
| Final Parting | −0,9±0,4 | −0,9±0,4 | +0,3±0,4 | +0,9±0,4 | PAREGGIO |
| Jarad's Orders | +0,3±0,4 | −0,1±0,4 | +1,0±0,4 | +1,0±0,4 | PAREGGIO |
| Sidisi, Undead Vizier | +0,3±0,3 | +1,1±0,3 | +1,1±0,4 | +2,2±0,4 | PAREGGIO |
| Gravebreaker Lamia | −0,5±0,5 | −1,6±0,5 | +0,2±0,4 | −0,4±0,4 | PAREGGIO |
| Unmarked Grave | 0,0±0,4 | 0,0±0,4 | −0,4±0,3 | −0,7±0,3 | PAREGGIO |

Fuori dalle due metriche richieste, superano la soglia di 3 punti:
- **Goal T10:** Sidisi +3,2±0,4 con Muldrotha e +5,3±0,5 senza. Senza Muldrotha anche Counsel +3,9, Grim +3,7, Diabolic +3,6 e Intent +3,3. Il tutor però cerca proprio i tag del goal, quindi in parte è per costruzione.
- **6+ T6:** Final Parting +3,4±0,5, solo senza Muldrotha.

**Controlli:**
- Con Jarad come posto al posto di Witness, minaccia e vittoria restano tutte PAREGGIO.
- Ho provato a lanciare i tutor prima (priorità 2, modificata solo in memoria nel mio script). Il danno non migliora: minaccia e vittoria vanno da +0,3 a −3,1 negli scambi, e il recupero nelle terne è zero o negativo. La priorità bassa non spiega il risultato.
- Non ho misurato la sensibilità a `opp`.

## Limiti che spostano il risultato
**Sottovalutano il tutor:**
- Non ci sono avversari, quindi trovare la risposta giusta (rimozione, sweeper, counter, protezione) vale zero. È il limite più grosso per M1.
- Non cerca mai pescate né motori.
- Nel cimitero non sceglie terre o artefatti e a volte seppellisce senza poter riusare.
- Demonic Counsel senza delirium non può cercare Archfiend (Demon non modellato).

**Sopravvalutano il tutor:**
- I 3 punti vita di Grim non sono modellati.
- Nessuno esilia il cimitero o neutralizza il tutor.
- L'euristica mira direttamente al goal.
- Il drain di Wurm è stimato.

Essere PAREGGIO nel solitario non significa che il tutor non valga al tavolo. Significa che il modello non mostra un guadagno di velocità.

## Dopo la misura
`mtg-scryfall` ha controllato i 9 tag: nessun errore che cambi questi numeri. Nel gruppo `reanimspell` mancavano quattro rianimazioni assenti dalla lista; aggiunte, l'impronta dei tag è passata a `2ab2dba7`. Il confronto con Unmarked Grave, l'unica carta che usa quel gruppo, rifatto su 4.000 partite prima e dopo, è identico.
