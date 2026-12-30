# Manuale di Magic: la leggenda del supervisore

Spiega al supervisore come l'utente legge una carta e un mazzo. È un documento **statico**: tra un aggiornamento e l'altro vale così com'è scritto.

## Come si aggiorna

1. Solo l'utente decide **se, come e quando** cambiarlo. Nessun agente lo modifica di sua iniziativa.
2. Il supervisore può **proporre** un aggiornamento quando una scelta dell'utente si ripete, quando una misura o una partita contraddice una regola, o quando manca una voce. Lo fa in chat: testo esatto proposto, motivo, cosa cambierebbe.
3. Una proposta per volta, a fine lavoro e non nel mezzo di un'analisi. Senza un sì esplicito il testo resta com'è; un no non si ripropone senza un fatto nuovo.
4. Ogni modifica approvata va nel registro in fondo. Le regole ritirate restano, segnate come ritirate.

## Come si usa

- Il supervisore lo legge per intero prima di ogni analisi e cita la voce che applica (es. "manuale M1").
- Sono **criteri**, non misure: nel report stanno separati dai numeri di `mtg-math`.
- Se una regola contraddice una misura o una richiesta fatta per il singolo mazzo, il supervisore lo segnala e decide l'utente.
- Una voce "da confermare" è un'indicazione, non una regola.
- Al critico non si passa, perché deve restare indipendente.

## Leggenda

| Voce | Significato |
|---|---|
| Ramp | Accelera il mana: carte che danno mana o terre extra |
| Pesca | Vantaggio carte vero: due o più carte nette, o una ripetuta nel tempo |
| Macina | Mette carte del proprio mazzo nel proprio cimitero |
| Rianimazione | Riporta carte dal cimitero in campo o in mano |
| Payoff | Trasforma il movimento del cimitero in pedine, drain o carte |
| Risposte | Rimozioni, distruzioni di massa e contromagie |
| Chiusure | Carte che fanno finire la partita, non che logorano |
| Pericolosità | Quanto presto il mazzo fa 20+ danni in un turno e quanto presto elimina il tavolo |
| Pareggio | Differenza misurata sotto i 3 punti: decidono i gusti dell'utente |
| Provvisoria | Lista a cui manca una prova aggiornata: tag, misura o critica |

Le quantità di partenza per ogni ruolo stanno in `mtg/regole.md`, che segue le stesse regole di aggiornamento.

## Regole

### M1. Un tutor copre più posti

**Regola.** *(utente, 22 dicembre 2026)* Un tutor è forte perché una carta sola copre più ruoli: a seconda del momento cerca il finisher, la rimozione o il payoff. Al posto di una carta per ciascuno di quei tre ruoli si può giocare un solo tutor.

**Conto.** *(precisazione di Claude, da confermare)* Un tutor vale come una copia in più in **ogni** ruolo che può cercare. Per ogni ruolo:

accessi = carte del ruolo + tutor che possono cercarlo

Esempio: 6 finisher, 6 rimozioni, 6 payoff. Togli una carta per ruolo e aggiungi un tutor: gli accessi restano 5 + 1 = 6 in ognuno, e si liberano due posti. La probabilità di averne visto almeno uno entro il turno 8 (15 carte su 99, senza altra pesca) resta il 63,7%. Senza il tutor scenderebbe al 56,8%.

**Quando non vale.** *(precisazione di Claude, da confermare)*
- Il tutor si usa una volta: copre uno dei tre ruoli, non tutti e tre nella stessa partita. Se servono insieme, tre carte valgono più di una.
- Va pagato due volte: il suo costo e quello della carta trovata. Più è caro, più il ritardo pesa.
- Conta solo per i ruoli che può davvero cercare: un tutor per creature non trova una rimozione istantanea.
- Serve almeno un bersaglio buono per ruolo ancora nel mazzo.
- Se mette la carta in cima al mazzo costa anche una pescata; se la mette nel cimitero vale solo dove il cimitero è una risorsa.
- Vincoli: Demonic Tutor, Vampiric Tutor, Worldly Tutor ed Entomb sono Game Changer (Scryfall, 22 dicembre 2026).

**Come smentirla.** *(precisazione di Claude, da confermare)* Simulare il tutor come "cerca il ruolo che manca" e confrontarlo con le tre carte che sostituisce, nello stesso mazzo. Oggi il simulatore dà ai tutor valore zero, quindi la regola **non è ancora misurata**.

### M2. Una carta costosa deve bastare a se stessa

**Regola.** *(utente, 30 dicembre 2026)* Una carta da 6 o più mana deve fare qualcosa di importante da sola, appena entra o entro il turno dopo. Se serve un'altra carta perché funzioni, parte svantaggiata.

**Origine.** Dreadhound e Wound Reflection, scartate dall'utente perché costavano troppo per quello che davano.

## Registro

| Data | Voce | Cosa è cambiato |
|---|---|---|
| 22 dicembre 2026 | M1 | Aggiunta su indicazione dell'utente |
| 22 dicembre 2026 | Leggenda | Prima stesura con le definizioni già in uso, da confermare |
| 30 dicembre 2026 | M2 | Aggiunta con il testo approvato dall'utente |
