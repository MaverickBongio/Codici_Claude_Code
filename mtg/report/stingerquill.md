# Report: Ingris Stingerquill

Lista di partenza: `mtg/liste/stingerquill.txt`. Lista attuale: `mtg/liste/stingerquill-v1.txt`. Stato: **provvisoria**, manca la decisione dell'utente sulle obiezioni del critico.

## Diario

### 1. Input
- Comandante: l'utente ha scritto "stingerquill"; su Scryfall l'unica creatura leggendaria con quel nome è Ingris Stingerquill ({B}{R}{R}, 1/4).
- Obiettivo: veleno agli avversari con gli attacchi e con carte che lo danno direttamente, poi proliferazione, per eliminare tutti insieme. Bracket 3.
- Quantità chieste: 13 ramp, 37 terre con le carte doppie, 22 interazioni (rimozioni, contromagie, protezioni), il resto tra infect, veleno e proliferazione. 99 carte nel mazzo.
- Lista ricevuta: 115 carte più il comandante. **Da togliere 16.** Legale nei colori, 2 Game Changer su 3 (Necropotence, The One Ring), prezzo stimato da `deck.py` 735,68 €.

### 2. Regole
Smistamento provvisorio del supervisore, ogni carta in un solo posto. Non è ancora verificato da `mtg-tagger`.

| Gruppo | Ora | Chiesto | Differenza |
|---|---|---|---|
| Terre (34 + 3 carte doppie) | 37 | 37 | 0 |
| Ramp | 13 | 13 | 0 |
| Interazioni | 27 | 22 | -5 |
| Resto | 38 | 27 | -11 |

- Ramp: Lotus Petal, Dark Ritual, Wayfarer's Bauble, Arcane Signet, Fellwar Stone, Mind Stone, Rakdos Signet, Thought Vessel, Cursed Mirror, Glistening Sphere, Plague Myr, Black Market Connections, Professional Face-Breaker.
- Interazioni: 16 rimozioni o contromagie (Red Elemental Blast, Redirect Lightning, Vandalblast, Whisper of the Dross, Anoint with Affliction, Drown in Ichor, Feed the Swarm, Return the Favor, Tibalt's Trickery, Untimely Malfunction, Vraska's Fall, Withering Torment, Deadly Rollick, Snuff Out, Lich's Relic, Fire Covenant), 4 distruzioni di massa (The Meathook Massacre, Phyresis Outbreak, Toxic Deluge, Blasphemous Act), 7 protezioni (Darkness, Kaya's Ghostform, Hexing Squelcher, Lightning Greaves, Swiftfoot Boots, Maximum Overdrive, Offer Immortality).
- Resto, che fa il piano (16): 12 creature infect, Infectious Inquiry, Recon Craft Theta, Yawgmoth, Vraska.
- Resto, che non fa il piano (22): 7 pesca, 2 tutor, 4 amplificatori di danno, 6 rapidità/evasione, 3 recupero.

Conflitti aperti, portati all'utente:
1. "Il resto solo infect, veleno e proliferazione" contro la regola della pesca 8-9 e contro 22 carte già presenti in lista.
2. Il simulatore non modella l'innesco di Ingris con infect, la proliferazione né il veleno per singolo avversario.
3. Combo, carte intoccabili, budget, terzo Game Changer.

### 3. Diagnosi
Goal `kill:1`. `mtg-math`: la lista di partenza elimina il tavolo entro T8 nel 23,8% e dipende quasi del tutto da Ingris (T10: 67,3% con, 8,5% senza). Tag scritti da `mtg-tagger`, 13 errori trovati da `mtg-scryfall` e corretti o difesi.

### 4. Ricerca
`mtg-scryfall` ed `mtg-edhrec` in parallelo. Nessuna nuova carta nera o rossa che avveleni tutti senza attaccare. `mtg-tagger` ha trovato Pain for All con Blasphemous Act; l'interazione è confermata sul testo da `mtg-scryfall`.

### 5. Scelta
25 carte fuori, 9 dentro. Prova: misura `rank` di `mtg-math` e, per le interazioni, il testo e i dati di `mtg-edhrec`.
- Dentro: Sol Ring, Talisman of Indulgence, Phyresis, Flesh-Eater Imp, Blackcleave Goblin, Phyrexian Digester, Staff of Compleation, Pain for All, Karlach.
- Fuori dal piano: Blightsteel Colossus, Mikaeus, Sneak Attack, Ogre Menial, Recon Craft Theta, Devastating Onslaught, Beseech the Queen, Phyrexian Reclamation, Alesha, Enduring Courage, Whispersilk Cloak, My Precious, Break Through the Line, Dolmen Gate, Cast Away Doubt, Night's Whisper, Sign in Blood, Palantír of Orthanc.
- Fuori dal ramp: Cursed Mirror, Wayfarer's Bauble.
- Fuori dalle interazioni: Red Elemental Blast, Maximum Overdrive, Offer Immortality, Kaya's Ghostform, The Meathook Massacre.
- Scartate pur misurando bene: Fiery Emancipation (manuale M2), Fated Firepower, Twinflame Tyrant, Thor: pareggio.
- Sacrificato: 5 interazioni, chieste dall'utente, e il ritorno dal cimitero.

### 6. Critica
Nessuna obiezione bloccante. Testo integrale: `mtg/critiche/stingerquill-v1.md`.

| Obiezione | Via scelta |
|---|---|
| Nessuna protezione dalle distruzioni di massa | All'utente |
| Ingris rimossa due volte | Prova di `mtg-math`: senza Ingris 33,7% entro T10. All'utente, insieme alla prima |
| Poche risposte a magie non creatura e cimitero | All'utente |
| Vite spese da troppe carte | Lacuna aperta: il simulatore non conta la vita |
| Basi rosse e nere | Prova di `mtg-math`: più Swamp ritarda Ingris e non cambia le vittorie. Non misurato il doppio nero a T3-4 |
| Pain for All percepita come combo da due carte | All'utente |

### 7. Verifica finale
Lista legale. Report provvisorio finché l'utente non decide.

### 8. Protezione dalle distruzioni di massa
L'utente ha cercato e concluso che in Rakdos non esistono. `mtg-scryfall` ha trovato opzioni parziali: Warping Wail, Thrilling Encore, Wail of the Nim, No Rest for the Wicked, Cauldron of Souls, Mikaeus. Nessuna copre ogni caso. Proposta all'utente: Warping Wail e Thrilling Encore al posto di Return the Favor e Lich's Relic. Nessun cambio applicato.

### 9. Lista Archidekt dell'utente
L'utente ha portato la propria lista da 105 (`mtg/liste/stingerquill-archidekt.txt`) e chiede 6 tagli. Quattro pacchetti misurati da `mtg-math`: pareggio tra loro (T8 da 33,5 a 35,9%, partenza 26,8%). Proposti: Beseech the Queen, Phyrexian Reclamation, Cast Away Doubt, Dolmen Gate, Whispersilk Cloak, Maximum Overdrive (`mtg/liste/stingerquill-archidekt-99.txt`). Raucous Theater vale 1-1,5 punti, Sol Ring 2,5-2,7 a T8. Le prove in fondo riguardano la v1. In attesa della conferma dell'utente.

## Scelte dell'utente

### Quantità dei ruoli
Parere contrario: nessuno
Decisione: 13 ramp, 37 terre, 22 interazioni, 27 posti divisi in circa 20 di piano e 7 tra pesca, tutor e amplificatori.

### Combo da 3 carte in su
Parere contrario: mtg-avversario, Pain for All con Blasphemous Act chiede una qualsiasi creatura infect e può essere vissuta come una combo da due carte
Decisione: in attesa

### Protezione dalle distruzioni di massa
Parere contrario: mtg-avversario, con 22 interazioni nessuna protegge tutto il campo; mtg-scryfall, esistono opzioni parziali
Decisione: in attesa

## Regole

### pesca
Valore: 8
Stato: confermata
Motivo: dentro 8-9. Cinque fonti svolgono anche un altro compito.
Carte: The One Ring; Necropotence; Black Market Connections; Professional Face-Breaker; Vraska, Betrayal's Sting; Infectious Inquiry; Insatiable Avarice; Yawgmoth, Thran Physician

### ramp
Valore: 13
Stato: adattata
Motivo: richiesta esplicita dell'utente.
Carte: Lotus Petal; Dark Ritual; Arcane Signet; Fellwar Stone; Mind Stone; Rakdos Signet; Thought Vessel; Glistening Sphere; Plague Myr; Black Market Connections; Professional Face-Breaker; Sol Ring; Talisman of Indulgence

### terre
Valore: 37
Stato: confermata
Motivo: richiesta dell'utente. Misurate da 35 a 39: pareggio.
Carte: Access Tunnel; Arena of Glory; Blazemire Verge; Blood Crypt; Command Tower; Dark Fortress; Dragonskull Summit; Exotic Orchard; Graven Cairns; Haunted Ridge; Inkmoth Nexus; Karn's Bastion; Luxury Suite; 9 Mountain; Muraganda Raceway; Raucous Theater; Reflecting Pool; Rogue's Passage; Sulfurous Springs; 6 Swamp; The Black Gate; Agadeem's Awakening // Agadeem, the Undercrypt; Sundering Eruption // Volcanic Fissure; Fell the Profane // Fell Mire

### rimozioni
Valore: 15
Stato: adattata
Motivo: rientrano nelle 22 interazioni chieste dall'utente.
Carte: Anoint with Affliction; Drown in Ichor; Feed the Swarm; Return the Favor; Tibalt's Trickery; Untimely Malfunction; Vraska's Fall; Withering Torment; Deadly Rollick; Snuff Out; Lich's Relic; Fire Covenant; Whisper of the Dross; Vandalblast; Redirect Lightning

### sweeper
Valore: 3
Stato: confermata
Motivo: Blasphemous Act chiude anche con Pain for All.
Carte: Phyresis Outbreak; Toxic Deluge; Blasphemous Act

### chiusure
Valore: 5
Stato: confermata
Motivo: tre passano da Ingris, due no.
Carte: Pain for All; Chandra's Ignition; Hawkeye, Young Avenger; Karlach, Fury of Avernus; Skithiryx, the Blight Dragon

### protezione
Valore: 4
Stato: confermata
Motivo: proteggono Ingris o un turno, non il campo intero. Obiezione aperta del critico.
Carte: Darkness; Hexing Squelcher; Lightning Greaves; Swiftfoot Boots

### piano
Valore: 20
Stato: confermata
Motivo: scelta dell'utente per i 27 posti.
Carte: Plague Stinger; Skithiryx, the Blight Dragon; Hand of the Praetors; Necropede; Ichorclaw Myr; Flensermite; Ichor Rats; Whispering Specter; Septic Rats; Phyrexian Crusader; Flesh-Eater Imp; Blackcleave Goblin; Phyrexian Digester; Phyresis; Pain for All; Infectious Inquiry; Vraska, Betrayal's Sting; Yawgmoth, Thran Physician; Staff of Compleation; Chandra's Ignition

## Ragionamento per categoria

### Terre (37)
Carte: Access Tunnel; Arena of Glory; Blazemire Verge; Blood Crypt; Command Tower; Dark Fortress; Dragonskull Summit; Exotic Orchard; Graven Cairns; Haunted Ridge; Inkmoth Nexus; Karn's Bastion; Luxury Suite; 9 Mountain; Muraganda Raceway; Raucous Theater; Reflecting Pool; Rogue's Passage; Sulfurous Springs; 6 Swamp; The Black Gate; Agadeem's Awakening // Agadeem, the Undercrypt; Sundering Eruption // Volcanic Fissure; Fell the Profane // Fell Mire
Perché questo numero: richiesta dell'utente.
Verifica: mtg-math, 5 valori e 5 divisioni delle basi.
Alternative scartate: 38-39 terre, guadagno sotto i 3 punti; più Swamp, ritarda Ingris.
Confidenza: alta.

### Ramp (13)
Carte: Lotus Petal; Dark Ritual; Arcane Signet; Fellwar Stone; Mind Stone; Rakdos Signet; Thought Vessel; Glistening Sphere; Plague Myr; Black Market Connections; Professional Face-Breaker; Sol Ring; Talisman of Indulgence
Perché questo numero: richiesta dell'utente.
Verifica: mtg-math; Lotus Petal e Dark Ritual non sono modellati.
Alternative scartate: Cursed Mirror e Wayfarer's Bauble, contributo nullo o negativo.
Confidenza: alta su Sol Ring, media sul resto.

### Interazioni (22)
Carte: Anoint with Affliction; Drown in Ichor; Feed the Swarm; Return the Favor; Tibalt's Trickery; Untimely Malfunction; Vraska's Fall; Withering Torment; Deadly Rollick; Snuff Out; Lich's Relic; Fire Covenant; Whisper of the Dross; Vandalblast; Redirect Lightning; Phyresis Outbreak; Toxic Deluge; Blasphemous Act; Darkness; Hexing Squelcher; Lightning Greaves; Swiftfoot Boots
Perché questo numero: richiesta dell'utente.
Verifica: testo controllato e dati EDHREC; non misurabili dal simulatore.
Alternative scartate: Red Elemental Blast, Maximum Overdrive, Offer Immortality, Kaya's Ghostform, The Meathook Massacre: assenti o deboli nei dati EDHREC.
Confidenza: media.

### Piano veleno (20)
Carte: Plague Stinger; Skithiryx, the Blight Dragon; Hand of the Praetors; Necropede; Ichorclaw Myr; Flensermite; Ichor Rats; Whispering Specter; Septic Rats; Phyrexian Crusader; Flesh-Eater Imp; Blackcleave Goblin; Phyrexian Digester; Phyresis; Pain for All; Infectious Inquiry; Vraska, Betrayal's Sting; Yawgmoth, Thran Physician; Staff of Compleation; Chandra's Ignition
Perché questo numero: scelta dell'utente.
Verifica: mtg-math, stesso posto e stesse partite.
Alternative scartate: Razor Swine, Contagious Nim, Vector Asp: pareggio.
Confidenza: alta sul gruppo, bassa tra carte vicine.

### Pesca, tutor e amplificatori (7)
Carte: Tomik, Izzet Sparkmage; Hawkeye, Young Avenger; Karlach, Fury of Avernus; The One Ring; Necropotence; Insatiable Avarice; Grim Tutor
Perché questo numero: scelta dell'utente.
Verifica: mtg-math per gli amplificatori. Grim Tutor non è misurabile: resta per il manuale M1.
Alternative scartate: Palantír of Orthanc, Night's Whisper, Sign in Blood, Phyrexian Arena.
Confidenza: media.

## Prove

### tag
Autore: mtg-scryfall
File: mtg/tag/stingerquill.json
Impronta: tag=25189a3e

### misura
Autore: mtg-math
File: mtg/tag/stingerquill.json
Impronta: lista=333c34c7 tag=25189a3e modello=3f36abbe

### critica
Autore: mtg-avversario
File: mtg/critiche/stingerquill-v1.md
Impronta: lista=333c34c7
