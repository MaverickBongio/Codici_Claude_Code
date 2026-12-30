# Report: Muldrotha, the Gravetide

Lista: `mtg/liste/muldrotha-finale.txt`. Simulazioni senza avversari: servono a confrontare versioni, non a prevedere una partita reale.

## Diario
Ricostruito a posteriori dalle sessioni di lavoro: le prossime liste avranno il diario scritto fase per fase.

### 1. Input
Bracket 3 molto competitivo, 20 carte di ramp funzionanti almeno il 90% delle volte, self-mill, riuso con Muldrotha, pedine e drain dal cimitero. In seguito: niente combo infinite, più pericolosità.

### 2. Diagnosi
Lista di partenza da 125 carte, quindi da ridurre. Goal scelto: 2 ramp, 2 macina, 2 payoff. **Errore di metodo:** il goal misurava la costruzione, non la minaccia, e ha portato a tagliare quasi tutte le creature grosse. L'ha notato l'utente.

### 3. Ricerca
Scryfall ed EDHREC in parallelo su minacce, rianimazione e chiusure. Entomb esclusa perché Game Changer.

### 4. Scelta
- Primo pacchetto minacce, 11 cambi: primo turno da 20+ danni entro l'8 dal 23% al 50%.
- Contromagie e Careful Study, 3 cambi: contromagia pronta entro il turno 5 dal 2% al 19%. Velocità invariata.
- Archfiend of Despair e Gray Merchant, 2 cambi: tavolo eliminato entro il turno 10 dal 51% al 60%.

### 5. Critica
Prime tre revisioni cieche, nessuna obiezione bloccante.

| Obiezione dell'ultima critica | Replica |
|---|---|
| Esilio del cimitero dopo Buried Alive | Rischio accettato: è la natura del comandante. Meglio rianimare nello stesso turno |
| Il drain da solo non chiude | Corretta in parte con Archfiend e Gray Merchant. Aperta: decide l'utente se vuole altre chiusure |
| Troppo mana, poche fonti di carte | Rischio accettato: i 20 ramp sono una richiesta esplicita |
| Nessuna risposta istantanea alle magie creatura | Aperta |
| Le distruzioni di massa colpiscono anche il proprio ramp | Rischio accettato |
| Minacce costose ferme in mano | Misurata su una versione precedente: quelle partite andavano quasi come le altre (49,0% contro 49,5%) |

### 6. Verifica finale
Legale, 100 carte, 3 Game Changer su 3, nessuna combo completa tra quelle controllate su EDHREC. Terre ricontrollate da 32 a 38 (versione di allora) dopo l'aumento del costo medio: vedi la categoria Terre.

### 7. Regole
Fase introdotta dopo la consegna della lista e applicata a posteriori. Esito: la pesca non rispetta la regola dell'utente (4 fonti vere contro 8-9). Muldrotha compensa in parte, ma non è un caso previsto dall'utente: **decisione in attesa**. Fino alla risposta il controllo del report dà FAIL, ed è voluto.

### 8. Scelta: pesca a 6-7
Risposta dell'utente: 6-7 fonti. Tre cambi: Braids, Mystic Remora e Morbid Opportunist al posto di Careful Study, Grim Tutor e Spore Frog.
- Braids e Mystic Remora erano già state nella lista: le aveva tolte il supervisore con il primo pacchetto di minacce, guardando solo il danno. Ripensamento.
- **Conteggio corretto dal critico:** il supervisore contava anche Archon of Cruelty, che costa 8 mana e non dà carte quando servono. Fonti vere: 5, portate a 6 con Morbid Opportunist.
- Corretto il simulatore: la pesca di Archon non era contata.
- Senza Muldrotha il tavolo cade entro il turno 10 nel 32,5% delle simulazioni, prima 24,1%. Con Muldrotha da 61,0% a 63,4%.
- Sacrificato: l'unico tutor generico (allora il simulatore non dava valore ai tutor; misurati il 30 dicembre 2026, sono un pareggio sul danno: `mtg/misure/tutor.md`), lo scarto volontario di Careful Study e la protezione di Spore Frog, anch'essa non misurata.

### 9. Critica: versione con più pesca
Nessuna obiezione bloccante. Testo integrale: `mtg/critiche/muldrotha-finale.md`.

| Obiezione | Replica |
|---|---|
| Chiude con poche carte, non cercabili | Aperta, sulla velocità di vittoria: decide l'utente. Senza Grim Tutor pesa un po' di più |
| Esilio del cimitero al momento giusto | Rischio accettato: natura del comandante |
| Carte pesanti bloccate in mano | Rischio accettato. Misurato su una versione precedente, pesava poco; ora manca anche Careful Study |
| Pesca sotto l'obiettivo e pagata in vita | Corretta sul numero con Morbid Opportunist. Il costo in vita resta |
| Creature veloci poco contrastate | Aperta |
| Blocchi malvisti con Avacyn | Corretta a metà: tolto Spore Frog, resta Plaguecrafter |

### 10. Verifica finale: versione attuale
Legale, 100 carte, 20 ramp sopra il 90%, 3 Game Changer su 3, nessuna combo completa tra quelle controllate su EDHREC. Terre ricontrollate da 32 a 37.

### 11. Scelta: revisione di quattro carte su richiesta dell'utente
- **Dreadhound** fuori: con una carta vuota al suo posto le vittorie entro il turno 10 calavano solo di 2 punti. Entra Wound Reflection.
- **Dance of the Dead** fuori, entra Life // Death. Il simulatore sbagliava: faceva attaccare la creatura rianimata, che invece resta tappata senza pagare {1}{B} a ogni mantenimento. Corretto, con un test.
- **Blastoneuron** resta: una carta vuota al suo posto costa circa 3-4 punti.
- **Gray Merchant**: in attesa di decisione. Devozione simulata al suo ingresso: 3,8 entro il turno 5, 5,9 al turno 6, 7,8 al turno 7, 11,1 all'8. È ottimistica, perché nessuno rimuove i permanenti. Con un drain fisso di 3-4 rende quanto una carta qualsiasi.
- Costo medio invariato, quindi terre non ricontrollate. La critica cieca sarà ripetuta dopo la decisione su Gray Merchant.

### 12. Scelta: Gray Merchant e sideboard
Decisione dell'utente: resta Gray Merchant, Pathbreaker Ibex in sideboard. Scambio consigliato: Ibex al posto di Gray Merchant ai tavoli con poche rimozioni.

### 13. Critica: versione definitiva
Nessuna obiezione bloccante. Testo integrale: `mtg/critiche/muldrotha-finale.md`. Il critico segnala di aver visto nel contesto alcuni pareri dell'utente su singole carte: l'indipendenza di questo giro non è piena.

| Obiezione | Replica |
|---|---|
| Esilio del cimitero da abilità: una sola difesa | Rischio accettato: natura del comandante |
| Il motore non chiude da solo | Aperta, riguarda come si vince: decide l'utente |
| Creature grosse bloccate in mano | Rischio accettato. Misurato su una versione precedente, pesava poco |
| Troppo mana, pesca condizionata | 20 ramp e 6 fonti sono scelte dell'utente |
| La macina aiuta gli altri e brucia le stregonerie | Rischio accettato: Mesmeric Orb vale 3-4 punti |
| Da dichiarare al tavolo: Braids sacrifica The One Ring, Muldrotha lo rilancia ogni turno | Aperta: non è infinita, ma blocca il tavolo. Decide l'utente se usarla |

### 14. Scelta: Palantír of Orthanc
Segnalata dall'utente al posto di Morbid Opportunist. **Lacuna di ricerca del supervisore:** non era tra i 10 motori provati. Pesca o macina a ogni turno, e la macina è il piano del mazzo.
- Con devozione dimezzata per prudenza: tavolo eliminato entro il turno 10 dal 56,0% al 59,2%; senza Muldrotha dal 28,7% al 31,4%.
- Jarad ora è simulato con la sua vera abilità (sacrificio di creature con forza 8+), non più con un danno fisso stimato.
- Wound Reflection, dubbio dell'utente: in attesa di decisione. Provate sei alternative, tutte da 0 a 4 punti sotto. La critica cieca sarà ripetuta dopo la decisione.

### 15. Diagnosi: primo controllo incrociato dei tag
`mtg-scryfall` ha controllato 18 carte del piano, delle chiusure e della pesca: 3 corrette, 3 con errori trascurabili, 12 con errori che cambiano i risultati, più alcuni limiti del simulatore. Testo integrale: `mtg/controlli/muldrotha-tag.md`.
- Verificato nel codice: con Living Death i trigger "una o più carte lasciano il cimitero" scattano una volta per creatura; Victimize rianima anche senza una creatura da sacrificare.
- Conseguenza: **le percentuali scritte finora in questo report sono da rifare** e la lista è provvisoria. Gli errori vanno in entrambe le direzioni: non si sa ancora quali scelte cambino.
- Nessuna correzione applicata: prima il tagger sui tag, poi il modello con i suoi test, poi `mtg-math`.

### 16. Diagnosi: tag e modello corretti, nuove misure
Due giri di controllo su 77 carte, tag corretti da `mtg-tagger` (alcune contestazioni respinte con motivo), simulatore corretto con 13 nuovi test. Misure di `mtg-math`: `mtg/misure/muldrotha.md`. **Sostituiscono tutti i numeri delle fasi precedenti.**
- Mazzo: 20+ danni in un turno entro il turno 8 al 56,5%, tavolo eliminato entro il 10 al 63,2% (38,4% senza Muldrotha).
- Pareggi: Palantír e Morbid Opportunist; Wound Reflection e tutte le alternative con Muldrotha; 33, 34 e 35 terre.
- Netti: Gray Merchant rende il mazzo minaccioso prima di Ibex (3-5 punti ai turni 7-8 con Muldrotha); Ibex al posto di Wound Reflection è meglio senza Muldrotha (+3,8 al turno 10).
- Contraddizione aperta: per math Living Death e Jarad valgono quanto una Forest; per il critico Living Death è il turno esplosivo. Math non vede le creature avversarie distrutte.
- Il consiglio di Lord of Extinction dato in precedenza non è sostenuto dalle misure.
- Aperto: l'ultima versione dei tag non è stata ricontrollata dopo le correzioni; la critica va rifatta sulla lista definitiva.

### 17. Scelta: Pathbreaker Ibex al posto di Wound Reflection
Decisione dell'utente. Pari con Muldrotha, meglio senza (`mtg-math`). Sideboard vuota.

### 18. Critica: versione definitiva
Nessuna obiezione bloccante. Testo integrale: `mtg/critiche/muldrotha-finale.md`.

| Obiezione | Gravità | Via scelta |
|---|---|---|
| Creature grosse bloccate in mano, un solo modo di metterle nel cimitero | Seria | Prova chiesta a `mtg-math`: togliere Buried Alive o aggiungere uno scarto sposta meno di 3 punti. Resta vero che il mazzo non è pericoloso prima del turno 6-7: portata all'utente |
| Esilio del cimitero da un'abilità: nessuna risposta | Seria | Portata all'utente |
| Contro le creature, una sola risposta istantanea dalla mano | Seria | Portata all'utente |
| Le vite spese contro mazzi aggressivi | Seria | Portata all'utente; il simulatore non conta le vite |
| Tre fonti di pesca su sei dipendono dagli avversari | Minore | Scelte dell'utente |
| Il drain da cimitero logora e raramente chiude | Minore | Portata all'utente |

### 19. Verifica finale: versione definitiva
Controllo dei tag: 26 carte approvate su 30, quattro correzioni applicate con i valori del controllore. Misura finale di `mtg-math`: `mtg/misure/muldrotha.md`. 20 carte di ramp sopra il 90%; 20+ danni in un turno entro l'8 al 57,4%; tavolo eliminato entro il 10 al 64,7% (42,1% senza Muldrotha); prima creatura con forza 6+ entro il turno 4 al 4,0%, entro il 6 al 27,2%.

## Prove

### tag
Autore: mtg-scryfall
File: mtg/tag/muldrotha.json
Impronta: tag=2ab2dba7

### misura
Autore: mtg-math
File: mtg/tag/muldrotha.json
Impronta: lista=d807b7c9 tag=2ab2dba7 modello=99b0912a

### critica
Autore: mtg-avversario
File: mtg/critiche/muldrotha-finale.md
Impronta: lista=d807b7c9

## Scelte dell'utente

### Tenere Gray Merchant, Pathbreaker Ibex in sideboard
Parere contrario: nessuno. mtg-math: Gray Merchant minaccia prima, Ibex chiude un po' meglio senza Muldrotha
Decisione: resta Gray Merchant. Ibex è poi entrata al posto di Wound Reflection

### Palantír of Orthanc al posto di Morbid Opportunist
Parere contrario: nessuno. mtg-math: pareggio
Decisione: applicata

### Dubbio su Wound Reflection
Parere contrario: nessuno a toglierla. mtg-math: pareggio con Muldrotha, Pathbreaker Ibex meglio senza
Decisione: esce, entra Pathbreaker Ibex

## Regole

### pesca
Valore: 6-7
Stato: adattata
Motivo: deciso dall'utente. Muldrotha compensa in parte perché usa il cimitero come seconda mano, ma se viene rimossa due volte servono fonti che funzionino da sole: tutte e sei lo fanno. Mystic Remora e Braids dipendono dalle scelte degli avversari (stimate al 70%), Palantír lascia scegliere a un avversario se farti pescare o macinare (stimato metà e metà). Archon of Cruelty non è contato: 8 mana.
Carte: The One Ring; Black Market Connections; Ripples of Undeath; Mystic Remora; Braids, Arisen Nightmare; Palantír of Orthanc

### ramp
Valore: 20
Stato: adattata
Motivo: richiesta esplicita dell'utente. Costo: lascia meno posto alla pesca e, a partita avanzata, si pescano carte che danno solo mana.
Carte: Arcane Signet; Birds of Paradise; Black Market Connections; Dimir Signet; Farseek; Golgari Signet; Icetill Explorer; Lotus Cobra; Sakura-Tribe Elder; Simic Signet; Skull Prophet; Springbloom Druid; Sol Ring; Talisman of Dominance; Talisman of Resilience; Wayfarer's Bauble; Millikin; Sylvan Caryatid; Nature's Lore; Three Visits

### terre
Valore: 34
Stato: confermata
Motivo: estremo basso della fascia, per i 20 ramp quasi tutti da 1-2 mana. Misurato da 32 a 37: vedi la categoria Terre.
Carte: Clearwater Pathway; Command Tower; Darkbore Pathway; Dreamroot Cascade; Drowned Catacomb; Fabled Passage; Field of the Dead; 6 Forest; Hedge Maze; 4 Island; Morphic Pool; Overgrown Tomb; Polluted Delta; Reflecting Pool; Shifting Woodland; Shipwreck Marsh; 5 Swamp; Undercity Sewers; Underground Mortuary; Watery Grave; Woodland Cemetery; Zagoth Triome

### rimozioni
Valore: 8-10
Stato: confermata
Motivo: molte si rilanciano con Muldrotha e valgono più di una carta. Resta scoperta la risposta istantanea alle magie creatura. Il simulatore non le premia.
Carte: Glen Elendra Archmage; Haywire Mite; Seal of Primordium; Oko, Thief of Crowns; Executioner's Capsule; Cyclonic Rift; An Offer You Can't Refuse; Swan Song; Plaguecrafter

### sweeper
Valore: 5
Stato: adattata
Motivo: una in più della fascia, perché dopo una distruzione di massa questo mazzo si riprende meglio degli altri. Due (Massacre Wurm, Living Death) sono anche minacce.
Carte: The Meathook Massacre; Toxic Deluge; Pernicious Deed; Massacre Wurm; Living Death

### chiusure
Valore: 9
Stato: adattata
Motivo: più della fascia, perché i drain piccoli logorano ma non chiudono e l'utente vuole pericolosità. Quasi tutte si rianimano.
Carte: Archon of Cruelty; Sheoldred, Whispering One; Massacre Wurm; Craterhoof Behemoth; Jarad, Golgari Lich Lord; Avacyn, Angel of Horror; Archfiend of Despair; Gray Merchant of Asphodel; Pathbreaker Ibex

### protezione
Valore: 2-4
Stato: confermata
Motivo: tre carte, tutte contro magie: nessuna protegge dalle abilità né dall'esilio del cimitero via terra. Compensa in parte la possibilità di rianimare Muldrotha.
Carte: Glen Elendra Archmage; Swan Song; An Offer You Can't Refuse

### piano
Valore: 20-30
Stato: confermata
Motivo: macina, rianimazione e payoff. Basso nella fascia perché macinano anche due fonti di ramp e Muldrotha è metà del piano.
Carte: Mesmeric Orb; Perpetual Timepiece; Ripples of Undeath; Satyr Wayfinder; Stitcher's Supplier; Hedron Crab; Animate Dead; Eternal Witness; Grave Researcher // Reanimate; Living Death; Necromancy; Nyx Weaver; Buried Alive; Reanimate; Life // Death; Victimize; Sidisi, Brood Tyrant; Syr Konrad, the Grim; Teval, the Balanced Scale; Blastoneuron

## Ragionamento per categoria

> Le percentuali in questa sezione vengono dal modello precedente alla correzione: valgono come storia della scelta, non come misura. I numeri validi sono in `mtg/misure/muldrotha.md`.

### Terre (34)
Carte: Clearwater Pathway; Command Tower; Darkbore Pathway; Dreamroot Cascade; Drowned Catacomb; Fabled Passage; Field of the Dead; 6 Forest; Hedge Maze; 4 Island; Morphic Pool; Overgrown Tomb; Polluted Delta; Reflecting Pool; Shifting Woodland; Shipwreck Marsh; 5 Swamp; Undercity Sewers; Underground Mortuary; Watery Grave; Woodland Cemetery; Zagoth Triome
Perché questo numero: la lista originale ne aveva 35 su 124 carte, cioè 28 ogni 100. Con 34 terre e 20 ramp le fonti di mana sono 54. Quasi tutto il ramp costa 1-2 mana, quindi serve soprattutto arrivare a 2-3 terre, poi accelera lui.
Verifica: 5.000 partite per ogni valore, sulla versione definitiva. Margine circa 1,3 punti.

| Terre | Muldrotha entro T6 | 20+ danni entro T8 | Tavolo eliminato entro T10 | Quarta terra saltata | Mulligan |
|---|---|---|---|---|---|
| 32 | 85,0% | 54,1% | 59,3% | 29,8% | 28,9% |
| 33 | 86,5% | 57,1% | 62,8% | 27,5% | 27,1% |
| **34** | **87,3%** | **57,5%** | **62,8%** | **25,9%** | **24,8%** |
| 35 | 88,6% | 57,0% | 62,3% | 24,1% | 22,9% |
| 36 | 89,8% | 57,2% | 60,4% | 22,2% | 21,2% |
| 37 | 90,7% | 56,9% | 59,1% | 20,8% | 19,8% |

Alternative scartate: da 36 in su Muldrotha arriva prima ma il mazzo vince un po' più tardi (dipende anche dalle carte tolte: Perpetual Timepiece, Nyx Weaver, Satyr Wayfinder, in quest'ordine). Su una versione precedente 35 terre e 19 ramp, o 36 e 18, valevano altrettanto ma violano la richiesta dei 20 ramp.
Confidenza: alta che la zona giusta sia 33-35; bassa che 34 sia meglio di 35, la differenza è minima. Il simulatore non distrugge artefatti e creature: contro molte distruzioni di massa 35 è più prudente.

### Ramp (20)
Carte: Arcane Signet; Birds of Paradise; Black Market Connections; Dimir Signet; Farseek; Golgari Signet; Icetill Explorer; Lotus Cobra; Sakura-Tribe Elder; Simic Signet; Skull Prophet; Springbloom Druid; Sol Ring; Talisman of Dominance; Talisman of Resilience; Wayfarer's Bauble; Millikin; Sylvan Caryatid; Nature's Lore; Three Visits
Perché questo numero: richiesta esplicita dell'utente. Preferite quelle a 1-2 mana; Millikin e Skull Prophet macinano anche.
Verifica: tutte e 20 funzionano almeno il 90% delle volte in cui sono lanciabili. Almeno un ramp entro il turno 2 nel 55% delle partite, entro il 3 nell'83%.
Alternative scartate: con 2-3 ramp in meno e altre minacce, su una versione precedente, Muldrotha rallentava e i turni pericolosi diminuivano.
Confidenza: alta sul funzionamento, media sul numero: sostituirne 1-2 con terre dà risultati equivalenti.

### Macina (6)
Carte: Mesmeric Orb; Perpetual Timepiece; Ripples of Undeath; Satyr Wayfinder; Stitcher's Supplier; Hedron Crab
Perché questo numero: macinano anche Sidisi, Teval, Millikin e Skull Prophet, quindi le carte dedicate possono essere poche.
Verifica: almeno una fonte attiva entro il turno 4 nel 67% delle partite, entro il 6 nel 90%. Togliere Mesmeric Orb o Ripples costava 3-4 punti di vittorie entro il turno 10.
Alternative scartate: Altar of Dementia, perché chiede creature da sacrificare; non è stato simulato nella versione attuale.
Confidenza: alta su Orb e Ripples, media su Perpetual Timepiece, la più debole del gruppo.

### Rianimazione (10)
Carte: Animate Dead; Eternal Witness; Grave Researcher // Reanimate; Living Death; Necromancy; Nyx Weaver; Buried Alive; Reanimate; Life // Death; Victimize
Perché questo numero: servono sia il bersaglio nel cimitero sia la magia. Animate Dead e Necromancy si rilanciano con Muldrotha.
Verifica: creatura con forza 6+ entro il turno 7 da 0% a 52% con il primo pacchetto. Togliere Living Death costava 4,4 punti di vittorie entro il turno 10.
Alternative scartate: Dance of the Dead (creatura tappata), Exhume (rianima anche per gli avversari), Diabolic Servitude (4 mana, riutilizzabile: prima riserva), Entomb (Game Changer), Unmarked Grave (non prende le leggendarie), Dread Return (4 mana, poco giocata).
Confidenza: alta sul pacchetto, media sul numero esatto, che non è stato provato valore per valore.

### Chiusure (9)
Carte: Archon of Cruelty; Sheoldred, Whispering One; Massacre Wurm; Craterhoof Behemoth; Jarad, Golgari Lich Lord; Avacyn, Angel of Horror; Archfiend of Despair; Gray Merchant of Asphodel; Pathbreaker Ibex
Perché questo numero: abbastanza da trovarne una o rianimarla, senza riempire la mano di carte da 7-8 mana.
Verifica: `mtg-math`, modello corretto. Togliendole una alla volta il mazzo peggiora con Archfiend (-4,6 punti) e Craterhoof (-3,1); Jarad è un pareggio. Le altre non sono state misurate singolarmente.
Alternative scartate: The Scarab God (effetto quasi nullo), Triumph of the Hordes, Exsanguinate, Finale of Devastation (guadagni piccoli). Wound Reflection (6 mana e da sola non fa nulla), Lord of Extinction (pareggio). Pathbreaker Ibex deve sopravvivere un turno per attaccare.
Confidenza: media. I danni di Massacre Wurm e Jarad sono stime mie; gli attacchi non incontrano bloccanti veri.

### Payoff (4)
Carte: Sidisi, Brood Tyrant; Syr Konrad, the Grim; Teval, the Balanced Scale; Blastoneuron
Perché questo numero: trasformano macina e riuso in pedine e danni, ma da soli non chiudono. Ridotti per fare posto alle chiusure.
Verifica: almeno un payoff attivo entro il turno 6 nel 46% delle partite, entro il 7 nel 66%.
Alternative scartate: Dreadhound (6 mana per poco), Insidious Roots, Kheru Goldkeeper, Undead Hand Ninja, Tormod, Teval's Judgment: tolte perché incidevano poco sul danno. Il tema pedine ne esce indebolito.
Confidenza: media. È la categoria dove i gusti dell'utente contano di più.

### Risposte (12)
Carte: Glen Elendra Archmage; Haywire Mite; Oko, Thief of Crowns; Plaguecrafter; Seal of Primordium; The Meathook Massacre; Toxic Deluge; Executioner's Capsule; Pernicious Deed; Cyclonic Rift; An Offer You Can't Refuse; Swan Song
Perché questo numero: preferiti i permanenti che Muldrotha rilancia; le due contromagie da 1 mana coprono le magie decisive.
Verifica: contromagia pronta entro il turno 5 nel 19% delle partite, entro il 7 nel 25%. Il simulatore non premia l'interazione, quindi il numero totale è un giudizio.
Alternative scartate: Counterspell (doppio blu, disponibile meno spesso), Mana Drain (Game Changer), Baleful Strix.
Confidenza: bassa sul numero: dipende dal tavolo. Mancano risposte istantanee alle magie creatura.

### Pesca (4)
Carte: The One Ring; Mystic Remora; Braids, Arisen Nightmare; Palantír of Orthanc
Perché questo numero: con Black Market Connections (Ramp) e Ripples of Undeath (Macina) le fonti vere sono 6, come chiesto dall'utente. Tutti permanenti, quindi Muldrotha li rilancia.
Verifica: provati 11 motori, con e senza Muldrotha; Palantír è il migliore per il posto di Morbid Opportunist.
Alternative scartate: Morbid Opportunist (dipende dalle morti, poca sinergia), Secrets of the Dead e River Kelpie (popolari, ma quasi inutili senza Muldrotha), Phyrexian Arena e The Gitrog Monster (leggermente peggio), Kishla Skimmer (alla pari, ma non funziona senza carte che escono dal cimitero: prima riserva).
Confidenza: media. Le percentuali di Remora, Braids e Palantír dipendono da stime sugli avversari. Una settima fonte non è stata provata sulla versione definitiva.
