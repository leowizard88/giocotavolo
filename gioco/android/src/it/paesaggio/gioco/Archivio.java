package it.paesaggio.gioco;

import java.io.ByteArrayOutputStream;
import java.io.EOFException;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;
import java.util.zip.GZIPInputStream;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Le versioni del gioco sul telefono, con le stesse regole del programma per computer (gioco/desktop/archivio.cjs).
 * L'app ne porta una con sé (la base); quelle scaricate stanno nella cartella dei dati, un pezzo per contenuto diverso, e il foglio di ogni
 * versione dice quali pezzi usa. Così un aggiornamento scarica solo ciò che cambia, uno scarico interrotto riprende da dove era e una
 * versione che non parte lascia il posto a quella di prima. Qui dentro non c'è niente di Android: si prova anche su un computer.
 */
final class Archivio {
    /** I file che l'app porta con sé. */
    interface Base { InputStream apri(String nome) throws IOException; }
    interface Passo { void a(double quanto); }

    private static final Pattern VERSIONE = Pattern.compile("\\d{1,5}\\.\\d{1,5}\\.\\d{1,5}"), PERCORSO = Pattern.compile("\\w[\\w.\\-]*(/\\w[\\w.\\-]*)*"), SHA = Pattern.compile("[0-9a-f]{64}");
    private static final int VICINI = 65536;

    /** Un contenuto dentro il pacco: dove comincia, quanto è lungo lì, quanto pesa aperto. */
    private static final class Pezzo {
        final String sha; final long da; final int lungo, peso; final boolean gz;
        Pezzo(JSONObject o) throws JSONException {
            sha = o.getString("sha"); da = o.getLong("da"); lungo = o.getInt("lungo"); peso = o.getInt("peso"); gz = o.optInt("gz") == 1;
            if (!SHA.matcher(sha).matches() || da < 0 || lungo < 0 || peso < 0) throw new JSONException("pezzo");
        }
    }
    /** Il foglio di una versione. Se non è sensato non si costruisce. */
    private static final class Foglio {
        final String versione, pacco, testo; final int guscio; final JSONArray novita; final Map<String, Pezzo> file = new HashMap<>();
        Foglio(String t) throws JSONException {
            testo = t; JSONObject o = new JSONObject(t); versione = o.getString("versione"); guscio = o.getInt("guscio"); pacco = o.getString("pacco"); JSONArray n = o.optJSONArray("novita"); novita = n == null ? new JSONArray() : n;
            JSONObject f = o.getJSONObject("file"); for (Iterator<String> i = f.keys(); i.hasNext();) { String k = i.next(); if (!PERCORSO.matcher(k).matches()) throw new JSONException("percorso"); file.put(k, new Pezzo(f.getJSONObject(k))); }
            if (o.getInt("formato") != 1 || !VERSIONE.matcher(versione).matches() || guscio < 0 || !file.containsKey("index.html")) throw new JSONException("foglio");
        }
    }

    private final Base base; private final File dati; private final int guscio, attesa; private final String indirizzo;
    private final Foglio foglioBase; private final Map<String, String> dellaBase = new HashMap<>();
    private volatile Foglio attuale; private Foglio pronta, offerta; private URL paccoOfferto;
    /* il quaderno: quale versione è attiva, quale c'era prima, se è già partita bene */
    private String attiva, precedente, scaricata; private boolean confermata = true; private int tentativi; private final List<String> scartate = new ArrayList<>();

    Archivio(Base base, String manifestoBase, File dati, int guscio, String indirizzo, int attesa) throws IOException {
        this.base = base; this.dati = dati; this.guscio = guscio; this.indirizzo = indirizzo; this.attesa = attesa;
        foglioBase = foglio(manifestoBase); if (foglioBase == null) throw new Avviso("L’app è incompleta: va reinstallata."); attuale = foglioBase;
        for (Map.Entry<String, Pezzo> e : foglioBase.file.entrySet()) dellaBase.put(e.getValue().sha, e.getKey());
        try {
            JSONObject s = new JSONObject(leggi(new File(dati, "stato.json"))); JSONArray no = s.getJSONArray("scartate"); for (int i = 0; i < no.length(); i++) scartate.add(no.getString(i));
            attiva = testo(s, "attiva"); precedente = testo(s, "precedente"); scaricata = testo(s, "scaricata"); confermata = s.optBoolean("confermata", true); tentativi = s.optInt("tentativi");
        } catch (IOException | JSONException e) { scartate.clear(); }      // prima volta, o quaderno illeggibile: parte la base
    }

    static int confronta(String a, String b) { String[] x = a.split("\\."), y = b.split("\\."); for (int i = 0; i < 3; i++) { int d = Integer.compare(Integer.parseInt(x[i]), Integer.parseInt(y[i])); if (d != 0) return d; } return 0; }
    private static String testo(JSONObject o, String k) { return o.isNull(k) ? null : o.optString(k, null); }
    private static Foglio foglio(String t) { try { return new Foglio(t); } catch (JSONException e) { return null; } }
    private static String leggi(File f) throws IOException { return new String(Files.readAllBytes(f.toPath()), StandardCharsets.UTF_8); }
    /* prima tutto in un file accanto, poi il cambio di nome: chi legge non trova mai un file a metà */
    private static void scrivi(File f, byte[] b) throws IOException {
        Files.createDirectories(f.getParentFile().toPath()); File n = new File(f.getPath() + ".nuovo"); try (FileOutputStream o = new FileOutputStream(n)) { o.write(b); }
        Files.move(n.toPath(), f.toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
    }
    private void salva() throws IOException {
        try {
            JSONObject s = new JSONObject().put("attiva", attiva == null ? JSONObject.NULL : attiva).put("precedente", precedente == null ? JSONObject.NULL : precedente).put("scaricata", scaricata == null ? JSONObject.NULL : scaricata)
                .put("confermata", confermata).put("tentativi", tentativi).put("scartate", new JSONArray(scartate));
            scrivi(new File(dati, "stato.json"), s.toString().getBytes(StandardCharsets.UTF_8));
        } catch (JSONException e) { throw new IOException(e); }
    }
    private File pezzo(String sha) { return new File(new File(dati, "pezzi"), sha); }
    private File scheda(String v) { return new File(new File(dati, "versioni"), v + ".json"); }
    private boolean ho(Pezzo p) { return dellaBase.containsKey(p.sha) || (pezzo(p.sha).isFile() && pezzo(p.sha).length() == p.peso); }
    private List<Pezzo> mancano(Foglio m) { Set<String> visti = new HashSet<>(); List<Pezzo> l = new ArrayList<>(); for (Pezzo p : m.file.values()) if (visti.add(p.sha) && !ho(p)) l.add(p); return l; }
    /* il foglio di una versione scaricata, solo se si può davvero usare */
    private Foglio usabile(String v) {
        if (v == null || !VERSIONE.matcher(v).matches() || (scartate.contains(v) && !v.equals(scaricata))) return null; Foglio m;
        try { m = foglio(leggi(scheda(v))); } catch (IOException e) { return null; }
        return m != null && m.versione.equals(v) && m.guscio <= guscio && confronta(v, foglioBase.versione) > 0 && mancano(m).isEmpty() ? m : null;
    }

    synchronized String versione() { return attuale.versione; }
    synchronized boolean confermata() { return confermata; }

    synchronized String avvia() throws IOException {
        Foglio s = usabile(scaricata); if (s != null) { pronta = s; return applica(); }
        Foglio m = usabile(attiva);
        if (m == null) { Foglio p = usabile(precedente); attuale = p != null ? p : foglioBase; if (attuale == foglioBase) attiva = null; return attuale.versione; }
        attuale = m; if (confermata) return m.versione;
        if (tentativi >= 2) return ripiega(); tentativi++; salva(); return m.versione;
    }
    /** Il gioco dice che è partito: questa versione è buona, i pezzi delle versioni lontane si buttano. */
    synchronized void conferma() throws IOException {
        if (confermata) return; confermata = true; tentativi = 0; salva(); Set<String> tieni = new HashSet<>(), servono = new HashSet<>();
        for (String v : new String[] { attiva, precedente }) if (v != null) { tieni.add(v + ".json"); try { Foglio m = foglio(leggi(scheda(v))); if (m != null) for (Pezzo p : m.file.values()) servono.add(p.sha); } catch (IOException e) { /* non c'è più */ } }
        butta("versioni", tieni); butta("pezzi", servono);
    }
    private void butta(String dir, Set<String> tranne) { File[] l = new File(dati, dir).listFiles(); if (l != null) for (File f : l) if (!tranne.contains(f.getName())) f.delete(); }
    /** La versione attuale non parte: si torna a quella di prima, o a quella dell'app. */
    synchronized String ripiega() throws IOException {
        String no = attuale.versione; if (attuale != foglioBase && !scartate.contains(no)) scartate.add(no);
        Foglio p = usabile(precedente); attuale = p != null ? p : foglioBase; attiva = attuale == foglioBase ? null : attuale.versione; precedente = null; confermata = true; tentativi = 0; salva(); return attuale.versione;
    }
    /** Il contenuto di un file della versione attuale, o null se non è nel gioco. */
    InputStream trova(String nome) throws IOException {
        Pezzo p = attuale.file.get(nome); if (p == null) return null; String b = dellaBase.get(p.sha); if (b != null) return base.apri(b); File f = pezzo(p.sha); return f.isFile() ? new FileInputStream(f) : null;
    }

    private HttpURLConnection chiedi(URL url, String range) throws IOException {
        HttpURLConnection c = (HttpURLConnection) url.openConnection(); c.setConnectTimeout(attesa); c.setReadTimeout(attesa); c.setUseCaches(false); if (range != null) { c.setRequestProperty("Range", range); c.setRequestProperty("Accept-Encoding", "identity"); }
        int s = c.getResponseCode(); if (s < 200 || s > 299) { c.disconnect(); throw new Avviso("Il sito degli aggiornamenti risponde " + s + ".", s); } return c;
    }
    JSONObject controlla() throws IOException {
        URL qui = new URL(indirizzo); HttpURLConnection c; Foglio m; URL pacco = null;
        // finché nessuna versione è pubblica il foglio non c'è: non è un guasto della rete
        try { c = chiedi(qui, null); } catch (Avviso a) { throw a.stato == 404 ? new Avviso("Nessun aggiornamento è stato pubblicato finora.") : a; }
        try (InputStream i = c.getInputStream()) { m = foglio(new String(tutto(i, 20_000_000), StandardCharsets.UTF_8)); } finally { c.disconnect(); }
        if (m != null) try { pacco = new URL(qui, m.pacco); } catch (IOException e) { /* sotto si dice che cosa non va */ }
        if (pacco == null || !origine(pacco).equals(origine(qui))) throw new Avviso("Il foglio delle versioni non si legge.");
        synchronized (this) {
            boolean nuova = confronta(m.versione, attuale.versione) > 0; offerta = nuova ? m : null; paccoOfferto = pacco; if (pronta != null && !pronta.versione.equals(m.versione)) pronta = null; long peso = 0; if (nuova) for (Pezzo p : mancano(m)) peso += p.lungo;
            try {
                return new JSONObject().put("nuova", nuova).put("versione", m.versione).put("attuale", attuale.versione).put("novita", m.novita).put("peso", peso).put("serveProgramma", m.guscio > guscio).put("scartata", scartate.contains(m.versione)).put("pronta", pronta != null);
            } catch (JSONException e) { throw new IOException(e); }
        }
    }
    private static String origine(URL u) { return u.getProtocol() + "://" + u.getHost() + ":" + (u.getPort() < 0 ? u.getDefaultPort() : u.getPort()); }

    String scarica(Passo passo) throws IOException {
        Foglio m; URL pacco; synchronized (this) { m = offerta; pacco = paccoOfferto; } if (m == null) throw new Avviso("Non c’è niente da scaricare."); if (m.guscio > guscio) throw new Avviso("Questa versione chiede l’app nuova.");
        List<Pezzo> l = mancano(m); l.sort((a, b) -> Long.compare(a.da, b.da)); long tutto = 0; for (Pezzo p : l) tutto += p.lungo; double fatto = 0; passo.a(0);
        for (int i = 0; i < l.size();) {
            int j = i; while (j + 1 < l.size() && l.get(j + 1).da - (l.get(j).da + l.get(j).lungo) <= VICINI) j++;      // i pezzi vicini si chiedono insieme
            long da = l.get(i).da, a = l.get(j).da + l.get(j).lungo - 1; HttpURLConnection c = chiedi(pacco, "bytes=" + da + "-" + a);
            try (InputStream in = c.getInputStream()) {
                long qui = c.getResponseCode() == 206 ? da : 0; byte[] t = new byte[65536];
                for (; i <= j; i++) {
                    Pezzo p = l.get(i); while (qui < p.da) qui += prendi(in, t, (int) Math.min(t.length, p.da - qui)); byte[] b = new byte[p.lungo];
                    for (int n = 0; n < b.length;) { int k = prendi(in, t, Math.min(t.length, b.length - n)); System.arraycopy(t, 0, b, n, k); n += k; qui += k; fatto += k; passo.a(Math.min(1, fatto / Math.max(1, tutto))); }
                    metti(p, b);
                }
            } catch (EOFException e) { throw new Avviso("Lo scarico si è interrotto."); } finally { c.disconnect(); }
        }
        if (!mancano(m).isEmpty()) throw new Avviso("Lo scarico non è completo."); scrivi(scheda(m.versione), m.testo.getBytes(StandardCharsets.UTF_8));
        synchronized (this) { scaricata = m.versione; salva(); pronta = m; } passo.a(1); return m.versione;
    }
    private static int prendi(InputStream in, byte[] t, int quanti) throws IOException { int k = in.read(t, 0, quanti); if (k < 0) throw new EOFException(); return k; }
    private static byte[] tutto(InputStream in, int massimo) throws IOException { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] t = new byte[65536]; for (int k; (k = in.read(t)) >= 0;) { o.write(t, 0, k); if (o.size() > massimo) throw new IOException("troppo grande"); } return o.toByteArray(); }
    private void metti(Pezzo p, byte[] b) throws IOException {
        byte[] x = b; if (p.gz) try (InputStream g = new GZIPInputStream(new java.io.ByteArrayInputStream(b))) { x = tutto(g, p.peso); } catch (IOException e) { x = null; }
        if (x == null || x.length != p.peso || !impronta(x).equals(p.sha)) throw new Avviso("Un file è arrivato rovinato. Riprova."); scrivi(pezzo(p.sha), x);
    }
    static String impronta(byte[] b) { try { StringBuilder s = new StringBuilder(); for (byte x : MessageDigest.getInstance("SHA-256").digest(b)) s.append(String.format("%02x", x)); return s.toString(); } catch (java.security.NoSuchAlgorithmException e) { throw new IllegalStateException(e); } }

    synchronized String applica() throws IOException {
        if (pronta == null) throw new Avviso("Nessuna versione è pronta."); String v = pronta.versione, buona = confermata && attuale != foglioBase ? attuale.versione : confermata ? null : precedente;
        attiva = v; precedente = buona; scaricata = null; confermata = false; tentativi = 1; scartate.remove(v); salva(); attuale = pronta; pronta = offerta = null; return v;
    }
}
