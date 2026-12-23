// Una versione appena arrivata deve dire "sono partita". Finché dà segni di vita si aspetta, anche su un computer lento;
// se tace per `silenzio` millisecondi, o se dopo `tetto` non è ancora pronta, si torna alla versione di prima.
exports.guardia = ({ silenzio, tetto, caduta }) => {
  let breve = null, lunga = null; const ferma = () => { clearTimeout(breve); clearTimeout(lunga); breve = lunga = null; }; const scatta = () => { ferma(); caduta(); };
  return { ferma, parti() { ferma(); breve = setTimeout(scatta, silenzio); lunga = setTimeout(scatta, tetto); }, viva() { if (!lunga) return; clearTimeout(breve); breve = setTimeout(scatta, silenzio); } };
};
