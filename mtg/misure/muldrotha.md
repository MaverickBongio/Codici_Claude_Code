# Misura finale (lista definitiva)

**Verdetto sull'obiezione: smentita nella parte causale.** Senza Buried Alive creatura 6+, threat e kill si muovono di meno di 3 punti (PAREGGIO). È vero che il mazzo è lento nei primi turni, ma lo è anche con Buried Alive: creatura 6+ entro T4 4,0% ed entro T6 27,0% (10000 partite).

Il meccanismo descritto dall'obiezione inoltre non regge. Secondo il tag, Buried Alive prende creature dal grimorio e non dalla mano, quindi non libera le creature grosse già pescate. Non ho misurato quante creature grosse restano in mano.

## 1. Piano e pericolosità (`run`, 10000 partite, % cumulativa, margine del goal 1,0)

**Con Muldrotha.** Goal al 50% a T9, l'80% non arriva entro T10. La prima creatura 6+ supera il 50% a T7, threat a T8, kill a T10 (64,7%).

| Turno | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Goal | 0 | 0 | 0 | 0 | 0,5 | 4,7 | 15,2 | 31,6 | 50,0 | 66,5 |
| ramp | 5,7 | 53,4 | 79,4 | 88,3 | 92,7 | 94,7 | 96,2 | 97,6 | 98,5 | 99,1 |
| selfmill | 11,7 | 22,6 | 45,9 | 66,6 | 80,4 | 89,1 | 93,5 | 95,9 | 97,2 | 98,1 |
| payoff | 0 | 0,1 | 1,9 | 7,2 | 16,0 | 35,5 | 55,6 | 71,3 | 82,2 | 89,2 |
| draw (almeno una) | 2,7 | 6,0 | 22,9 | 36,4 | 47,0 | 62,0 | 75,9 | 84,1 | 89,9 | 93,4 |
| Creatura 6+ | 0 | 0,1 | 1,0 | 4,0 | 9,1 | 27,2 | 53,4 | 71,3 | 83,8 | 91,6 |
| Threat | 0 | 0 | 0 | 0,2 | 1,1 | 5,9 | 25,1 | 57,4 | 80,5 | 91,0 |
| Kill | 0 | 0 | 0 | 0 | 0 | 0,1 | 0,8 | 8,1 | 32,6 | 64,7 |
| Comandante | 0 | 0 | 1,3 | 18,0 | 53,7 | 85,4 | 92,5 | 96,0 | 98,0 | 98,9 |

**Senza comandante** (costo {40}{B}{G}{U}). Il goal non arriva al 50% (39,1% a T10).

| Turno | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Goal | 0 | 0 | 0 | 0,1 | 1,2 | 4,8 | 11,5 | 20,4 | 29,4 | 39,1 |
| ramp | 5,7 | 53,4 | 79,4 | 88,3 | 92,7 | 95,0 | 96,6 | 97,8 | 98,7 | 99,3 |
| selfmill | 11,7 | 22,6 | 46,2 | 68,8 | 83,9 | 91,3 | 94,2 | 95,9 | 97,3 | 98,1 |
| payoff | 0 | 0,1 | 2,0 | 8,9 | 20,8 | 36,7 | 50,1 | 61,3 | 69,1 | 75,4 |
| draw (almeno una) | 2,7 | 6,0 | 23,2 | 39,0 | 50,3 | 58,3 | 64,7 | 70,6 | 75,5 | 79,4 |
| Creatura 6+ | 0 | 0,1 | 1,0 | 5,4 | 16,3 | 36,4 | 54,6 | 67,4 | 76,2 | 82,5 |
| Threat | 0 | 0 | 0 | 0,3 | 1,8 | 7,8 | 22,7 | 44,6 | 62,9 | 74,7 |
| Kill | 0 | 0 | 0 | 0 | 0 | 0,1 | 0,9 | 5,9 | 21,0 | 42,1 |
| Comandante | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

- **Ramp, con Muldrotha:** 21 carte, 20 con works_pct >= 90. Sotto c'è solo Teval (88,6%, opp 90).
- **Ramp, senza:** 20 su 21 >= 90. Teval 89,2%.
- **Collo di bottiglia:** payoff, con 50% a T7 e 80% a T9. Senza comandante l'80% non arriva.
- **Mana:** con Muldrotha `avg_spent` a T6 è 6,83 contro `avg_mana` 7,72, con 5,79 carte bloccate a fine partita. `color_screw` va da 7,1% a T1 a 0,7% a T10.
- **Stime `opp`:** con x0.8 e x1.2 il goal a T9 va da 48,9 a 52,1 (con Muldrotha), quindi la conclusione non cambia.

**Carte con works_pct sotto 70** (con Muldrotha; non ho riletto in tag.json le condizioni mancanti di ciascuna):

| Carta | works_pct | opp |
|---|---|---|
| Living Death (engine/recursion; sweeper) | 34,9; 31,9 | 100; 90 |
| Cyclonic Rift (sweeper) | 40,9 | 90 |
| Field of the Dead | 64,6 | 70 |
| Braids | 68,9 | 70 |
| Palantír | 69,3 (nessuna condizione) | 70 |
| Haywire Mite | 69,6 | 70 |
| Seal of Primordium | 69,8 (nessuna condizione) | 70 |

## 2. Verifica dell'obiezione (5000 partite, stessi semi, margine 95% appaiato)

| Misura | Lista | Forest al posto di Buried Alive | Careful Study al posto di Blastoneuron |
|---|---|---|---|
| 6+ T4 | 4,0 | 3,0 (-1,0 ±0,3) PAREGGIO | 4,9 (+0,9 ±0,3) PAREGGIO |
| 6+ T5 | 8,8 | 7,1 (-1,7 ±0,4) PAREGGIO | 10,2 (+1,4 ±0,4) PAREGGIO |
| 6+ T6 | 27,0 | 24,4 (-2,6 ±0,6) PAREGGIO | 29,9 (+2,9 ±0,6) PAREGGIO |
| Threat T7 | 25,0 | 23,5 (-1,5 ±0,7) PAREGGIO | 24,5 (-0,5 ±0,7) PAREGGIO |
| Threat T8 | 57,6 | 55,9 (-1,7 ±0,7) PAREGGIO | 55,6 (-2,0 ±0,8) PAREGGIO |
| Kill T9 | 32,8 | 33,9 (+1,1 ±0,7) PAREGGIO | 31,8 (-1,1 ±0,8) PAREGGIO |
| Kill T10 | 64,8 | 64,6 (-0,1 ±0,7) PAREGGIO | 63,9 (-0,8 ±0,8) PAREGGIO |
| Goal T7 | 15,1 | 16,1 (+1,0 ±0,4) PAREGGIO | 11,3 (-3,8 ±0,6) meglio la lista |
| Goal T8 | 32,3 | 33,6 (+1,3 ±0,6) PAREGGIO | 24,6 (-7,7 ±0,9) meglio la lista |
| Goal T9 | 50,6 | 51,6 (+1,0 ±0,6) PAREGGIO | 41,0 (-9,5 ±0,9) meglio la lista |
| Goal T10 | 66,4 | 66,8 (+0,4 ±0,6) PAREGGIO | 58,2 (-8,3 ±0,9) meglio la lista |

- **Senza Buried Alive:** i cali sulla creatura 6+ sono statisticamente reali ma sotto la soglia di 3 punti. Si indebolisce Living Death (engine/recursion da 34,2 a 28,2; sweeper da 31,2 a 26,0).
- **Careful Study:** è la prima in ordine alfabetico tra le carte taggate `discard`/`loot`/`outlet` mostrate da tag.json, ed è legale nei colori. Il suo `discard` lavora all'89,6%. Il calo del goal dipende anche dal fatto che si toglie un payoff del goal (Blastoneuron).
- **Limite di questa prova:** è uno scarto una tantum. Non misura un outlet ripetibile come Putrid Imp.
- **Non misurato:** le due varianti senza comandante.

## Comandi e metodo
- `deck.py analyze` sulla lista.
- `tags.py validate` con `muldrotha.json` e con `senza2.json`. Non ho visto `ERRORE`; ho letto solo la coda dell'output, con note "solo Scryfall".
- `sim.py run ... --goal ramp:2,selfmill:2,payoff:2 --games 10000`, nei due scenari.
- `sim.py compare` dà il margine solo sul goal. Per 6+, threat e kill ho usato uno script temporaneo, `/tmp/claude-0/s/206943203193/scratchpad/m/cmp.py`, che importa `sim.py` e applica la stessa formula appaiata con gli stessi semi.
- Non ho modificato liste, tag o script. `mtg/liste/muldrotha-finale.txt` e `mtg/tag/muldrotha.json` risultavano già modificati e non committati in git all'inizio.

**Impronta:** `lista=d807b7c9 modello=be0251c0 tag=b31e3d2b`

**Limiti che contano qui:** non ci sono bloccanti, rimozioni o avversari. X vale 0. Non sono simulate copie, scelta dei bersagli, terre extra per turno né la pedina-copia di Blastoneuron.

**Memoria:** ho visto solo l'indice nello snapshot, che segnala una nota "le scelte dell'utente prevalgono su quelle degli agenti". Non l'ho aperta perché non incide su questa misura. Non ho nulla di nuovo da salvare.

---

# Misura precedente: confronti tra carte, con Wound Reflection ancora in lista

Autore: `mtg-math`. Testo integrale.

## Misura del mazzo Muldrotha (muldrotha-finale)

**Impronta:** `lista=4125505a modello=be0251c0 tag=4d650797`

### In breve
- **Posto di Wound Reflection:** con il comandante è PAREGGIO con tutte e sei le candidate sul danno. Solo senza comandante Ibex risulta meglio (kill).
- **Palantír contro Morbid:** PAREGGIO, in entrambi gli scenari. Il dato non conferma né smentisce che Palantír sia "molto meglio".
- **Terre:** 34 regge. 32 è peggio; 33 e 35 sono pareggi; 36 è al limite della soglia.
- **Goal:** arriva al 50% al turno 9 e non raggiunge l'80% entro il 10. Il collo di bottiglia è `payoff`.

### Comandi
- `sim.py run <lista> <tag> --goal ramp:2,selfmill:2,payoff:2 --games 10000`, con `muldrotha.json` e con `senza.json`.
- `sim.py run ... --goal ramp:2`, poi `selfmill:2` e `payoff:2`, nei due scenari.
- `sim.py compare ... --add "Lord of Extinction" --cut "Wound Reflection" --games 5000`, `tags.py validate`, `deck.py analyze`, `report.py impronta`.
- **Sui confronti:** `compare` riporta `danger` per prima e dopo, ma **senza margine né `significant`** (li dà solo per il goal). Invece delle due `run` ho usato `/tmp/claude-0/s/206943203193/scratchpad/m/cmp.py`. Usa lo stesso `sim.play`, gli stessi semi e la stessa formula del margine, applicata anche a threat e kill. Su Lord coincide con `compare` (goal T10 -1,4; kill T10 63,2 -> 61,7). Senza comandante e tutti gli altri cambi vengono da questo script.
- Un lotto è fallito per HTTP 429 di Scryfall (`tags.members` lo interroga a ogni esecuzione). L'ho rilanciato e i risultati sono completi.

## 1. Base (10000 partite; % cumulata per turno)

| Con comandante | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | T9 | T10 |
|---|---|---|---|---|---|---|---|---|---|---|
| goal | 0 | 0 | 0 | 0 | 0,4 | 4,7 | 15,2 | 31,4 | 50,0 | 66,5 |
| ramp:2 | 0 | 8,0 | 39,5 | 58,9 | 71,1 | 77,5 | 83,3 | 88,6 | 93,1 | 96,1 |
| selfmill:2 | 0 | 1,9 | 9,2 | 25,8 | 46,7 | 65,2 | 79,4 | 87,5 | 91,9 | 94,5 |
| payoff:2 | 0 | 0 | 0 | 0,2 | 1,1 | 6,7 | 17,5 | 33,2 | 49,9 | 64,9 |
| comandante lanciato | 0 | 0 | 1,3 | 18,1 | 53,7 | 85,0 | 92,6 | 96,2 | 98,1 | 99,0 |
| creatura 6+ | 0 | 0,1 | 1,1 | 3,9 | 9,0 | 27,7 | 53,1 | 71,4 | 83,9 | 91,7 |
| threat | 0 | 0 | 0 | 0,2 | 1,0 | 5,9 | 24,8 | 56,5 | 79,5 | 90,4 |
| kill | 0 | 0 | 0 | 0 | 0 | 0 | 0,8 | 7,7 | 31,1 | 63,2 |

| Senza comandante | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | T9 | T10 |
|---|---|---|---|---|---|---|---|---|---|---|
| goal | 0 | 0 | 0 | 0,1 | 1,2 | 5,0 | 11,8 | 20,5 | 29,5 | 39,0 |
| ramp:2 | 0 | 8,0 | 39,5 | 58,9 | 71,1 | 77,6 | 83,5 | 88,5 | 92,5 | 95,2 |
| selfmill:2 | 0 | 1,9 | 9,4 | 28,0 | 51,9 | 68,1 | 77,9 | 84,9 | 89,5 | 92,3 |
| payoff:2 | 0 | 0 | 0 | 0,4 | 2,1 | 7,0 | 14,4 | 22,7 | 31,0 | 40,2 |
| creatura 6+ | 0 | 0,1 | 1,1 | 5,3 | 16,4 | 36,6 | 54,8 | 67,8 | 76,6 | 83,0 |
| threat | 0 | 0 | 0 | 0,3 | 1,7 | 7,4 | 21,5 | 42,3 | 60,4 | 72,6 |
| kill | 0 | 0 | 0 | 0 | 0 | 0,1 | 0,8 | 5,1 | 18,4 | 38,4 |

- **Piano:** con comandante il 50% è al turno 9 e l'80% non arriva. Senza, non arriva nemmeno il 50%.
- **Pericolosità:** con comandante threat supera il 50% al T8 e kill il 50% al T10.
- **Stime `opp` a x0,8 / x1,2:** goal T10 64,6 / 67,8 con comandante e 37,7 / 40,6 senza. La conclusione non cambia.
- **Collo di bottiglia:** `payoff`. Nella lista ci sono solo 5 carte con quel tag: Blastoneuron, Sidisi, Syr Konrad, Teval, Meathook. Le run a tag singolo cambiano la priorità di lancio, perciò `payoff:2` da solo (64,9) non è identico al goal.
- **Mana:** non è il primo limite. Al T6 il mana medio è 7,72 e lo speso 6,83; il color screw al T4 è 6,2%. La terra mancata al T6 è però al 42,2% e restano in media 5,83 carte in mano a fine partita.
- **Draw (almeno una fonte usata, T4 / T5 / T6):** 36,2 / 47,2 / 62,1 con comandante; 39,0 / 50,4 / 58,4 senza.
- **Ramp:** 20 carte su 21 hanno works_pct >= 90, in entrambi gli scenari. Sotto c'è solo Teval (88,2 con, 89,5 senza; `opp` 90 e serve una terra nel cimitero o macinata).

### Le 8 carte non-terra che funzionano meno
Per ogni carta è preso il tag peggiore.

| Carta (tag) | works con / senza | pescata, con | Cosa manca | Origine |
|---|---|---|---|---|
| Living Death (sweeper) | 30,5 / 44,3 | 25,0 | 2 creature nel cimitero (soglia del tagger) | mazzo / tempo |
| Cyclonic Rift (sweeper) | 39,5 / 47,4 | 25,1 | 7 mana; come rimozione è al 90,2 | mana |
| Braids (draw) | 68,8 / 68,9 | 65,6 | un altro permanente; `opp` 70 | avversari |
| Seal of Primordium | 69,7 / 69,0 | 41,5 | `opp` 70 | avversari |
| Palantír | 69,9 / 69,8 | 80,3 | `opp` 70 | avversari |
| Avacyn | 70,4 / 69,6 | 46,6 | `opp` 70 | avversari |
| Mystic Remora | 70,5 / 71,2 | 81,9 | `opp` 70 | avversari |
| Haywire Mite | 70,7 / 69,9 | 59,4 | 2 mana; `opp` 70 | avversari |

Wound Reflection ha works 100 ma pescata 61,3: la condizione c'è, è il costo a ritardarla.

## Legenda dei confronti
- 5000 partite. Delta in punti percentuali rispetto alla lista attuale, ± margine al 95%.
- "Meglio" o "peggio" solo se significativo e di almeno 3 punti; il resto è PAREGGIO.
- Base a 5000 partite con comandante: threat T7/T8 24,4 / 56,4; kill T9/T10 31,3 / 63,2.
- Base senza: threat 21,3 / 42,4; kill 18,0 / 38,1.

## 2. Posto di Wound Reflection

**Con comandante**

| Entra | threat T7 | threat T8 | kill T9 | kill T10 | goal T10 | Verdetto |
|---|---|---|---|---|---|---|
| Lord of Extinction | -0,4±0,5 | -0,7±0,6 | -1,8±0,7 | -1,5±0,7 | -1,4±0,5 | PAREGGIO |
| Pathbreaker Ibex | +0,6±0,4 | +1,0±0,4 | +1,4±0,5 | +1,8±0,5 | +0,1±0,2 | PAREGGIO |
| Overwhelming Stampede | +0,7±0,4 | +0,2±0,4 | -1,2±0,5 | -1,2±0,4 | +0,2±0,2 | PAREGGIO |
| Earthshaker Giant | +0,5±0,4 | +0,4±0,4 | -1,0±0,5 | -0,1±0,5 | -0,1±0,3 | PAREGGIO |
| Kishla Skimmer | 0,0±0,5 | -0,9±0,5 | -2,6±0,7 | -1,8±0,6 | **+7,0±0,8** | PAREGGIO sul danno; goal meglio |
| Finale of Devastation | -0,6±0,3 | -1,3±0,4 | -2,3±0,5 | -2,0±0,5 | +0,3±0,2 | PAREGGIO |

**Senza comandante**

| Entra | threat T7 | threat T8 | kill T9 | kill T10 | goal T10 | Verdetto |
|---|---|---|---|---|---|---|
| Lord of Extinction | -0,6±0,5 | -0,1±0,6 | -0,2±0,6 | +0,1±0,7 | -1,0±0,5 | PAREGGIO |
| Pathbreaker Ibex | +1,3±0,5 | +2,1±0,6 | **+3,0±0,5** | **+3,8±0,6** | +0,1±0,2 | meglio sul kill (T9 al limite della soglia) |
| Overwhelming Stampede | -0,3±0,4 | -0,4±0,5 | -0,7±0,4 | -1,3±0,5 | 0,0±0,3 | PAREGGIO |
| Earthshaker Giant | -0,2±0,5 | 0,0±0,6 | -1,1±0,5 | -1,5±0,6 | -0,4±0,4 | PAREGGIO |
| Kishla Skimmer | -0,8±0,5 | -1,6±0,6 | -1,5±0,5 | -2,2±0,6 | **+5,8±0,7** | PAREGGIO sul danno; goal meglio |
| Finale of Devastation | -1,4±0,4 | -2,0±0,5 | -1,5±0,4 | -1,8±0,5 | 0,0±0,3 | PAREGGIO |

- **works / pescata con comandante:** Lord 37,9 / 40,4; Ibex 68,7 / 38,4; Stampede 82,3 / 51,3; Giant 87,7 / 66,0; Finale 88,9 / 20,3; Kishla 98,5 / 90,2.
- **Carte spente dal taglio (con comandante):** nessuna. Senza, con Giant Jarad sale da 81,4 a 85,1.
- **Stime `opp` x0,8 / x1,2 (Ibex e Kishla):** i verdetti non cambiano.
- **Limiti:** il guadagno di goal di Kishla è in parte per costruzione, perché aggiunge una carta `payoff`. Lord ha soglia 10 carte e nessuna evasione. Finale è simulata solo con X=10 (12 mana), senza la ricerca della creatura. Ibex, Stampede, Giant hanno soglie di creature scelte dal tagger. Wound è approssimata (finisher richiede una creatura).

## 3. Posto di Palantír of Orthanc

| Entra / scenario | threat T7 | threat T8 | kill T9 | kill T10 | goal T10 | Verdetto |
|---|---|---|---|---|---|---|
| Morbid, con | -0,2±0,6 | -1,5±0,6 | -1,3±0,6 | -1,7±0,6 | -1,2±0,6 | PAREGGIO |
| Morbid, senza | -1,0±0,5 | -2,2±0,6 | -1,0±0,5 | -2,4±0,6 | -1,2±0,5 | PAREGGIO |
| Kishla, con | -0,2±0,5 | -1,0±0,6 | -0,8±0,6 | -1,3±0,6 | **+5,4±0,7** | PAREGGIO sul danno; goal meglio |
| Kishla, senza | -1,0±0,5 | -1,9±0,6 | -0,8±0,5 | -1,8±0,6 | **+4,1±0,7** | PAREGGIO sul danno; goal meglio |

- **Pescate medie usate entro T10:** con comandante Palantír 3,58, Morbid 3,34, Kishla 3,57; senza 1,77, 1,75, 1,77.
- **works / pescata con comandante:** Morbid 70,6 / 61,8; Kishla 98,5 / 92,4.
- **Stime `opp` x0,8 / x1,2:** verdetti invariati.
- **Limiti:**
  - Morbid è sottostimato, perché pesca solo dai tuoi sacrifici.
  - Di Palantír non è modellato profetizza 2, quindi anche lui è approssimato.
  - Kishla contro Morbid non è stato confrontato direttamente.
  - Il goal non conta `draw`, e il vantaggio di Kishla sul goal viene dal tag `payoff`.
  - Nessuna carta risulta spenta.

## 4. Gray Merchant -> Pathbreaker Ibex

| Scenario | threat T7 | threat T8 | kill T9 | kill T10 | goal T10 | Verdetto |
|---|---|---|---|---|---|---|
| con | **-4,7±0,8** | **-3,0±0,8** | +0,6±0,8 | +1,4±0,8 | +2,4±0,6 | peggio sul threat, pari sul kill |
| senza | **-3,6±0,8** | -1,2±0,9 | +2,8±0,8 | **+4,7±0,9** | +2,6±0,6 | misto: peggio al threat T7, meglio al kill T10 |

- **Nessun vincitore complessivo.**
- **Carte toccate:** con comandante Living Death scende (recursion 33,8 -> 30,5; sweeper 31,0 -> 28,0).
- **Stime `opp`:** senza comandante il kill T9 passa la soglia a x1,2 (+3,0) ma non a x0,8 (+2,8), quindi quel turno non è solido.

## 5. Terre (base 34)

| Terre | Cambio |
|---|---|
| 32 | -Forest, -Island, +Aether Spellbomb, +Seal of Removal |
| 33 | -Forest, +Aether Spellbomb |
| 35 | -Executioner's Capsule, +Swamp |
| 36 | -Capsule, -Swan Song, +Swamp, +Forest |

| Terre / scenario | threat T7 | threat T8 | kill T9 | kill T10 | com. entro T6 | mulligan | Verdetto |
|---|---|---|---|---|---|---|---|
| 32 con | -1,2±0,7 | -2,5±0,8 | -2,2±0,8 | **-3,2±0,8** | **-3,4±0,7** | +4,0±0,6 (peggio) | peggio |
| 32 senza | -1,5±0,6 | -2,5±0,7 | -1,9±0,6 | **-3,0±0,8** | n/a | +4,0±0,6 (peggio) | peggio |
| 33 con | -0,5±0,5 | -1,3±0,6 | -1,5±0,5 | -1,9±0,6 | -1,6±0,5 | +1,9±0,4 | PAREGGIO |
| 33 senza | -0,8±0,4 | -1,2±0,5 | -0,8±0,4 | -1,3±0,6 | n/a | +1,9±0,4 | PAREGGIO |
| 35 con | +0,7±0,5 | +1,0±0,6 | +0,9±0,5 | +1,4±0,6 | +1,2±0,4 | -1,8±0,4 | PAREGGIO |
| 35 senza | +1,0±0,4 | +1,1±0,5 | +0,6±0,4 | +0,9±0,5 | n/a | -1,8±0,4 | PAREGGIO |
| 36 con | +1,4±0,7 | +2,2±0,7 | +2,4±0,7 | **+3,0±0,7** | **+3,0±0,6** | -3,3±0,5 (meglio) | meglio al limite |
| 36 senza | +1,8±0,6 | +2,2±0,7 | +1,5±0,6 | +2,2±0,7 | n/a | -3,3±0,5 (meglio) | PAREGGIO sul danno |

- Per il mulligan un delta negativo è un miglioramento. Lo script etichetta il segno al contrario, e qui è corretto.
- La base è mulligan 24,2 e comandante entro T6 84,8.
- **Limiti:** 36 toglie due carte di interazione che il simulatore non valorizza (nessun avversario). Il guadagno di +3,0 è esattamente la soglia e c'è solo con comandante.
- **Carte toccate:** a 32 Cyclonic Rift sweeper scende da 40,8 a 36,9 (con).

## 6. Chiusure sostituite una alla volta con una Forest

| Tolta | kill T10 con | kill T10 senza | Verdetto | Altro |
|---|---|---|---|---|
| Archfiend of Despair | **-4,6±0,8** | **-7,8±0,9** | peggio senza di lui | kill T9 -4,0 / -4,8 |
| Syr Konrad | **-3,9±0,8** | **-4,7±0,8** | peggio | goal T10 -9,4 / -12,6 |
| Craterhoof Behemoth | **-3,1±0,8** | **-5,2±0,8** | peggio | kill T9 -5,0 / -4,2 |
| Blastoneuron | -2,3±0,8 | -0,7±0,7 | PAREGGIO sul kill | goal T10 -8,9 / -9,0 (serve al piano) |
| Living Death | +1,9±0,6 | -1,2±0,7 | PAREGGIO | |
| Jarad | +1,0±0,6 | -0,9±0,7 | PAREGGIO | |

Ogni sostituzione porta anche a 35 terre. La riga 35 della sezione 5 (+1,4 / +0,9 al kill T10, con un taglio diverso) indica che il contributo netto delle carte può essere un po' più alto di quello mostrato. Senza Archfiend, Jarad senza comandante scende da 81,4 a 76,1.

## Limiti generali
- Non ci sono avversari, bloccanti o rimozioni, e i permanenti non vengono distrutti. Il comandante non muore mai: "senza comandante" è l'estremo opposto, non uno scenario di rimozione realistico.
- X vale 0 e non sono modellate terre extra, costi alternativi né copie.
- Essere più veloci da soli non significa essere più forti al tavolo. Qui non è misurato il valore di interazione e protezione.
- Non ho modificato tag, liste o script. L'unico file nuovo di rilievo è `cmp.py` nella cartella temporanea indicata sopra.
