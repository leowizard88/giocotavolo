package it.paesaggio.gioco;

/** Un errore scritto per chi gioca: il resto è un guasto tecnico. */
final class Avviso extends java.io.IOException {
    final int stato;
    Avviso(String testo) { this(testo, 0); }
    Avviso(String testo, int stato) { super(testo); this.stato = stato; }
}
