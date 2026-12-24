package it.paesaggio.gioco;

import android.os.Handler;
import android.os.Looper;

/**
 * Una versione appena arrivata deve dire "sono partita". Finché dà segni di vita si aspetta, anche su un telefono lento; se tace per
 * `silenzio` millisecondi, o se dopo `tetto` non è ancora pronta, si torna alla versione di prima. Come gioco/desktop/guardia.cjs.
 */
final class Guardia {
    private static final Object BREVE = new Object();
    private final Handler h = new Handler(Looper.getMainLooper()); private final long silenzio, tetto; private final Runnable caduta; private boolean attiva;
    Guardia(long silenzio, long tetto, Runnable caduta) { this.silenzio = silenzio; this.tetto = tetto; this.caduta = caduta; }
    void ferma() { attiva = false; h.removeCallbacksAndMessages(null); }
    void parti() { ferma(); attiva = true; h.postDelayed(this::scatta, tetto); viva(); }
    void viva() { if (!attiva) return; h.removeCallbacksAndMessages(BREVE); h.postAtTime(this::scatta, BREVE, android.os.SystemClock.uptimeMillis() + silenzio); }
    private void scatta() { ferma(); caduta.run(); }
}
