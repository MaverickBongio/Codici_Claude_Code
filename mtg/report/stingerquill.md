# Report: Ingris Stingerquill

Lista di partenza: `mtg/liste/stingerquill.txt`. Stato: **provvisoria**, in attesa delle risposte dell'utente (fase 2).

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

## Scelte dell'utente

### Quantità dei ruoli
Parere contrario: nessuno sulle quantità; da chiarire come dividere i 27 posti restanti.
Decisione: in attesa

## Regole

### pesca
Valore: 8-9
Stato: da chiedere
Motivo: Ingris non dà carte. Letta alla lettera, la richiesta sui 27 posti lascerebbe solo la pesca che svolge anche un altro compito.

### ramp
Valore: 13
Stato: adattata
Motivo: richiesta esplicita dell'utente.

### terre
Valore: 37
Stato: confermata
Motivo: richiesta dell'utente, dentro la fascia 34-38. Tre sono carte doppie.

### rimozioni
Valore: 8-10
Stato: adattata
Motivo: rientrano nelle 22 interazioni chieste, che superano la fascia. La divisione interna si decide nella fase 5.

### sweeper
Valore: 2-4
Stato: confermata
Motivo: il piano usa creature proprie piccole, quindi le distruzioni di massa colpiscono anche il mazzo. Rientrano nelle 22.

### chiusure
Valore: 3-6
Stato: da chiedere
Motivo: Ingris chiude solo se attaccano creature infect; dipende dalla divisione dei 27 posti.

### protezione
Valore: 2-4
Stato: adattata
Motivo: l'attacco che avvelena tutti passa dal comandante, quindi serve più della fascia. Rientra nelle 22.

### piano
Valore: 20-27
Stato: da chiedere
Motivo: vedi conflitto 1.

### 2b. Risposte dell'utente
Accettate tutte le raccomandazioni: circa 20 carte del piano e 7 tra pesca e amplificatori nei 27 posti; simulatore esteso; combo ammesse solo da 3 carte in su; nessuna carta intoccabile; candidate fino a 25 € l'una; terzo Game Changer solo se le prove lo giustificano. Una carta che fa due lavori conta in un solo gruppo.

### 2c. Simulatore
Aggiunto un modello del veleno (innesco di Ingris, infect, toxic, proliferazione, amplificatori, copie, combattimenti extra) con 11 test. Si attiva solo sui mazzi che lo usano.
