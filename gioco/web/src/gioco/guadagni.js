// Che cosa ha guadagnato una creatura fra due viste della partita: keyword nuove e attacco in più, pronti da leggere.
export const creaturaIn = (v, uid) => { for (const g of v?.giocatori || []) for (const l of g.lane) for (const c of l.creature) if (c.uid === uid) return c; return null; };
export function guadagni(prima, dopo) { if (!prima || !dopo) return []; const su = dopo.attacco - prima.attacco; return [...dopo.keyword.filter((k) => !prima.keyword.includes(k)), ...(su > 0 ? [`+${su} attacco`] : [])]; }
