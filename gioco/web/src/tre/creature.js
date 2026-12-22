import { CREATURE1 } from './creature1.js';
import { CREATURE2 } from './creature2.js';
import { guerrieroDivergente, maiale, ominoNero, uomoVerdura } from './prova_modelli.js';
export const CREATURE = { ...CREATURE1, ...CREATURE2, 'Maiale': maiale, 'Grande uomo verdura': uomoVerdura, 'Guerriero divergente': guerrieroDivergente, 'Omino nero': ominoNero };
