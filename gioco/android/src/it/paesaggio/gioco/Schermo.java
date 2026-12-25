package it.paesaggio.gioco;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Paesaggio per Android: una schermata che apre il gioco e sa scaricarne le versioni nuove. Come il programma per computer (gioco/desktop),
 * qui non c'è niente del gioco: tutto quello che si vede arriva dai contenuti (vedi Archivio), così si aggiorna senza reinstallare.
 */
public final class Schermo extends Activity {
    private static final String SITO = "https://github.com/leowizard88/giocotavolo/releases/latest/download/", APP = SITO + "Paesaggio-Android.apk";
    /* sempre lo stesso indirizzo: mazzi e preferenze sopravvivono agli aggiornamenti. Non esce mai in rete: «.invalid» non esiste per definizione */
    static final String OSPITE = "paesaggio.invalid", CASA = "https://" + OSPITE + "/";
    private static final Map<String, String> TIPI = new HashMap<>();
    static { String[] t = { "html", "text/html", "js", "text/javascript", "mjs", "text/javascript", "css", "text/css", "json", "application/json", "wasm", "application/wasm", "webp", "image/webp", "png", "image/png", "svg", "image/svg+xml", "woff2", "font/woff2", "wav", "audio/wav", "ogg", "audio/ogg", "mp3", "audio/mpeg", "glb", "model/gltf-binary" }; for (int i = 0; i < t.length; i += 2) TIPI.put(t[i], t[i + 1]); }
    /* le macchine di prova (emulatori) possono usare un sito finto e guardare dentro la pagina; un telefono in vendita è sempre «user» */
    private static final boolean IN_PROVA = !"user".equals(Build.TYPE);

    private final ExecutorService lavori = Executors.newSingleThreadExecutor(); private final Handler filo = new Handler(Looper.getMainLooper());
    private Archivio archivio; private Guardia guardia; private FrameLayout cornice; private WebView web; private int guscio, cadute; private long uscita; private boolean davanti, spenta;

    @Override protected void onCreate(Bundle stato) {
        super.onCreate(stato); getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        String sito = SITO + "aggiornamento.json"; long silenzio = 120_000; if (IN_PROVA) { String s = getIntent().getStringExtra("aggiornamenti"); if (s != null) sito = s; silenzio = getIntent().getIntExtra("guardia", 120_000); WebView.setWebContentsDebuggingEnabled(true); }
        guardia = new Guardia(silenzio, 900_000, this::caduta); cornice = new FrameLayout(this); cornice.setBackgroundColor(Color.rgb(12, 11, 14)); setContentView(cornice); margini(); intero();
        try {
            String foglio = new String(leggi(getAssets().open("gioco.json")), StandardCharsets.UTF_8); guscio = new JSONObject(foglio).getInt("guscio");
            archivio = new Archivio((n) -> getAssets().open("gioco/" + n), foglio, new File(getFilesDir(), "gioco"), guscio, sito, 30_000); archivio.avvia();
        } catch (IOException | JSONException e) { Log.e("Paesaggio", "non si apre", e); Toast.makeText(this, "Paesaggio non si apre: " + e.getMessage(), Toast.LENGTH_LONG).show(); finish(); return; }
        apri();
    }

    // ---- la schermata ----
    /* tutto lo schermo è del gioco; le barre tornano strisciando dal bordo */
    @SuppressWarnings("deprecation") private void intero() {
        if (Build.VERSION.SDK_INT >= 30) { getWindow().setDecorFitsSystemWindows(false); WindowInsetsController c = getWindow().getInsetsController(); if (c != null) { c.hide(WindowInsets.Type.systemBars()); c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); } }
        else getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }
    /* il gioco sta fuori dal foro della fotocamera e sopra la tastiera */
    @SuppressWarnings("deprecation") private void margini() {
        cornice.setOnApplyWindowInsetsListener((v, i) -> {
            if (Build.VERSION.SDK_INT >= 30) { Insets m = i.getInsets(WindowInsets.Type.displayCutout() | WindowInsets.Type.ime()); v.setPadding(m.left, m.top, m.right, m.bottom); return WindowInsets.CONSUMED; }
            int sotto = i.getSystemWindowInsetBottom(); v.setPadding(0, 0, 0, sotto > v.getRootView().getHeight() / 6 ? sotto : 0); return i.consumeSystemWindowInsets();
        });
    }
    @Override public void onWindowFocusChanged(boolean si) { super.onWindowFocusChanged(si); if (si) intero(); }

    @SuppressLint("SetJavaScriptEnabled") private void apri() {
        if (web != null) { cornice.removeView(web); web.destroy(); } web = new WebView(this); web.setBackgroundColor(Color.rgb(12, 11, 14)); web.setOverScrollMode(View.OVER_SCROLL_NEVER); web.setVerticalScrollBarEnabled(false); web.setHorizontalScrollBarEnabled(false);
        WebSettings s = web.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setTextZoom(100);
        /* di suo il WebView non scende sotto gli 8 punti: le carte piccole misurano in em molto meno, e i testi uscivano dalla carta */
        s.setMinimumFontSize(1); s.setMinimumLogicalFontSize(1);
        s.setSupportZoom(false); s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        web.setWebViewClient(new Pagina()); web.addJavascriptInterface(new Ponte(), "PAESAGGIO_ANDROID"); cornice.addView(web, new FrameLayout.LayoutParams(-1, -1)); carica();
    }
    private void carica() { guardia.ferma(); if (davanti && !archivio.confermata()) guardia.parti(); web.loadUrl(CASA); }
    /* la versione non parte: se è appena arrivata si torna a quella di prima, se andava si riprova un paio di volte */
    private void caduta() { if (spenta) return; try { if (!archivio.confermata()) { archivio.ripiega(); apri(); } else if (++cadute < 3) apri(); } catch (IOException e) { Log.e("Paesaggio", "caduta", e); } }

    @Override protected void onResume() { super.onResume(); davanti = true; if (web != null) { web.onResume(); if (!archivio.confermata()) guardia.parti(); } }
    /* dietro alle altre app il gioco rallenta apposta: la guardia non deve scambiarlo per un guasto */
    @Override protected void onPause() { davanti = false; guardia.ferma(); if (web != null) web.onPause(); super.onPause(); }
    @Override protected void onDestroy() { spenta = true; guardia.ferma(); lavori.shutdown(); if (web != null) { cornice.removeAllViews(); web.destroy(); web = null; } super.onDestroy(); }

    /* il tasto Indietro chiude quello che è aperto nel gioco; sul menu, dove non c'è più niente da chiudere, si esce premendolo due volte.
       Conta quando si preme, non quando la pagina risponde: su un telefono lento la risposta arriva anche secondi dopo */
    @SuppressWarnings("deprecation") @Override public void onBackPressed() {
        if (web == null) { finish(); return; }
        final long ora = android.os.SystemClock.elapsedRealtime(); web.evaluateJavascript("!!window.PAESAGGIO?.indietro?.()", (r) -> { if ("true".equals(r) || spenta) return; if (uscita > 0 && ora - uscita < 2500) finish(); else { uscita = ora; Toast.makeText(this, "Premi ancora per uscire", Toast.LENGTH_SHORT).show(); } });
    }
    private void fuori(Uri u) { try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (ActivityNotFoundException e) { Toast.makeText(this, "Non trovo un’app per aprire la pagina.", Toast.LENGTH_LONG).show(); } }

    // ---- i file del gioco ----
    private static byte[] leggi(InputStream in) throws IOException { try (InputStream i = in) { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] t = new byte[65536]; for (int k; (k = i.read(t)) >= 0;) o.write(t, 0, k); return o.toByteArray(); } }
    private static WebResourceResponse risposta(int stato, String tipo, InputStream dentro) {
        Map<String, String> h = new HashMap<>(); h.put("Cache-Control", "no-store"); return new WebResourceResponse(tipo, tipo.startsWith("text/") ? "utf-8" : null, stato, stato == 200 ? "OK" : "Not Found", h, dentro);
    }
    private WebResourceResponse servi(Uri u) {
        String p = u.getPath(), n = p == null || p.length() < 2 ? "index.html" : p.substring(1);
        try {
            if (n.equals("ponte-android.js")) return risposta(200, "text/javascript", getAssets().open("ponte.js")); InputStream f = archivio.trova(n); if (f == null) return risposta(404, "text/plain", new ByteArrayInputStream(new byte[0]));
            // il ponte entra nella pagina prima del gioco
            if (n.equals("index.html")) f = new ByteArrayInputStream(new String(leggi(f), StandardCharsets.UTF_8).replace("<body>", "<body><script src=\"ponte-android.js\"></script>").getBytes(StandardCharsets.UTF_8));
            String t = TIPI.get(n.substring(n.lastIndexOf('.') + 1)); return risposta(200, t == null ? "application/octet-stream" : t, f);
        } catch (IOException e) { Log.e("Paesaggio", "non leggo " + n, e); return risposta(404, "text/plain", new ByteArrayInputStream(new byte[0])); }
    }
    private final class Pagina extends WebViewClient {
        @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return OSPITE.equals(r.getUrl().getHost()) ? servi(r.getUrl()) : null; }
        @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { Uri u = r.getUrl(); if (OSPITE.equals(u.getHost())) return false; if ("https".equals(u.getScheme())) fuori(u); return true; }
        @Override public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) { if (r.isForMainFrame()) filo.post(Schermo.this::caduta); }
        /* se il sistema chiude la pagina per far posto alle altre app non è colpa della versione: si riapre e basta */
        @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { if (v != web) return true; if (d.didCrash()) caduta(); else apri(); return true; }
    }

    // ---- il solo passaggio fra il gioco e l'app: quale versione gira e che cosa fare con gli aggiornamenti (vedi ponte.js) ----
    private final class Ponte {
        @JavascriptInterface public String chi() { try { return new JSONObject().put("sistema", "android").put("guscio", guscio).put("versione", archivio.versione()).toString(); } catch (JSONException e) { return "{}"; } }
        @JavascriptInterface public void viva() { filo.post(guardia::viva); }
        @JavascriptInterface public void chiama(int id, String nome) {
            if (spenta) return; if (nome.equals("pronto")) filo.post(guardia::ferma);
            lavori.execute(() -> {
                JSONObject r = new JSONObject();
                try { Object v = fai(nome); r.put("ok", v == null ? JSONObject.NULL : v); } catch (Exception e) { Log.w("Paesaggio", nome, e); String t = e instanceof Avviso ? e.getMessage() : poco(e) ? "Sul telefono non c’è più spazio." : "Non riesco a raggiungere il sito degli aggiornamenti. Controlla la connessione."; try { r.put("errore", t); } catch (JSONException x) { /* resta vuoto */ } }
                di("risposta(" + id + "," + r + ")"); if (nome.equals("applica") && r.has("ok")) filo.postDelayed(() -> { if (!spenta) carica(); }, 50);
            });
        }
    }
    private static boolean poco(Throwable e) { for (; e != null; e = e.getCause()) if (String.valueOf(e.getMessage()).contains("ENOSPC")) return true; return false; }
    private long ultimo;
    private Object fai(String nome) throws IOException {
        switch (nome) {
            case "pronto": archivio.conferma(); return null;
            case "controlla": return archivio.controlla();
            case "scarica": return archivio.scarica((x) -> { long ora = System.currentTimeMillis(); if (x < 1 && x > 0 && ora - ultimo < 100) return; ultimo = ora; di("passo(" + x + ")"); });
            case "applica": return archivio.applica();
            case "installatore": filo.post(() -> fuori(Uri.parse(APP))); return null;
            default: throw new IOException("non so fare " + nome);
        }
    }
    private void di(String che) { filo.post(() -> { if (web != null) web.evaluateJavascript("window.PONTE_ANDROID?." + che, null); }); }
}
