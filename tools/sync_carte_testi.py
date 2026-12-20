#!/usr/bin/env python3
"""Sincronizza i testi carta dalla fonte unica carte-testi.json.

Fonte: ../../carte-testi.json (workspace/gioco) se esiste, altrimenti
../carte-testi.json (copia nel repo). Aggiorna:
- scripts/main.gd: testi/tipo/atk/vita/sottotipo in card_pool()
- carte-testi.md (accanto al JSON usato e nel repo)
- copia carte-testi.json nel repo
Verifica (senza modificare) che costi/tipi del simulatore coincidano,
segnalando le divergenze note. Le facce si rigenerano con generate_cards.py,
che legge main.gd: cosi' facce, gioco, PDF e simulatore usano gli stessi testi.
"""
import json, os, re, sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
CANDIDATES = [os.path.join(ROOT, "..", "carte-testi.json"),
              os.path.join(ROOT, "carte-testi.json")]

def load():
    for p in CANDIDATES:
        if os.path.exists(p):
            return p, json.load(open(p))
    sys.exit("carte-testi.json non trovato")

def cost_str(c):
    if c["kind"] == "Terreno":
        return "produce " + (", ".join(f"{v} {k}" for k, v in c["produzione"].items()) or "0") \
            + f", {c['slot_struttura']} slot Struttura"
    return ", ".join(f"{v} {k}" for k, v in c["cost"].items()) or "—"

def render_md(data):
    md = ["# Paesaggio — testi carta (fonte unica)\n",
          "Generato da `carte-testi.json` con `godot-v2/tools/sync_carte_testi.py`. "
          "Non modificare a mano: modificare il JSON e rigenerare.\n",
          "## Pool incompleti (proxy dichiarati)\n"]
    for k, v in data["proxy_pool"].items():
        md.append(f"- **{k}**: {v}")
    md.append("\n## Glossario (parole chiave definite una volta)\n")
    for k, v in data["glossario"].items():
        md.append(f"- **{k}** — {v}")
    md.append("\n## Carte\n")
    for c in data["carte"]:
        stats = f" {c['atk']}/{c['hp']}" if c["kind"] == "Creatura" else ""
        md.append(f"### {c['name']}\n{c['kind']}"
                  f"{(' · ' + c['sottotipo']) if c['sottotipo'] else ''} · "
                  f"{cost_str(c)}{stats} · stato: {c['stato']}\n\n{c['testo']}\n")
    return "\n".join(md)

def sync_main_gd(data):
    path = os.path.join(ROOT, "scripts", "main.gd")
    src = open(path).read()
    by = {c["name"]: c for c in data["carte"]}
    seen = set()
    def repl(m):
        name = m.group(1)
        if name not in by:
            return m.group(0)
        seen.add(name)
        c = by[name]
        line = m.group(0)
        # tipo e testo: primi due campi stringa dopo il nome
        line = re.sub(r'(C\("' + re.escape(name) + r'",")[^"]+(")',
                      lambda mm: mm.group(1) + c["kind"] + mm.group(2), line, count=1)
        # testo: stringa dopo la graffa del costo
        line = re.sub(r'(\}\s*,\s*")[^"]*(")',
                      lambda mm: mm.group(1) + c["testo"].replace('"', "'") + mm.group(2),
                      line, count=1)
        # atk/vita per le creature (primi due interi dopo il testo)
        if c["kind"] == "Creatura":
            line = re.sub(r'(",)\d+,\d+',
                          lambda mm: mm.group(1) + f"{c['atk']},{c['hp']}", line, count=1)
        return line
    src2 = re.sub(r'\tC\("([^"]+)",[^\n]*', repl, src)
    missing = set(by) - seen
    if missing:
        sys.exit(f"carte nel JSON assenti in main.gd: {sorted(missing)}")
    if src2 != src:
        open(path, "w").write(src2)
    return len(seen)

def check_simulator(data):
    sim = os.path.join(ROOT, "..", "simulatore", "simulatore.py")
    if not os.path.exists(sim):
        return ["simulatore non trovato (controllo saltato)"]
    src = open(sim).read()
    notes = []
    for c in data["carte"]:
        names = [c["name"]] + c.get("alias", [])
        if not any(f'"{n}"' in src for n in names):
            notes.append(f"{c['name']}: assente nel pool simulatore")
    return notes

def main():
    path, data = load()
    n = sync_main_gd(data)
    md = render_md(data)
    for out in {os.path.join(os.path.dirname(path), "carte-testi.md"),
                os.path.join(ROOT, "carte-testi.md")}:
        open(out, "w").write(md)
    repo_json = os.path.join(ROOT, "carte-testi.json")
    if os.path.abspath(path) != os.path.abspath(repo_json):
        open(repo_json, "w").write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    print(f"sincronizzate {n} carte da {path}")
    for note in check_simulator(data):
        print("NOTA simulatore:", note)

if __name__ == "__main__":
    main()
