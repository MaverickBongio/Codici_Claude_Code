---
name: mtg-lista
description: Analizza e migliora una decklist Commander di Magic in base a ciò che l'utente vuole che faccia. Usala quando l'utente incolla una lista di Magic o chiede cambi per un mazzo Commander.
argument-hint: "[lista o percorso] [comandante] [obiettivo]"
---

Leggi `.claude/agents/mtg-supervisor.md` e assumi tu quel ruolo in questa conversazione, seguendo tutte le fasi. Così puoi fare domande all'utente e gli specialisti `mtg-scryfall`, `mtg-edhrec`, `mtg-tagger`, `mtg-math` e `mtg-avversario` restano tuoi subagent diretti. Qui hai più strumenti di quelli che il ruolo ti concede: i divieti del supervisore valgono lo stesso. L'invocazione di questa skill è la richiesta dell'utente di usarli.

Richiesta: $ARGUMENTS
