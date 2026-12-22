import json
S='/tmp/claude-0/s/475558273037/scratchpad/'
json.dump([["Big EB 7600","Le creature scoperte che controlli hanno +1/+1.","Le creature scoperte in questa lane hanno +1/+1. (La punizione di fine turno resta.)"],["Rovine proibite","Fine turno: distruggi una tua creatura, distruggi una tua Struttura, oppure perdi 2 vita.","Fine turno: perdi 1 vita. (La pesca se la lane è vuota resta.)"],
["Pianura lancinante","Inizio turno: 1 danno alle creature scoperte in questa lane.","Inizio turno: 1 danno alle creature scoperte in questa lane e nella lane avversaria di fronte."],
["Fiume di sangue","Inizio turno: 1 danno alle creature scoperte non Zombie in questa lane.","Uguale, ma anche nella lane avversaria di fronte."],
["Cava di cristalli","Crea 1 Cristallo di mana a turno.","Crea 2 Cristalli di mana a turno."]],open(S+'pdfd/testi_carte.json','w'),ensure_ascii=False)
