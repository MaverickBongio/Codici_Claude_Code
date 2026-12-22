---
name: radar
description: Apre Agent Radar, la UI che mostra agenti, connessioni, regole e chiamate del progetto.
argument-hint: "[export]"
disable-model-invocation: true
---

Apri Agent Radar per questo progetto (esegui i comandi dalla sua cartella). Argomento: "$ARGUMENTS"

**Se l'argomento è `export`, oppure se la variabile `CLAUDE_CODE_REMOTE` vale `true`** (sessione cloud: l'utente non raggiunge localhost), crea una pagina statica:

```
python3 "${CLAUDE_PLUGIN_ROOT}/radar.py" --export agent-radar.html
```

Consegna il file all'utente e avvisalo che contiene in chiaro prompt e risposte degli agenti: non va committato né pubblicato senza rileggerlo.

**Altrimenti** avvia il server, in background:

```
python3 "${CLAUDE_PLUGIN_ROOT}/radar.py" --open
```

Leggi l'output e scrivi all'utente l'indirizzo stampato. Se un radar è già attivo, il comando riusa quello e termina subito. Su Windows, se `python3` non esiste, usa `python`.

Non analizzare gli agenti e non fare altro: la UI si aggiorna da sola.
