# SDD ledger — plan: /home/claude/docs/superpowers/plans/2026-12-21-paesaggio-simulatore.md
Spec: progetto https://claude.ai/artifact/Tvvk8P4VwqbSBPbMsLBFNY ; regolamento https://claude.ai/artifact/GrPCG8omKzbhVfbqarNyos
Setup: branch simulatore-v2 in /home/claude/leowizard88/giocotavolo (local only, no push). Base commit a0f1406.
Setup: Ruling: Leo answered "Fai come vuoi" — plan, experience thresholds and native execution approved as proposed — cost if wrong: thresholds revisited at Task 22 report.
Pre-flight: T2 consumes T1 CartaDef/FormatoPartita; T3-T8 consume T2 stato + T4 BusEventi; T9 registro consumed by T10-16; T17 consumes T3-T9; T18-19 consume T17; T20-22 consume T17-19. No conflicts found.
Task 1: complete (commit 520850a; tests: pytest -q -> 7 passed)
Task 2: complete (commit 193f084; tests: pytest -q -> 16 passed)
Task 3: complete (commit bc7c3a4; tests: pytest -q -> 31 passed)
Task 4: complete (commit c3c4f6e; tests: pytest -q -> 48 passed)
Task 5: complete (commit 12a93db; tests: pytest -q -> 95 passed)
Task 6: Ruling: 6.13 il turno in cui si gioca l'Incantesimo NON conta tra i N (Leo, risposta diretta): il primo turno contato è il prossimo del controllore del Terreno — costo se sbagliato: durata di tutti gli Incantesimi su Terreni propri sfalsata di un turno
Task 6: Ruling: 6.14 i token trappola non contano nel limite di 1 e non seguono i tempi di gioco (lettura di "salvo i token"); una trappola vera e un token possono convivere sullo stesso Terreno — costo se sbagliato: Serra di Yuva potrebbe accumulare meno token
Task 6: Ruling: piazzare una trappola non richiede pila vuota (6.14 non lo dice, 6.2 non la elenca) — nessun effetto osservabile, perché in risposta si usano solo rapide e abilità
Task 6: nota: gli Inneschi (6.6) oggi scattano subito in emetti (2.3) e non passano dalla pila; serve per il Cubo di pseudohumus, da riprendere nel Task 9 prima delle carte
Task 6: nota: Terreni e Strutture non-Terreno passano dalla pila solo se il chiamante usa annuncia (Task 17 deve usarla per creature, Strutture e Magie)
Task 6: complete (commit c27ac62; tests: pytest -q -> 134 passed)
