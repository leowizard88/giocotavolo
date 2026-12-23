package it.paesaggio.gioco;

import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.zip.GZIPOutputStream;
import org.json.JSONArray;
import org.json.JSONObject;

/** L'archivio delle versioni su Android, con le stesse prove di quello per computer (gioco/desktop/prove/archivio.test.cjs). Lo lancia prove/archivio.sh */
public final class ProvaArchivio {
    interface Prova { void fai() throws Exception; }
    static final Map<String, String> V1 = Map.of("index.html", "uno", "gioco.js", "codice uno", "arte/prato.webp", "P".repeat(5000), "suoni/a.wav", "suono"), V2 = con(V1, "gioco.js", "codice due", "arte/lago.webp", "L".repeat(3000));
    static final Map<String, byte[]> rete = Collections.synchronizedMap(new HashMap<>()); static final List<String> chieste = Collections.synchronizedList(new ArrayList<>());
    static boolean senzaRange, zitto; static long taglia = -1; static HttpServer server; static File dove; static int fatte, rotte;

    static Map<String, String> con(Map<String, String> m, String... c) { Map<String, String> r = new HashMap<>(m); for (int i = 0; i < c.length; i += 2) r.put(c[i], c[i + 1]); return r; }
    record Pacco(JSONObject foglio, byte[] dati) { JSONObject di(String n) { return foglio.getJSONObject("file").getJSONObject(n); } }
    /* lo stesso formato di gioco/desktop/pacco.cjs */
    static Pacco pacco(String versione, Map<String, String> file, int guscio) throws IOException {
        ByteArrayOutputStream o = new ByteArrayOutputStream(); JSONObject f = new JSONObject();
        for (Map.Entry<String, String> e : new TreeMap<>(file).entrySet()) {
            byte[] b = e.getValue().getBytes(StandardCharsets.UTF_8); ByteArrayOutputStream z = new ByteArrayOutputStream(); try (GZIPOutputStream g = new GZIPOutputStream(z)) { g.write(b); } boolean gz = z.size() < b.length * 0.97; byte[] x = gz ? z.toByteArray() : b;
            JSONObject p = new JSONObject().put("sha", Archivio.impronta(b)).put("da", o.size()).put("lungo", x.length).put("peso", b.length); if (gz) p.put("gz", 1); f.put(e.getKey(), p); o.write(x);
        }
        return new Pacco(new JSONObject().put("formato", 1).put("versione", versione).put("guscio", guscio).put("pacco", "contenuti.bin").put("novita", new JSONArray().put(new JSONObject().put("versione", versione))).put("file", f), o.toByteArray());
    }
    static Pacco esce(String versione, Map<String, String> file, int guscio) throws IOException { Pacco p = pacco(versione, file, guscio); rete.put("/aggiornamento.json", p.foglio.toString().getBytes(StandardCharsets.UTF_8)); rete.put("/contenuti.bin", p.dati); return p; }
    static Pacco esce(String versione, Map<String, String> file) throws IOException { return esce(versione, file, 1); }

    static void rispondi(HttpExchange q) throws IOException {
        String u = q.getRequestURI().getPath(), r = q.getRequestHeaders().getFirst("Range"); chieste.add(u + (r == null ? "" : " " + r)); byte[] x = rete.get(u); if (x == null) { q.sendResponseHeaders(404, -1); q.close(); return; }
        if (r == null || senzaRange) { q.sendResponseHeaders(200, x.length); q.getResponseBody().write(x); q.close(); return; }
        String[] v = r.substring(6).split("-"); int da = Integer.parseInt(v[0]), a = Integer.parseInt(v[1]); q.sendResponseHeaders(206, a - da + 1);
        if (zitto) { q.getResponseBody().write(x, da, 1); q.getResponseBody().flush(); try { Thread.sleep(1500); } catch (InterruptedException e) { /* fine */ } q.close(); return; }
        if (taglia >= 0 && a >= taglia) { q.getResponseBody().write(x, da, (int) taglia - da); try { q.getResponseBody().flush(); } finally { q.close(); } return; }
        q.getResponseBody().write(x, da, a - da + 1); q.close();
    }
    static Map<String, String> base = V1; static String versioneBase = "1.0.0", indirizzo;
    static Archivio apri() throws IOException {
        Map<String, String> b = base; return new Archivio((n) -> new java.io.ByteArrayInputStream(b.get(n).getBytes(StandardCharsets.UTF_8)), pacco(versioneBase, b, 1).foglio.toString(), new File(dove, "dati"), 1, indirizzo, 500);
    }
    static Archivio aperto() throws IOException { Archivio a = apri(); a.avvia(); return a; }
    static String testo(Archivio a, String n) throws IOException { try (InputStream i = a.trova(n)) { return i == null ? null : new String(i.readAllBytes(), StandardCharsets.UTF_8); } }
    static void aggiorna(Archivio a) throws IOException { a.controlla(); a.scarica((x) -> { }); a.applica(); }
    static int pezzi() { return new File(dove, "dati/pezzi").list().length; }
    static void uguale(Object avuto, Object atteso) { if (!java.util.Objects.equals(avuto, atteso)) throw new AssertionError("avuto " + avuto + ", atteso " + atteso); }
    static void vero(boolean x) { uguale(x, true); }
    static void rifiuta(Prova p, String che) throws Exception { try { p.fai(); } catch (IOException e) { if (!String.valueOf(e.getMessage()).contains(che)) throw new AssertionError("errore diverso: " + e); return; } throw new AssertionError("doveva dare errore: " + che); }
    static void cancella(File f) { File[] l = f.listFiles(); if (l != null) for (File x : l) cancella(x); f.delete(); }
    static void prova(String nome, Prova p) throws Exception {
        dove = Files.createTempDirectory("paesaggio-").toFile(); rete.clear(); chieste.clear(); senzaRange = zitto = false; taglia = -1; base = V1; versioneBase = "1.0.0"; indirizzo = "http://127.0.0.1:" + server.getAddress().getPort() + "/aggiornamento.json";
        try { p.fai(); fatte++; System.out.println("ok  " + nome); } catch (Throwable e) { rotte++; System.out.println("NO  " + nome); e.printStackTrace(System.out); } finally { cancella(dove); }
    }

    public static void main(String[] args) throws Exception {
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0); server.setExecutor(java.util.concurrent.Executors.newCachedThreadPool((r) -> { Thread t = new Thread(r); t.setDaemon(true); return t; })); server.createContext("/", (q) -> { try { rispondi(q); } catch (IOException e) { q.close(); } }); server.start();
        prova("le versioni si confrontano per numero", () -> { vero(Archivio.confronta("1.10.0", "1.9.9") > 0); vero(Archivio.confronta("1.0.0", "1.0.1") < 0); uguale(Archivio.confronta("2.0.0", "2.0.0"), 0); });
        prova("appena installata parte la versione dell'app", () -> { Archivio a = apri(); uguale(a.avvia(), "1.0.0"); uguale(testo(a, "gioco.js"), "codice uno"); });
        prova("un percorso che non è nel gioco non si apre", () -> { Archivio a = aperto(); uguale(a.trova("../stato.json"), null); uguale(a.trova("manca.js"), null); });
        prova("se è già l'ultima, o il sito è più vecchio, non c'è niente", () -> { Archivio a = aperto(); esce("1.0.0", V1); uguale(a.controlla().getBoolean("nuova"), false); esce("0.9.0", V2); uguale(a.controlla().getBoolean("nuova"), false); });
        prova("una versione nuova dice novità e peso dei soli file cambiati", () -> { Archivio a = aperto(); Pacco p = esce("1.1.0", V2); JSONObject r = a.controlla(); vero(r.getBoolean("nuova")); uguale(r.getJSONArray("novita").length(), 1); uguale(r.getLong("peso"), p.di("gioco.js").getLong("lungo") + p.di("arte/lago.webp").getLong("lungo")); });
        prova("scarica solo i pezzi che mancano; la nuova parte dopo applica", () -> {
            Archivio a = aperto(); esce("1.1.0", V2); a.controlla(); List<Double> passi = new ArrayList<>(); a.scarica(passi::add); for (String c : chieste) if (c.startsWith("/contenuti")) vero(c.contains("bytes=")); uguale(testo(a, "gioco.js"), "codice uno"); uguale(passi.get(passi.size() - 1), 1.0);
            for (int i = 1; i < passi.size(); i++) vero(passi.get(i) >= passi.get(i - 1) && passi.get(i) <= 1); uguale(a.applica(), "1.1.0"); uguale(testo(a, "gioco.js"), "codice due"); uguale(testo(a, "arte/prato.webp"), V1.get("arte/prato.webp")); uguale(testo(a, "arte/lago.webp"), V2.get("arte/lago.webp")); uguale(pezzi(), 2);
        });
        prova("va anche se il sito manda sempre il pacco intero", () -> { senzaRange = true; Archivio a = aperto(); esce("1.1.0", V2); aggiorna(a); uguale(testo(a, "arte/lago.webp"), V2.get("arte/lago.webp")); });
        prova("chiusa e riaperta resta la versione nuova", () -> { Archivio a = aperto(); esce("1.1.0", V2); aggiorna(a); a.conferma(); Archivio b = apri(); uguale(b.avvia(), "1.1.0"); uguale(testo(b, "gioco.js"), "codice due"); });
        prova("un file rovinato non entra e resta la versione di prima", () -> { Archivio a = aperto(); Pacco p = esce("1.1.0", V2); JSONObject k = p.di("arte/lago.webp"); Arrays.fill(p.dati, k.getInt("da"), k.getInt("da") + k.getInt("lungo"), (byte) 7); a.controlla(); rifiuta(() -> a.scarica((x) -> { }), "rovinato"); rifiuta(a::applica, "pronta"); uguale(apri().avvia(), "1.0.0"); });
        prova("uno scarico interrotto riprende dai pezzi già arrivati, anche dopo aver chiuso", () -> {
            Archivio a = aperto(); Map<String, String> f = con(V1, "a.bin", "a1b2".repeat(300), "z.bin", "z9y8".repeat(300)); Pacco p = esce("1.1.0", f); taglia = p.di("z.bin").getLong("da"); a.controlla(); rifiuta(() -> a.scarica((x) -> { }), ""); uguale(testo(a, "gioco.js"), "codice uno");
            taglia = -1; Archivio b = aperto(); b.conferma(); uguale(b.controlla().getLong("peso"), p.di("z.bin").getLong("lungo")); aggiorna(b); uguale(testo(b, "z.bin"), f.get("z.bin")); uguale(testo(b, "a.bin"), f.get("a.bin"));
        });
        prova("se la rete tace lo scarico si ferma con un errore", () -> { Archivio a = aperto(); esce("1.1.0", V2); a.controlla(); zitto = true; rifiuta(() -> a.scarica((x) -> { }), ""); });
        prova("senza rete il gioco resta com'è", () -> { indirizzo = "http://127.0.0.1:9/a.json"; Archivio a = aperto(); rifiuta(a::controlla, ""); uguale(testo(a, "index.html"), "uno"); });
        prova("se nessuna versione è uscita lo dice", () -> { Archivio a = aperto(); rifiuta(a::controlla, "Nessun aggiornamento è stato pubblicato"); });
        prova("un foglio senza senso viene rifiutato", () -> { Archivio a = aperto(); String sha = "a".repeat(64); for (String t : new String[] { "<html>", "{}", "{\"formato\":1,\"versione\":\"../x\",\"guscio\":1,\"file\":{}}", "{\"formato\":1,\"versione\":\"9.0.0\",\"guscio\":1,\"pacco\":\"contenuti.bin\",\"file\":{\"index.html\":{\"sha\":\"" + sha + "\",\"da\":0,\"lungo\":1,\"peso\":1},\"../fuori\":{\"sha\":\"" + sha + "\",\"da\":0,\"lungo\":1,\"peso\":1}}}" }) { rete.put("/aggiornamento.json", t.getBytes(StandardCharsets.UTF_8)); rifiuta(a::controlla, "versioni"); } });
        prova("il pacco si scarica solo dallo stesso sito del foglio", () -> { Archivio a = aperto(); Pacco p = esce("1.1.0", V2); rete.put("/aggiornamento.json", p.foglio.put("pacco", "http://altrove.example/contenuti.bin").toString().getBytes(StandardCharsets.UTF_8)); rifiuta(a::controlla, "versioni"); });
        prova("una versione che chiede un'app più nuova si annuncia ma non si scarica", () -> { Archivio a = aperto(); esce("2.0.0", V2, 2); JSONObject r = a.controlla(); vero(r.getBoolean("nuova") && r.getBoolean("serveProgramma")); rifiuta(() -> a.scarica((x) -> { }), "app nuova"); });
        prova("se la nuova non parte si torna a quella di prima", () -> { Archivio a = aperto(); esce("1.1.0", V2); aggiorna(a); a.conferma(); esce("1.2.0", con(V2, "gioco.js", "rotto")); aggiorna(a); uguale(a.ripiega(), "1.1.0"); uguale(testo(a, "gioco.js"), "codice due"); uguale(apri().avvia(), "1.1.0"); JSONObject r = a.controlla(); uguale(r.getString("versione"), "1.2.0"); vero(r.getBoolean("scartata")); });
        prova("chi chiude il gioco bianco e lo riapre ritrova la versione buona", () -> { Archivio a = aperto(); esce("1.1.0", V2); aggiorna(a); uguale(apri().avvia(), "1.1.0"); uguale(apri().avvia(), "1.0.0"); uguale(apri().avvia(), "1.0.0"); });
        prova("una versione scartata si può riprovare a mano", () -> { Archivio a = aperto(); esce("1.1.0", V2); aggiorna(a); a.ripiega(); aggiorna(a); uguale(testo(a, "gioco.js"), "codice due"); a.conferma(); uguale(a.controlla().getBoolean("scartata"), false); });
        prova("un'app reinstallata più nuova vince sui contenuti scaricati prima", () -> { Archivio a = aperto(); esce("1.1.0", V2); aggiorna(a); a.conferma(); versioneBase = "1.2.0"; base = con(V1, "gioco.js", "codice tre"); Archivio b = apri(); uguale(b.avvia(), "1.2.0"); uguale(testo(b, "gioco.js"), "codice tre"); });
        prova("se manca un pezzo o il quaderno è illeggibile parte la versione dell'app", () -> { Archivio a = aperto(); esce("1.1.0", V2); aggiorna(a); a.conferma(); new File(dove, "dati/pezzi").listFiles()[0].delete(); uguale(apri().avvia(), "1.0.0"); Files.writeString(new File(dove, "dati/stato.json").toPath(), "{rotto"); uguale(apri().avvia(), "1.0.0"); });
        prova("i pezzi che non servono più spariscono", () -> { Archivio a = aperto(); for (String[] v : new String[][] { { "1.1.0", "due" }, { "1.2.0", "tre" }, { "1.3.0", "quattro" } }) { esce(v[0], con(V1, "gioco.js", v[1])); aggiorna(a); a.conferma(); } uguale(pezzi(), 2); uguale(testo(a, "gioco.js"), "quattro"); uguale(a.ripiega(), "1.2.0"); uguale(testo(a, "gioco.js"), "tre"); });
        prova("chi scarica e chiude senza applicare trova la nuova alla riapertura", () -> { Archivio a = aperto(); a.conferma(); esce("1.1.0", V2); a.controlla(); a.scarica((x) -> { }); Archivio b = apri(); uguale(b.avvia(), "1.1.0"); b.conferma(); uguale(apri().avvia(), "1.1.0"); });
        if (args.length > 0) prova("il foglio vero del gioco si legge, e ogni file si trova", () -> {
            File g = new File(args[0], "gioco"); String f = Files.readString(new File(args[0], "gioco.json").toPath()); Archivio a = new Archivio((n) -> new FileInputStream(new File(g, n)), f, new File(dove, "dati"), 1, indirizzo, 500); a.avvia();
            JSONObject file = new JSONObject(f).getJSONObject("file"); for (String n : file.keySet()) try (InputStream i = a.trova(n)) { uguale(Archivio.impronta(i.readAllBytes()), file.getJSONObject(n).getString("sha")); }
        });
        System.out.println(rotte == 0 ? fatte + " prove, TUTTO BENE" : rotte + " NON VANNO"); System.exit(rotte == 0 ? 0 : 1);
    }
}
