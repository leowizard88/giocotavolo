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
