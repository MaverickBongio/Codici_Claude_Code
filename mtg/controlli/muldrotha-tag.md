# Controllo dei tag: Muldrotha

Autore: `mtg-scryfall`. Tag controllati: impronta `20769b6b`. Testo integrale.

CONTROLLO TAG, 18 carte di mtg/tag/muldrotha.json. Testi letti con `scryfall.py card`. Per interpretare i campi ho letto anche mtg/sim.py e mtg/tags.py. Nessun file modificato. I punti sul motore vengono dalla lettura del codice, senza simulazioni di prova.

## 1. Carte corrette (restano solo approssimazioni dichiarate o limiti del motore)
Gray Merchant of Asphodel, Life // Death, Buried Alive

## 2. Errori nei tag
"CAMBIA" = cambia i risultati; "trasc." = trascurabile.

**Blastoneuron**
- CAMBIA. "When this creature enters, exile target creature card..." e "Whenever one or more cards leave your graveyard" sono due vie indipendenti. Il `why` dice "oppure", ma `needs` è un oggetto `{left:any, graveyard:smallcreature}`, cioè un AND. Serve una lista di due alternative.
- CAMBIA. L'esilio dell'ETB fa uscire una carta dal cimitero, quindi drena 1. Il tag ha solo l'hit `left:any` e l'esilio non è simulato: il drain dell'ETB manca.
- CAMBIA (in parte dichiarato). "Create a token that's a copy of it. That token gains haste": ETB della copia, attacco e morte mancano. Il `why` dichiara solo "niente recursion".

**Craterhoof Behemoth**
- CAMBIA. "When this creature enters, creatures you control..." vale solo all'ingresso. Il tag `finisher` non ha `when: cast`, quindi resta in sospeso e viene contato anche se le 4 creature arrivano turni dopo.
- CAMBIA. "Haste" è assente: nel motore Craterhoof non attacca il turno in cui entra. Non esiste un campo per la rapidità.
- CAMBIA. "X is the number of creatures you control": `play:creature: 4` non conta le pedine (gli hit non le aggiungono a `play`) e conta solo le altre carte. La soglia 4 non è nel testo né nel `why`.

**Wound Reflection**
- CAMBIA (per il conteggio `finisher`). "loses life equal to the life they lost this turn": nessun `needs`, quindi è `finisher` anche senza alcuna fonte di danno. Il danno calcolato con `double` è corretto.
- trasc. `when: next_turn`, ma l'effetto vale già alla fine del turno in cui entra.

**Archfiend of Despair**
- trasc. "At the beginning of each end step": il tag dice `next_turn`, ma raddoppia già nel turno d'ingresso.
- trasc. "Your opponents can't gain life" è assente (la vita guadagnata non è modellata).

**Jarad, Golgari Lich Lord**
- CAMBIA. "Jarad gets +1/+1 for each creature card in your graveyard": il tag mette `power: 4` fisso, la forza stampata è 2/2. Il `why` non lo dichiara.
- CAMBIA. "{1}{B}{G}, Sacrifice another creature": `finisher` chiede `mana: 7` e una creatura qualsiasi. Con Jarad già in campo bastano 3 mana. La condizione conta anche una 1/1, mentre `fling` usa solo creature con forza 8+.
- CAMBIA (minore). "Sacrifice a Swamp and a Forest: Return this card from your graveyard": nessun tag `recursion`.
- trasc. Il `why` dice "solo dal turno dopo", ma il tag `finisher` (`when: any`) può essere contato nel turno del lancio.

**Syr Konrad, the Grim**
- CAMBIA. "{1}{B}: Each player mills a card": `mill_turn: 0.5` scatta senza pagare mana e senza condizioni. Il valore 0.5 non è spiegato.
- CAMBIA. `selfmill` richiede `mana: 7`: l'attivazione costa 2 e il 7 serve solo nel turno in cui lo lanci (5 + 2).
- trasc. `finisher` con soglia 4: numero scelto dal tagger, non dal testo.

**Teval, the Balanced Scale**
- CAMBIA. "mill three cards": `mill_turn: 2`, non dichiarato.
- CAMBIA. "return a land card from your graveyard to the battlefield" si ripete a ogni attacco: `mana: 1` è accreditato una volta sola.
- CAMBIA. "Whenever one or more cards leave your graveyard": il ritorno della terra non sposta nessuna carta, quindi l'attacco di Teval non genera il proprio Zombie né attiva Blastoneuron o Konrad.

**Sidisi, Brood Tyrant**
- CAMBIA. "mill three cards": `mill_turn: 2`, non dichiarato.
- CAMBIA. "put into your graveyard from your library": `fill:creature` include anche morti dal campo (e, per la condizione `payoff`, anche gli scarti). Sidisi crea Zombie quando muore una creatura.
- CAMBIA. "Whenever Sidisi enters ... mill three": il motore esegue `mill` prima di registrare l'hit (`resolve`), quindi lo Zombie dell'ETB non viene mai creato.

**Living Death**
- CAMBIA. "then sacrifices all creatures they control": assente. Le tue creature in campo restano, si sommano a quelle rianimate e non generano trigger di morte. Il `why` non lo dichiara.
- trasc. "Each player": il ritorno delle creature avversarie è assente, e `sweeper` ha solo `opp: 90`.

**Victimize**
- CAMBIA. "Sacrifice a creature. If you do": il sacrificio non avviene. La creatura resta in campo, senza trigger di morte né ingresso nel cimitero. Il `why` lo descrive ma non dice che non è simulato.
- CAMBIA (motore). I `needs` sono giusti ma limitano solo il conteggio dei tag: `ready()` ignora le condizioni per le carte con `reanimate`, quindi rianima 2 anche senza creature da sacrificare.
- trasc. "tapped": manca `locked`, che però impedirebbe anche gli attacchi successivi, quindi è giusto non usarlo.

**Archon of Cruelty**
- CAMBIA (per il conteggio `removal`). "target opponent sacrifices a creature or planeswalker": nessun tag `removal`.
- trasc. "You draw a card" a ogni attacco: `cards_turn: 0.8`, non spiegato.

**Sheoldred, Whispering One**
- CAMBIA (per `removal`/`sweeper`). "At the beginning of each opponent's upkeep, that player sacrifices a creature": il `why` lo cita, ma non c'è nessun tag corrispondente.
- trasc. Swampwalk ignorato.

**Braids, Arisen Nightmare**
- CAMBIA. "you may sacrifice...": il sacrificio non avviene. Nessun permanente va nel cimitero (niente combustibile per Muldrotha, niente trigger). Il `why` dice "Sacrifica un altro permanente" senza avvisare.
- CAMBIA. "that player loses 2 life and you draw a card" per ogni avversario che non sacrifica: `drain: 1` e `cards_turn: 1` (fino a 2 vite e 3 carte), senza spiegare la media usata.
- trasc. L'hit drain non è limitato da `needs` né da `opp`.
- trasc. Il testo non dice "another": Braids può sacrificare se stessa, mentre `play:any` la esclude.

**Massacre Wurm**
- trasc. "Whenever a creature an opponent controls dies": simulato solo come drain 3 all'ingresso, le morti successive mancano.
- trasc. `finisher: next_turn`, ma il drain è all'ingresso. L'hit ignora `opp: 70`.

**Palantír of Orthanc**
- trasc. "If that player doesn't, you mill X": `selfmill` è accreditato subito e sempre, prima del primo end step.
- trasc. "scry 2" non è simulato.
- trasc. `draw` con `opp: 50` si tira una volta per partita, mentre il motore rifà il 50% a ogni turno.

## 3. Approssimazioni dichiarate nel `why` (non errori)
- Jarad: fling solo con forza 8+ e dal turno dopo.
- Blastoneuron: copia temporanea, nessuna recursion.
- Life // Death: solo la metà Death; la vita persa è descritta.
- Living Death: richiede 2 creature nel tuo cimitero per non lanciarla a vuoto, anche per `sweeper`.
- Archon: `drain: 1` equivale ai 3 danni su un solo avversario.
- Massacre Wurm: stima di 1,5 morti per avversario.

## 4. Limiti del motore (non risolvibili dal solo tag, ma pesano su queste carte)
- `bury` (Buried Alive) non emette l'evento `fill`: Konrad e Sidisi non si attivano. CAMBIA.
- Anche lo scarto non emette `fill`.
- Ogni carta rianimata emette un `left` separato: con Living Death, Teval e Blastoneuron si attivano una volta per creatura invece che una volta sola ("one or more"). CAMBIA.
- La docstring di sim.py dichiara non modellati i sacrifici diversi da `sac`. Questo riguarda Victimize, Living Death e Braids, elencati sopra perché il loro `why` non lo dice.

---

# Secondo giro, parte A

**Controllo tag su `/home/user/Codici_Claude_Code/mtg/tag/muldrotha.json`, 30 carte.** Testo letto con `scryfall.py card`, confrontato con il tag e, dove serviva, con `mtg/sim.py`. Nessun file modificato. Non ho lanciato simulazioni, quindi le gravità sono una valutazione dal codice e non sono misurate.

**Carte corrette**
Muldrotha, the Gravetide; Animate Dead; Arcane Signet; Birds of Paradise; Dimir Signet; Eternal Witness; Farseek; Glen Elendra Archmage; Golgari Signet; Haywire Mite; Lotus Cobra; Mesmeric Orb; Necromancy; Nyx Weaver; Plaguecrafter; Ripples of Undeath; Sakura-Tribe Elder; Satyr Wayfinder; Seal of Primordium; Simic Signet; Skull Prophet.

Note su queste, non errori del tagger:
- Eternal Witness e Nyx Weaver: il ritorno della carta in mano conta come tag `recursion`, ma nessuna carta torna davvero in mano nella simulazione.
- Animate Dead: il -1/-0 manca (trascurabile).

**Errori**

1. **Grave Researcher // Reanimate**, cambia i risultati.
   - Testo: "if there are three or more creature cards in your graveyard, this creature becomes prepared" e il retro "Put target creature card from a graveyard onto the battlefield".
   - Tag: `recursion` ed `engine` con `graveyard:creature 3` e `mill_turn 0.7`, ma nessun `reanimate`. I compiti vengono contati e nessuna creatura torna in campo.
   - Giusto: rianima 1 al mantenimento quando la condizione è vera (costo {B}).
   - Limite del formato: `hits {"on":"upkeep","reanimate":1}` esiste ma non accetta la condizione "3 creature". Senza condizione sovrastimerebbe. Se resta così, il `why` deve dirlo.

2. **Black Market Connections**, cambia i risultati (moderato).
   - Testo: "Hire a Mercenary — Create a 3/2 colorless Shapeshifter creature token with changeling. You lose 3 life."
   - Tag: solo Tesoro e carta; la pedina manca e il `why` non lo dichiara.
   - Giusto: fino a una pedina di forza 3 per turno (`hits` `on: upkeep` o `turn`, `tokens: 3`), dal turno dopo il lancio. Il modo è facoltativo, quindi ometterlo è accettabile solo se dichiarato.

3. **Oko, Thief of Crowns**, cambia i risultati (moderato).
   - Testo: "+2: Create a Food token" e "+1: Target artifact or creature loses all abilities and becomes a green Elk creature... 3/3". Si usa una sola abilità a turno.
   - Tag: `removal` più `hits` `on: turn`, `tokens: 1.5` (count 1).
   - Giusto: al massimo una creatura 3/3 ogni due turni (Cibo, poi Alce), mai nel turno d'ingresso, e solo se il +1 non va in rimozione.
   - Effetto: il tag crea una creatura al turno, anche nel turno del lancio. Raddoppia il numero di creature, che pesa sulle carte che le contano (Craterhoof, per esempio). Il valore 1.5 non è spiegato nel `why`.

4. **Field of the Dead**, cambia i risultati (moderato, solo a partita avanzata).
   - Testo: "create a 2/2 black Zombie creature token".
   - Tag: solo `finisher`; nessuna pedina in `makes` o `hits`, e il `why` non dichiara l'assenza.
   - Limite del formato: non c'è un evento landfall e gli `hits` non hanno condizioni.
   - Soglia: il tag chiede `play:land 7` (altre carte, quindi 8 terre in tutto), mentre il testo ne chiede 7 con nomi diversi, Field compreso. Lo scarto è dichiarato come approssimazione, con 6 Forest, 5 Swamp e 4 Island in lista: trascurabile.

5. **Icetill Explorer**, trascurabile (tocca solo la percentuale di `selfmill`).
   - Testo: "You may play lands from your graveyard."
   - Tag: seconda alternativa di `selfmill` = `graveyard:land 1` **e** `play:gylands 1`.
   - Giusto: basta `graveyard:land 1`. `play:` conta solo le altre carte, quindi oggi Icetill non soddisfa la condizione da solo, pur essendo lui stesso ciò che permette di giocare la terra.

6. **The Meathook Massacre**, trascurabile o moderato (limite del formato).
   - Testo: "Whenever a creature you control dies, each opponent loses 1 life."
   - Tag: `payoff` contato, ma nessun drain; il `why` lo nomina, però non dice che non è simulato.
   - Non esiste un evento "muore" negli `hits`. `fill:creature` sarebbe sbagliato perché include le carte macinate.

7. **Perpetual Timepiece**, trascurabile.
   - Testo: "{T}: Mill two cards." È un artefatto non creatura, quindi si tappa anche nel turno d'ingresso.
   - Tag: solo `mill_turn 2`, che parte dal turno dopo.
   - Giusto: anche `mill: 2`.

8. **Springbloom Druid**, trascurabile (limite del formato).
   - Testo: "you may sacrifice a land".
   - Tag: la terra sacrificata non finisce mai nel cimitero, dove Muldrotha potrebbe rigiocarla. Il netto di +1 mana è giusto.

9. **Hedge Maze**, trascurabile.
   - Testo: "surveil 1... You may put it into your graveyard."
   - Tag: `mill 1`, cioè la carta va sempre nel cimitero.
   - È ottimistico, ma `mill` viene troncato a intero (`int()` in `sim.py`), quindi 0.5 diventerebbe 0. Lascerei così.

---

# Secondo giro, parte B

CONTROLLO TAG `/home/user/Codici_Claude_Code/mtg/tag/muldrotha.json` (29 carte; testo letto con `scryfall.py card`; non ho modificato nulla). Ho controllato i comportamenti anche su `mtg/sim.py`.

**Corrette**
Toxic Deluge, Sol Ring, Talisman of Dominance, Talisman of Resilience, Millikin, Sylvan Caryatid, Nature's Lore, Three Visits, Stitcher's Supplier (la parte "or dies" manca, ma è dichiarata), Executioner's Capsule, Reanimate, Swan Song, An Offer You Can't Refuse, Cyclonic Rift, Overwhelming Stampede, The One Ring (`cards_turn` 2 è prudente).

**Errori che cambiano i risultati**

1. **Finale of Devastation**
   - Testo: "If X is 10 or more, creatures you control get +X/+X and gain haste".
   - Tag: `cost "{8}{G}{G}"` (10 mana, X=8), `overrun "creatures"`.
   - Giusto: `cost "{10}{G}{G}"` (12 mana) e `overrun 10` (X, non il numero di creature).
   - La rapidità data a tutte le creature non è esprimibile: `haste` vale solo per la carta stessa. Il testo non dà travolgere, mentre il simulatore tratta ogni overrun come evasivo (limite del simulatore).
   - La ricerca della creatura non è modellata, ed è dichiarato solo in parte nel `why`.

2. **Earthshaker Giant**
   - Testo: "When this creature enters, other creatures you control get +3/+3".
   - Tag: `finisher` senza `when` (quindi `any`).
   - Giusto: `when: "cast"`. Ora, se entra con meno di 4 creature, il compito resta in attesa e si conta più tardi, quando l'ETB è già passato.

3. **Mystic Remora**
   - Testo: "Cumulative upkeep {1}... sacrifice it unless you pay".
   - Tag: `cards_turn 0.8` senza limite di durata.
   - Il simulatore non fa pagare l'upkeep e non la sacrifica mai, quindi pesca fino a fine partita e la pescata è molto sovrastimata.
   - Proposta (stima, il numero 2 è mio): `cards: 2`, `cards_turn: 0`, `sac: true`, così finisce nel cimitero ed è rigiocabile con Muldrotha.

4. **Kishla Skimmer**
   - Testo: "Whenever a card leaves your graveyard during your turn, draw a card... only once each turn".
   - Tag: `cards_turn 0.8`. Dopo una sola uscita dal cimitero pesca per sempre.
   - Giusto, ed esprimibile: `hits: [{"on": "left:any", "draw": 1, "limit": 1}]` con `cards_turn 0`, mantenendo i tag.

5. **Lord of Extinction**
   - Testo: solo forza e costituzione uguali alle carte nei cimiteri, senza rapidità né travolgere.
   - Tag: `finisher` contato subito (`when any`).
   - Giusto: `when: "next_turn"`, come Avacyn e Ibex. L'eccezione è Jarad in campo, che può sacrificarlo subito.

6. **Pathbreaker Ibex**
   - Testo: "Whenever this creature attacks, creatures you control... get +X/+X".
   - Tag: `finisher` senza alcuna condizione né `opp`. Si conta anche con l'Ibex da sola in campo.
   - Stampede e Giant richiedono `play:creature 4`; per coerenza qui servirebbe `play:creature 3` (le altre). La soglia è una convenzione, non sta nel testo.
   - È in sideboard, quindi pesa solo nei confronti.

7. **Morbid Opportunist** (stima ottimistica, non un errore di lettura)
   - Testo: "Whenever one or more other creatures die, draw a card".
   - Tag: `cards_turn 0.8`, `opp 80`, nessuna condizione. Pesca anche senza alcuna fonte di morti.
   - Il formato non ha un evento "muore", quindi non è esprimibile esattamente. Un confronto simulato con Palantír favorisce probabilmente Morbid oltre il reale.

**Errori trascurabili**

| Carta | Testo | Tag | Giusto |
|---|---|---|---|
| Undercity Sewers, Underground Mortuary | "You may put it into your graveyard" | `mill 1`, sempre nel cimitero e contata come macinata | leggermente sotto 1 |
| Pernicious Deed | "{X}, Sacrifice this enchantment" (nessun tap né attesa) | `when next_turn` | attivabile subito se c'è il mana |
| Wayfarer's Bauble | "{2}, {T}, Sacrifice" (è un artefatto, niente attesa) | `next_turn` | attivabile lo stesso turno con 3 mana |
| Avacyn, Angel of Horror | "another nontoken creature you control dies" | `protection` con `play:creature 1` | la condizione conta anche le pedine; Avacyn protegge già se stessa |
| Hedron Crab | "target player mills three" per ogni terra | `mill_turn 2` | stima ragionevole, ma il `why` non la dichiara prudente; `mill_turn` si applica anche se `needs` è falso |

**Limite del simulatore, non del tag**
Il mana di attivazione di Bauble, Capsule e Deed non viene mai speso: `needs mana` controlla solo il totale disponibile.

**Nota sulla lista**
Lord of Extinction, Overwhelming Stampede, Earthshaker Giant, Finale of Devastation, Kishla Skimmer e Morbid Opportunist non sono in `mtg/liste/muldrotha-finale.txt`, quindi i loro errori pesano solo se vengono provate come candidate. Pathbreaker Ibex è in sideboard.

---

# Controllo finale

Controllo tag di `/home/user/Codici_Claude_Code/mtg/tag/muldrotha.json`, 30 carte, senza leggere `mtg/controlli/`. Nessun file della repo modificato.

**Carte corrette (26):** Craterhoof Behemoth; Archfiend of Despair; Jarad, Golgari Lich Lord; Syr Konrad, the Grim; Teval, the Balanced Scale; Sidisi, Brood Tyrant; Living Death; Archon of Cruelty; Braids, Arisen Nightmare; Massacre Wurm; Palantír of Orthanc; Gray Merchant of Asphodel; Black Market Connections; Oko, Thief of Crowns; Field of the Dead; Icetill Explorer; The Meathook Massacre; Perpetual Timepiece; Mystic Remora; Pathbreaker Ibex; Hedron Crab; Hedge Maze; Undercity Sewers; Underground Mortuary; Pernicious Deed; Wayfarer's Bauble.

**Errori residui**

Le percentuali vengono da una prova mia: 20.000 partite su `muldrotha-finale.txt`, goal `ramp:2,selfmill:2,payoff:2`, con le condizioni corrette applicate solo in memoria (script nello scratchpad, `/tmp/claude-0/s/206943203193/scratchpad/m.py`).

1. **Grave Researcher // Reanimate**, engine e recursion. **Cambia i risultati** (percentuale della carta).
   - Testo: "if there are three or more creature cards in your graveyard, this creature becomes prepared".
   - Tag: `needs {"graveyard:creature": 3}`, `when next_turn`.
   - Problema: in `sim.py` l'hit di mantenimento rianima (riga 654) prima di `check_pending` (riga 655). Con esattamente 3 creature ne restano 2 e il compito, appena svolto, non viene contato.
   - Valore giusto (approssimato): `[{"graveyard:creature": 3}, {"graveyard:creature": 2, "left:creature": 1}]`. In alternativa si corregge l'ordine o il conteggio in `sim.py`.
   - Effetto: works da 84,7% a 93,2%.

2. **Sheoldred, Whispering One**, engine e recursion. Stesso difetto. **Effetto piccolo**.
   - Testo: "At the beginning of your upkeep, return target creature card from your graveyard to the battlefield".
   - Tag: `needs {"graveyard:creature": 1}`. Se il bersaglio è l'unico, l'hit lo toglie prima del controllo.
   - Valore giusto: `[{"graveyard:creature": 1}, {"left:creature": 1}]`.
   - Effetto: works da 92,5% a 95,1%.

3. **Blastoneuron**, payoff. **Trascurabile**.
   - Testo: "When this creature enters, exile target creature card with mana value 3 or less from your graveyard".
   - Tag: `needs [{"left:any": 1}, {"graveyard:smallcreature": 1}]`, `when any`.
   - Problema: la seconda alternativa conta il payoff anche se una creatura piccola entra nel cimitero dopo l'ETB, quando non succede nulla.
   - Valore giusto: `{"left:any": 1}`. L'esilio dell'ETB la soddisfa già, perché la base è presa prima di `enter`.
   - Effetto: works da 99,7% a 99,5%.

4. **Victimize**, solo il `why`. **Trascurabile**.
   - Testo: "Choose two target creature cards".
   - Il `why` dice che "il motore può lanciarla con un solo bersaglio nel cimitero". Non è più vero: `ready()` (riga 521) ne richiede due. I valori del tag sono giusti.

Sul totale del goal, le correzioni 1-3 insieme non spostano niente di rilevante (turno 10: 66,1% prima e dopo). Il goal usato non include engine e recursion.

**Approssimazioni non dichiarate (limiti del simulatore, non errori di tag)**
- **Wayfarer's Bauble** e **Pernicious Deed**: il mana di attivazione ({2} e {X}) non viene pagato, quindi resta disponibile per altri lanci. Per la Bauble può gonfiare un po' i primi turni. Non l'ho misurato.
- **Pernicious Deed**: non distrugge i tuoi permanenti.

**Osservazione, a tua discrezione**
- **Gray Merchant**: è `finisher` senza soglia, mentre Craterhoof, Syr Konrad e Ibex ne hanno una. Il danno è simulato correttamente. Nella prova la devozione all'ingresso è al massimo 5 nel 16,6% dei casi (drain di 5 o meno per avversario), e in quei casi il tag conta comunque una chiusura. Non lo considero un errore bloccante.

**Verdetto: da correggere.** L'unico errore che sposta davvero un numero è Grave Researcher. Sheoldred va sistemata nello stesso modo, mentre Blastoneuron e Victimize sono rifiniture.

Dalla memoria non ho usato nulla e non ho niente di nuovo da salvare.

Le quattro correzioni sono state applicate da `mtg-tagger` con i valori indicati qui sopra (impronta `b31e3d2b`).

# Controllo dei 9 tutor (30 dicembre 2026)

Autore: `mtg-scryfall`. Carte: Demonic Counsel, Diabolic Intent, Grim Tutor, Diabolic Tutor, Final Parting, Jarad's Orders, Sidisi, Undead Vizier, Gravebreaker Lamia, Unmarked Grave.

Tutte OK. Due correzioni applicate, nessuna cambia le misure: completato il gruppo `reanimspell` (Dance of the Dead, Exhume, Persist, Diabolic Servitude) e precisata la nota di Demonic Counsel su Archfiend of Despair.
