"""Numeri e curve del sito, presi dai risultati della v4. Nel sito nessun numero si scrive a mano.

    python -B sito/scripts/esporta_dati.py

Legge v4/risultati, v4/riferimento e i segnali UNSW (dati/unsw/estratti). Usa il codice della v4 solo in lettura:
con -B Python non scrive nulla dentro v4, cosi' l'impronta del codice dell'esame resta valida.
Circa 3 minuti con 5 processi a bassa priorita'.

Uscite:
  sito/src/data/summary.json     numeri chiave e provenienza (sha256 dei file letti, impronta del codice, commit)
  sito/public/data/life.json     vita dei tre cuscinetti: stime, microscopio, esame, v3.2
  sito/public/data/dips.json     il calo di ogni registrazione, come lo misura la v4
  sito/public/data/film.json     inseguimento del ritmo, buca vera, prove simulate
  sito/public/data/physics.json  cali calcolati dal modello rapido, per il cursore della fisica
"""
import hashlib
import json
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True

QUI = Path(__file__).resolve().parent
SITO = QUI.parent
RADICE = SITO.parent
V4 = RADICE / "v4"
V32 = RADICE / "ML/v3/risultati/principale_test"
sys.path[:0] = [str(V4 / "ml"), str(V4 / "fisica"), str(V4 / "misure")]

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from calo import ALTEZZE, giri_al_secondo, impronta_del_difetto, solo_ritmo, spostamento_um  # noqa: E402
from cuscinetto import (  # noqa: E402
    CARICHI, D_PRIMITIVO, D_SFERA, GOLA_ESTERNA, PASSO_SFERE_MM, QUOTA_GABBIA, R_PISTA, SFERE, Macchina, bpfo,
)
from esame_finale import MASSIMO_ERRORE, impronta_del_codice  # noqa: E402
from inseguimento import ACCANTO_MM, BASE, CAMPIONI_PER_GIRO, PUNTI, misura  # noqa: E402
from misure_banco import leggi, registrazioni  # noqa: E402
from modello_rapido import IMPRONTA_MM, Difetto, impronta, larghezza_da_lunghezza  # noqa: E402
from prove_simulate import LIMITI  # noqa: E402
from stimatore import SOGLIA_ALLARME  # noqa: E402
from tabella_contatto import bassa_priorita  # noqa: E402

RISULTATI = V4 / "risultati"
RIFERIMENTO = V4 / "riferimento"
USCITA_PICCOLA = SITO / "src/data"
USCITA_GRANDE = SITO / "public/data"

# Misure standard del 6205 (catalogo, ISO 15): non sono nel codice della v4 perche' il calcolo non le usa
ANELLI_MM = {"foro": 25.0, "esterno": 52.0, "larghezza": 15.0}
PUNTI_SITO = 128                    # punti del calo nel sito, su un passo fra due sfere
ESEMPIO_RITMO = (2, 1056094)        # cuscinetto e giri: difetto da 1,1 mm, il motore e' piu' forte del difetto
ESEMPIO_DUE_NUMERI = (1, 294611)    # difetto da 4,9 mm
PASSAGGI_MOSTRATI = 48
PASSI_GREZZI = 8                    # passaggi di segnale grezzo mostrati
LUNGHEZZE_FISICA = np.round(np.arange(0.5, 9.51, 0.25), 2)
BORDI_FISICA = (LIMITI["bordo"][0], sum(LIMITI["bordo"]) / 2, LIMITI["bordo"][1])
MASSIMO_FILE = 5 * 1024 * 1024
letti = {}


def leggi_testo(file):
    letti[file] = hashlib.sha256(file.read_bytes()).hexdigest()
    return file.read_text(encoding="utf-8")


def leggi_csv(file):
    letti[file] = hashlib.sha256(file.read_bytes()).hexdigest()
    return pd.read_csv(file)


def leggi_json(file):
    return json.loads(leggi_testo(file))


def tondo(valore, cifre=3):
    """Numeri pronti per il JSON: arrotondati, senza tipi numpy."""
    if isinstance(valore, dict):
        return {chiave: tondo(dentro, cifre) for chiave, dentro in valore.items()}
    if isinstance(valore, (list, tuple, np.ndarray)):
        return [tondo(dentro, cifre) for dentro in valore]
    if isinstance(valore, (bool, np.bool_)):
        return bool(valore)
    if isinstance(valore, (int, np.integer)):
        return int(valore)
    if isinstance(valore, (float, np.floating)):
        return None if not np.isfinite(valore) else round(float(valore), cifre)
    return valore


def frazione(testo):
    """'17/17' -> [17, 17]"""
    sopra, sotto = testo.split("/")
    return [int(sopra), int(sotto)]


def lati_del_calo(forma, quota=ALTEZZE[0]):
    """Come inseguimento.misura, ma dice anche dove il calo taglia la quota: serve a disegnare le quote."""
    cima = int(np.argmax(forma))
    vicino = int(ACCANTO_MM / PASSO_SFERE_MM * PUNTI)
    meta = 0.5 * (forma[cima] + np.percentile(forma, BASE))
    distanze, basi = [], []
    for verso in (-1, 1):
        lato = forma[(cima + verso * np.arange(PUNTI)) % PUNTI]
        inizio = int(np.argmax(lato < meta)) or PUNTI // 2
        base = lato[inizio: inizio + vicino].min()
        soglia = base + quota * (forma[cima] - base)
        sotto = int(np.argmax(lato < soglia)) or PUNTI // 2
        distanze.append(sotto - 1 + (lato[sotto - 1] - soglia) / (lato[sotto - 1] - lato[sotto]))
        basi.append(base)
    centro = (cima / PUNTI - 0.5) * PASSO_SFERE_MM
    return {
        "peak": forma[cima],
        "bases": basi,
        "left": centro - distanze[0] / PUNTI * PASSO_SFERE_MM,
        "right": centro + distanze[1] / PUNTI * PASSO_SFERE_MM,
    }


def riduci(forma):
    """256 punti -> 128, tenendo la cima (al punto 128) fra quelli tenuti."""
    return np.asarray(forma)[:: PUNTI // PUNTI_SITO]


def descrivi_calo(forma):
    larghezze, profondita = misura(forma, PASSO_SFERE_MM, ALTEZZE)
    lati = lati_del_calo(forma)
    return {
        "shape": tondo(riduci(forma), 2),
        "width20": tondo(larghezze[0], 4),
        "width50": tondo(larghezze[2], 4),
        "depth": tondo(profondita, 3),
        "peak": tondo(lati["peak"], 3),
        "bases": tondo(lati["bases"], 3),
        "left": tondo(lati["left"], 4),
        "right": tondo(lati["right"], 4),
    }


def traccia_registrazione(file):
    """Impronta del difetto di una registrazione, con gli stessi passaggi di misure_banco.misura_registrazione."""
    fs, accelerazione, impulsi = leggi(file, esame=True)
    giri_s = giri_al_secondo(impulsi, fs)
    passaggi = bpfo(giri_s)
    spostamento = spostamento_um(accelerazione, fs, 0.5 * passaggi, 20 * passaggi)
    return impronta_del_difetto(spostamento, fs, impulsi), giri_s


def calo_della_registrazione(voce):
    chiave, file = voce
    traccia, giri_s = traccia_registrazione(file)
    return chiave, {**descrivi_calo(traccia.forma), "rps": tondo(giri_s, 4), "passes": int(traccia.fase.size)}


def tutti_i_cali(voci):
    with ProcessPoolExecutor(max_workers=5, initializer=bassa_priorita) as gruppo:
        return dict(gruppo.map(calo_della_registrazione, voci, chunksize=4))


def file_esame(test, nome):
    return RADICE / f"dati/unsw/estratti/Test {test}/Multiple speeds" / nome


def controlla(condizione, messaggio):
    if not condizione:
        raise SystemExit(f"Controllo fallito: {messaggio}")


def ritmo():
    """Il segnale vero di un difetto piccolo, i passaggi uno per uno e la loro media."""
    test, giri = ESEMPIO_RITMO
    traccia, giri_s = traccia_registrazione(dict(registrazioni(test))[giri])
    dentro = np.arange(PUNTI) / PUNTI
    punti = (traccia.fase[:, None] + dentro) / traccia.ritmo * CAMPIONI_PER_GIRO
    indici = np.arange(traccia.angolare.size)
    blocchi = np.interp(punti.ravel(), indici, traccia.angolare).reshape(traccia.fase.size, PUNTI)
    spinta = PUNTI // 2 - int(np.argmax(traccia.grezza))
    media = blocchi.mean(axis=0)
    allineati = np.roll(blocchi - media.mean(), spinta, axis=1)
    controlla(np.allclose(allineati.mean(axis=0), traccia.forma, atol=1e-9), "i passaggi non rifanno la media")
    scelti = np.linspace(0, traccia.fase.size - 1, PASSAGGI_MOSTRATI).round().astype(int)
    # Segnale grezzo: qualche passaggio di fila, con il difetto a meta' di ogni passo (dal secondo, mai prima dell'inizio)
    inizio = traccia.fase[1] - spinta / PUNTI
    passo = np.arange(0, PASSI_GREZZI, 1 / 64)
    grezzo = np.interp((inizio + passo) / traccia.ritmo * CAMPIONI_PER_GIRO, indici, traccia.angolare)
    rumore = float((allineati - traccia.forma).std())
    return {
        "bearing": test,
        "revs": giri,
        "rps": tondo(giri_s, 3),
        "ballPassHz": tondo(bpfo(giri_s), 3),
        "passes": int(traccia.fase.size),
        "raw": tondo(grezzo - grezzo.mean(), 2),
        "rawStep": 1 / 64,
        "single": [tondo(riduci(allineati[indice]), 2) for indice in scelti],
        "mean": tondo(riduci(traccia.forma), 3),
        "noise": tondo(rumore, 3),
        "meanPeakToPeak": tondo(float(np.ptp(traccia.forma)), 3),
    }


def fisica():
    """Calo calcolato dal modello rapido per lunghezze e bordi diversi, con il resto a meta' del suo intervallo."""
    mezzo = {nome: sum(intervallo) / 2 for nome, intervallo in LIMITI.items()}
    posizione = (np.arange(PUNTI) / PUNTI - 0.5) * PASSO_SFERE_MM
    macchine = {}
    for nome, test in (("10.5", 1), ("7", 2)):
        macchina = Macchina(
            carico=CARICHI[test] * mezzo["scarto_carico"],
            k_carico=mezzo["k_carico"],
            k_sostegni=mezzo["k_sostegni"],
            k_montaggio=mezzo["k_montaggio"],
        )
        curve = []
        for lunghezza in LUNGHEZZE_FISICA:
            per_bordo = []
            for bordo in BORDI_FISICA:
                difetto = Difetto(
                    lunghezza=float(lunghezza),
                    larghezza=larghezza_da_lunghezza(lunghezza, macchina.carico, mezzo["rapporto"], mezzo["tetto"]),
                    profondita=mezzo["profondita"],
                    estremita=mezzo["estremita"],
                    tratti_bassi=(
                        (mezzo["tratto_basso"], mezzo["fondo_basso"]),
                        (mezzo["tratto_basso"] * mezzo["secondo_lato"], mezzo["fondo_basso"]),
                    ),
                    bordo=bordo,
                )
                spinta = impronta(macchina, difetto, posizione)
                per_bordo.append({**descrivi_calo(solo_ritmo(spinta)), "push": tondo(riduci(spinta), 3)})
            curve.append(per_bordo)
        macchine[nome] = {"bearings": [t for t in CARICHI if CARICHI[t] == CARICHI[test]], "curves": curve}
    return {
        "lengths": tondo(LUNGHEZZE_FISICA, 2),
        "edges": tondo(BORDI_FISICA, 3),
        "fixed": tondo({nome: valore for nome, valore in mezzo.items() if nome not in ("lunghezza", "bordo")}, 4),
        "machines": macchine,
    }


def voto_da_righe(righe):
    """Stesso conto di addestra_e_verifica.voto, rifatto qui per controllare i JSON della v4."""
    grandi = righe[righe.L_mm >= 2]
    errori = (grandi.stima_mm - grandi.L_mm).abs()
    vero, dato = righe.L_mm > SOGLIA_ALLARME, righe.stima_mm > SOGLIA_ALLARME
    return {
        "n": int(len(grandi)),
        "mae": float(errori.mean()),
        "median": float(errori.median()),
        "max": float(errori.max()),
        "bias": float((grandi.stima_mm - grandi.L_mm).mean()),
        "alarms": [int((vero & dato).sum()), int(vero.sum())],
        "false": [int((~vero & dato).sum()), int((~vero).sum())],
        "inMargin": [int((errori <= grandi.margine_mm).sum()), int(len(grandi))],
    }


def fasce(righe):
    tagli = ((2.0, SOGLIA_ALLARME), (SOGLIA_ALLARME, 6.0), (6.0, np.inf))
    uscita = []
    for basso, alto in tagli:
        gruppo = righe[(righe.L_mm >= basso) & (righe.L_mm < alto)]
        errore = gruppo.stima_mm - gruppo.L_mm
        uscita.append({"from": basso, "to": None if np.isinf(alto) else alto, "n": int(len(gruppo)),
                       "mae": float(errore.abs().mean()), "bias": float(errore.mean())})
    return uscita


def commit_attuale():
    try:
        uscita = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RADICE, capture_output=True, text=True, check=True)
        sporchi = subprocess.run(["git", "status", "--porcelain", "--", "v4"], cwd=RADICE, capture_output=True,
                                 text=True, check=True)
        return uscita.stdout.strip(), sporchi.stdout.strip() == ""
    except (OSError, subprocess.CalledProcessError):
        return None, None


def cronologia(criteri, esame):
    regole = re.search(r"Scritte il (\d+/\d+/\d+) alle (\d+:\d+)", criteri)
    esito = re.search(r"\*\*(\d+:\d+)\*\* Esito", criteri)
    controlla(regole and esito, "date dell'esame non trovate in CRITERI.md")
    giorno, mese, anno = regole.group(1).split("/")
    giorno_esame = esame["aperto_il"][:10]
    return [
        {"key": "rules", "at": f"{anno}-{mese}-{giorno}T{regole.group(2)}"},
        {"key": "firstOpen", "at": esame["tentativo_guasto"]["aperto_il"][:16]},
        {"key": "resume", "at": esame["aperto_il"][:16]},
        {"key": "result", "at": f"{giorno_esame}T{int(esito.group(1).split(':')[0]):02d}:{esito.group(1).split(':')[1]}"},
    ]


def principale():
    bassa_priorita()
    USCITA_PICCOLA.mkdir(parents=True, exist_ok=True)
    USCITA_GRANDE.mkdir(parents=True, exist_ok=True)

    # --- tabelle della v4 ---
    riassunto = leggi_json(RISULTATI / "riassunto.json")
    esame = leggi_json(RISULTATI / "esame_finale.json")
    collaudo = leggi_json(RISULTATI / "collaudo_esame.json")
    replica = leggi_json(RISULTATI / "replica_esame.json")
    stime = leggi_csv(RISULTATI / "stima_nel_tempo.csv")
    verifica = leggi_csv(RISULTATI / "verifica_unsw.csv")
    esito = leggi_csv(RISULTATI / "esame_finale.csv")
    prove = leggi_csv(RISULTATI / "prove_simulate.csv")
    limite = leggi_csv(RISULTATI / "limite.csv")
    robustezza = leggi_csv(RISULTATI / "robustezza.csv")
    versioni = leggi_csv(RISULTATI / "versioni_provate.csv")
    tempi = leggi_csv(RISULTATI / "tempi_allarme.csv")
    bordi = leggi_csv(RISULTATI / "bordo_dalle_foto.csv")
    simscape = leggi_csv(RISULTATI / "confronto_simscape.csv")
    buca_vera = leggi_csv(RISULTATI / "buca_vera.csv").set_index("caso")
    righello = leggi_csv(RIFERIMENTO / "dimensioni_corrette.csv")
    due_tesi = leggi_csv(RIFERIMENTO / "due_tesi.csv")
    profilo = leggi_csv(RIFERIMENTO / "profilo_cuscinetto1.csv")
    vecchia = leggi_csv(V32 / "unsw_per_registrazione.csv")
    metriche_v32 = leggi_json(V32 / "metriche.json")
    criteri = leggi_testo(V4 / "CRITERI.md")

    # --- controlli: i numeri ricalcolati dalle righe devono coincidere con i JSON della v4 ---
    sei = voto_da_righe(verifica)
    ufficiale = riassunto["unsw_6hz_gia_visti"]
    controlla(round(sei["mae"], 3) == ufficiale["errore_medio_mm"], "errore medio a 6 Hz")
    controlla(round(sei["max"], 3) == ufficiale["errore_massimo_mm"], "errore massimo a 6 Hz")
    controlla(sei["alarms"] == frazione(ufficiale["allarmi_visti"]), "allarmi a 6 Hz")
    controlla(sei["false"] == frazione(ufficiale["falsi_allarmi"]), "falsi allarmi a 6 Hz")
    votate = esito[esito.ruolo == "voto"]
    finale = voto_da_righe(votate)
    controlla(round(finale["mae"], 3) == esame["errore_medio_mm"] == esame["tutte"]["errore_medio_mm"], "voto dell'esame")
    controlla(len(votate) == esame["registrazioni_con_voto"] == esame["registrazioni_attese"], "registrazioni con voto")
    controlla(finale["alarms"] == frazione(esame["tutte"]["allarmi_visti"]), "allarmi dell'esame")
    controlla(finale["false"] == frazione(esame["tutte"]["falsi_allarmi"]), "falsi allarmi dell'esame")
    controlla(esame["passato"] is (finale["mae"] <= MASSIMO_ERRORE) and not esame["passato"], "esito dell'esame")
    controlla(replica["tabelle_uguali"] and replica["voto_uguale"] and replica["differenza_massima_mm"] == 0.0,
              "replica dell'esame")
    codice_oggi = impronta_del_codice()
    controlla(codice_oggi == replica["codice"], f"codice della v4 cambiato dopo la replica: {codice_oggi}")

    unite = verifica.merge(vecchia[["test", "giri", "L_rete"]], left_on=["test", "giri_reali"],
                           right_on=["test", "giri"], validate="one_to_one")
    controlla(len(unite) == len(verifica), "v3.2: manca una registrazione")
    v32_giusto = voto_da_righe(unite.assign(stima_mm=unite.L_rete, margine_mm=np.inf))
    unsw_v32 = metriche_v32["unsw"]
    v32_ufficiale = {
        "mae": unsw_v32["MAE_mm_L_rete_sopra_2mm"],
        "n": sum(per_test["n_sopra_2mm"] for per_test in unsw_v32["per_test_sopra_2mm"].values()),
        "alarms": unsw_v32["allarme_3.5mm"]["segnalati_su_veri"],
        "false": unsw_v32["allarme_3.5mm"]["falsi_su_sotto_soglia"],
    }

    # Esame: sotto e sopra la soglia, e quanto cambia l'errore dello stesso difetto fra le tre velocita'
    sotto = votate[votate.L_mm < SOGLIA_ALLARME]
    sopra = votate[votate.L_mm >= SOGLIA_ALLARME]
    per_momento = votate.groupby(["test", "momento"]).errore_mm
    escursione = (per_momento.max() - per_momento.min()).mean()
    controlla(per_momento.ngroups * 3 == len(votate), "17 momenti a tre velocita'")

    # Ripetibilita' e due tesi
    riga_rip = limite[limite.che_cosa.str.contains("da una registrazione")].iloc[0]
    differenza_tesi = (due_tesi.zhang_mm - due_tesi.zhuang_mm).abs()

    # Quanto si sposta il supporto: dai difetti da 1 mm in su, nelle registrazioni con la misura al microscopio
    con_misura = verifica.merge(stime, left_on=["test", "giri_reali"], right_on=["test", "giri"])
    spostamenti = con_misura[con_misura.L_mm >= 1].profondita_um
    calcoli_buca = buca_vera[buca_vera.index.str.startswith("calcolo")]

    # --- vita dei cuscinetti ---
    vita = {}
    for test in (1, 2, 3):
        serie = stime[stime.test == test].sort_values("giri")
        liscia = serie.stima_mm.rolling(3, min_periods=1).median()
        storia_v32 = vecchia[vecchia.test == test].sort_values("giri")
        misure = righello[righello.test == test].sort_values("giri_reali")
        allarme = tempi[tempi.test == test].iloc[0]
        prima = serie.giri[liscia > SOGLIA_ALLARME].iloc[0]
        controlla(int(prima) == int(allarme.allarme_giri), f"allarme del cuscinetto {test}")
        righe_esame = esito[esito.test == test].sort_values(["momento", "velocita"])
        vita[test] = {
            "loadKN": CARICHI[test] / 1e3,
            "six": [
                [int(r.giri), tondo(r.stima_mm, 3), tondo(r.margine_mm, 3), tondo(r.larghezza_20_mm, 3),
                 tondo(r.profondita_um, 2), tondo(r.giri_s, 3), tondo(s, 3)]
                for r, s in zip(serie.itertuples(), liscia)
            ],
            "sixColumns": ["revs", "estimate", "margin", "width20", "depth", "rps", "smoothed"],
            "v32": [[int(r.giri), tondo(r.L_rete, 3)] for r in storia_v32.itertuples()],
            "microscope": [[int(r.giri_reali), tondo(r.L_mm, 2), r.fermo] for r in misure.itertuples()],
            "alarm": {"trueCross": int(allarme.soglia_vera_giri), "raised": int(allarme.allarme_giri),
                      "delay": int(allarme.ritardo_giri)},
            "exam": [
                {"moment": int(r.momento), "speed": int(r.velocita), "file": r.file, "trueL": tondo(r.L_mm, 3),
                 "fromStop": int(r.dal_fermo), "role": r.ruolo, "rps": tondo(r.giri_s, 3),
                 "width20": tondo(r.larghezza_20_mm, 3), "depth": tondo(r.profondita_um, 2),
                 "estimate": tondo(r.stima_mm, 3), "margin": tondo(r.margine_mm, 3),
                 "error": tondo(r.errore_mm, 3)}
                for r in righe_esame.itertuples()
            ],
        }
    verifica_righe = [
        {"bearing": int(r.test), "revs": int(r.giri_reali), "trueL": tondo(r.L_mm, 2), "estimate": tondo(r.stima_mm, 3),
         "margin": tondo(r.margine_mm, 3), "v32": tondo(r.L_rete, 3)}
        for r in unite.itertuples()
    ]

    # --- il calo di ogni registrazione ---
    voci = [(f"6-{test}-{giri}", file) for test in (1, 2, 3) for giri, file in registrazioni(test)]
    voci += [(f"x-{r.test}-{r.file[4:13].lstrip('0')}-{r.velocita}", file_esame(r.test, r.file)) for r in esito.itertuples()]
    print(f"Calo di {len(voci)} registrazioni, 5 processi a bassa priorita'...", flush=True)
    cali = tutti_i_cali(voci)
    for r in stime.itertuples():
        calo = cali[f"6-{r.test}-{r.giri}"]
        controlla(abs(calo["width20"] - r.larghezza_20_mm) <= 1e-4 * max(1, r.larghezza_20_mm),
                  f"larghezza diversa da stima_nel_tempo.csv: cuscinetto {r.test}, {r.giri} giri")
        controlla(abs(calo["depth"] - r.profondita_um) <= 2e-3 * max(1, r.profondita_um),
                  f"profondita' diversa da stima_nel_tempo.csv: cuscinetto {r.test}, {r.giri} giri")
        controlla(abs(calo["right"] - calo["left"] - calo["width20"]) < 1e-3, "quote del calo")
    for r in esito.itertuples():
        calo = cali[f"x-{r.test}-{r.file[4:13].lstrip('0')}-{r.velocita}"]
        controlla(abs(calo["width20"] - r.larghezza_20_mm) <= 6e-4 * max(1, r.larghezza_20_mm),
                  f"larghezza diversa da esame_finale.csv: {r.file}")

    # --- film ---
    nuvola = prove.sort_values("seme")
    dati_fisica = fisica()
    medio = 1                       # indice del bordo a meta' del suo intervallo
    macchina_film = dati_fisica["machines"]["10.5"]["curves"]
    film = {
        "rhythm": ritmo(),
        "twoNumbers": {"bearing": ESEMPIO_DUE_NUMERI[0], "revs": ESEMPIO_DUE_NUMERI[1],
                       "key": f"6-{ESEMPIO_DUE_NUMERI[0]}-{ESEMPIO_DUE_NUMERI[1]}",
                       "dip": cali[f"6-{ESEMPIO_DUE_NUMERI[0]}-{ESEMPIO_DUE_NUMERI[1]}"]},
        "physics": {
            "lengths": dati_fisica["lengths"],
            "shapes": [curve[medio]["shape"] for curve in macchina_film],
            "pushes": [curve[medio]["push"] for curve in macchina_film],
            "width20": [curve[medio]["width20"] for curve in macchina_film],
            "depth": [curve[medio]["depth"] for curve in macchina_film],
            "width20Edges": [[curve[0]["width20"], curve[-1]["width20"]] for curve in macchina_film],
        },
        "realPit": {
            "x": tondo(profilo.x_mm.to_numpy()[::2], 3),
            "authors": tondo(profilo.autori_um.to_numpy()[::2], 1),
            "trueRadius": tondo(profilo.raggio_vero_um.to_numpy()[::2], 1),
            "lengthMm": tondo(float(righello[righello.test == 1].L_mm.max()), 2),
        },
        "cloud": {
            "columns": ["L", "width20", "depth", "bearing"],
            "rows": [[tondo(r.L_mm, 3), tondo(r.larghezza_20_mm, 3), tondo(r.profondita_um, 2), int(r.test)]
                     for r in nuvola.itertuples()],
        },
    }

    # --- il banco: campionamento letto da un file vero, rigidezze dal modello della v4 ---
    fs_banco = float(leggi(voci[0][1])[0])
    campi = Macchina.__dataclass_fields__
    passaggi_6 = [cali[chiave]["passes"] for chiave, _ in voci if chiave.startswith("6-")]
    giri_6 = [cali[chiave]["rps"] for chiave, _ in voci if chiave.startswith("6-")]
    velocita_esame = sorted({int(v) for v in esito.velocita.unique()})
    controlla(fs_banco > 1000, "frequenza di campionamento del banco non letta")

    # --- riepilogo ---
    commit, v4_pulita = commit_attuale()
    passo_sfere = PASSO_SFERE_MM
    summary = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "bearing": {
            "name": "6205",
            "boreMm": ANELLI_MM["foro"], "outerMm": ANELLI_MM["esterno"], "widthMm": ANELLI_MM["larghezza"],
            "balls": SFERE, "ballMm": 1e3 * D_SFERA, "pitchDiameterMm": 1e3 * D_PRIMITIVO,
            "outerRaceRadiusMm": 1e3 * R_PISTA, "grooveRatio": GOLA_ESTERNA, "ballSpacingMm": passo_sfere,
            "cageRatio": QUOTA_GABBIA, "ballPassPerRev": SFERE * QUOTA_GABBIA,
            "loadsKN": {str(t): CARICHI[t] / 1e3 for t in CARICHI},
        },
        "rules": {"alarmMm": SOGLIA_ALLARME, "examPassMm": MASSIMO_ERRORE, "minGradedMm": 2.0},
        "counts": {
            "recordings6": int(len(stime)), "simulated": int(len(prove)), "examFiles": int(len(esito)),
            "examGraded": int(len(votate)), "examMoments": int(per_momento.ngroups),
            "microscope": int(len(verifica)), "microscopeFrom2": sei["n"],
            "below2": int((verifica.L_mm < 2).sum()), "trainPerMachine": int(len(prove) // 3),
            "robustnessScenarios": int(len(robustezza)),
        },
        "internal": {"n": riassunto["prova_interna"]["prove_da_2_mm"],
                     "mae": riassunto["prova_interna"]["errore_medio_mm"],
                     "max": riassunto["prova_interna"]["errore_massimo_mm"]},
        "six": {
            **sei,
            "below2": ufficiale["errore_sotto_2_mm"],
            "perBearing": ufficiale["errore_per_cuscinetto_mm"],
            "within05": int(((verifica.stima_mm - verifica.L_mm).abs()[verifica.L_mm >= 2] <= 0.5).sum()),
            "bands": fasce(verifica),
            "alarmDelays": {str(int(r.test)): int(r.ritardo_giri) for r in tempi.itertuples()},
        },
        "exam": {
            **finale,
            "passed": esame["passato"],
            "complete": esame["campione_completo"],
            "perSpeed": {
                velocita: {"mae": dati["errore_medio_mm"], "max": dati["errore_massimo_mm"],
                           "alarms": frazione(dati["allarmi_visti"]), "false": frazione(dati["falsi_allarmi"]),
                           "inMargin": frazione(dati["dentro_il_margine"]), "bias": dati["scostamento_fisso_mm"]}
                for velocita, dati in esame["per_velocita"].items()
            },
            "perBearing": esame["tutte"]["errore_per_cuscinetto_mm"],
            "below35": float((sotto.stima_mm - sotto.L_mm).abs().mean()),
            "below35Bias": float((sotto.stima_mm - sotto.L_mm).mean()),
            "from35": float((sopra.stima_mm - sopra.L_mm).abs().mean()),
            "sameDefectSpread": float(escursione),
            "bands": fasce(votate),
            "codeAtExam": esame["codice"],
            "timeline": cronologia(criteri, esame),
            "dryRun": {"mae": collaudo["errore_medio_mm"], "max": collaudo["tutte"]["errore_massimo_mm"]},
        },
        "v32": {"official": v32_ufficiale, "rightRuler": {k: v32_giusto[k] for k in ("n", "mae", "max", "alarms", "false")}},
        "limit": {
            "allUncertain": float(limite.mm.iloc[0]), "machineKnown": float(limite.mm.iloc[1]),
            "shapeKnown": float(limite.mm.iloc[2]), "edgeKnown": float(limite.mm.iloc[3]),
            "repeatability": float(riga_rip.mm), "rulers": float(limite.mm.iloc[5]),
            "fixedCorrection": float(limite.mm.iloc[6]),
        },
        "rulers": {"n": int(len(due_tesi)), "mean": float(differenza_tesi.mean()), "max": float(differenza_tesi.max())},
        "edge": {"min": LIMITI["bordo"][0], "max": LIMITI["bordo"][1], "photos": int(len(bordi))},
        "robustness": {
            "min": float(robustezza.errore_medio_mm.min()),
            "maxWithoutEdgeAtMax": float(robustezza.errore_medio_mm.drop(index=robustezza.errore_medio_mm.idxmax()).max()),
            "edgeAtMax": float(robustezza.errore_medio_mm.max()),
            "rows": [{"scenario": r.scenario, "mae": tondo(r.errore_medio_mm, 3), "max": tondo(r.errore_massimo_mm, 3)}
                     for r in robustezza.itertuples()],
        },
        "versions": [{"name": r.versione, "mae": tondo(r.errore_medio_mm, 3), "max": tondo(r.errore_massimo_mm, 3),
                      "fixedBefore": r.fissata_prima_del_lancio == "si"} for r in versioni.itertuples()],
        "simscape": {
            "widthDiffMax": float((simscape.larghezza_20_mm_simscape - simscape.larghezza_20_mm_rapido).abs().max()),
        },
        "realPit": {
            "lengthMm": float(righello[righello.test == 1].L_mm.max()),
            "accelerometer": float(buca_vera.loc["accelerometro", "larghezza_20_mm"]),
            "loadCell": float(buca_vera.loc["cella di carico", "larghezza_20_mm"]),
            "calcMin": float(calcoli_buca.larghezza_20_mm.min()),
            "calcMax": float(calcoli_buca.larghezza_20_mm.max()),
        },
        "contactPatchMm": IMPRONTA_MM,
        "rig": {
            "fsHz": fs_banco,
            "kLoad": float(campi["k_carico"].default),
            "kSupports": float(campi["k_sostegni"].default),
            "kMount": float(campi["k_montaggio"].default),
            "passesMedian6": float(np.median(passaggi_6)),
            "rpsMedian6": float(np.median(giri_6)),
            "examSpeeds": velocita_esame,
        },
        "dipDepthUm": {"min": float(spostamenti.min()), "max": float(spostamenti.max())},
        "examples": {
            "rhythm": {"bearing": ESEMPIO_RITMO[0], "revs": ESEMPIO_RITMO[1],
                       "trueL": float(righello[(righello.test == ESEMPIO_RITMO[0]) & (righello.giri_reali == ESEMPIO_RITMO[1])].L_mm.iloc[0]),
                       "passes": film["rhythm"]["passes"]},
            "twoNumbers": {"bearing": ESEMPIO_DUE_NUMERI[0], "revs": ESEMPIO_DUE_NUMERI[1],
                           "trueL": float(righello[(righello.test == ESEMPIO_DUE_NUMERI[0]) & (righello.giri_reali == ESEMPIO_DUE_NUMERI[1])].L_mm.iloc[0]),
                           **{k: cali[film["twoNumbers"]["key"]][k] for k in ("width20", "depth")}},
        },
        "source": {
            "commit": commit,
            "v4Unchanged": v4_pulita,
            "codeNow": codice_oggi,
            "codeAtExam": esame["codice"],
            "replicaIdentical": replica["tabelle_uguali"],
            "files": {str(file.relative_to(RADICE)).replace("\\", "/"): impronta for file, impronta in sorted(letti.items())},
        },
    }

    uscite = {
        USCITA_PICCOLA / "summary.json": tondo(summary, 4),
        USCITA_GRANDE / "life.json": {"bearings": vita, "verification": verifica_righe,
                                      "ballSpacingMm": tondo(passo_sfere, 4)},
        USCITA_GRANDE / "dips.json": {"points": PUNTI_SITO, "spanMm": tondo(passo_sfere, 4), "dips": cali},
        USCITA_GRANDE / "film.json": film,
        USCITA_GRANDE / "physics.json": dati_fisica,
    }
    for file, contenuto in uscite.items():
        testo = json.dumps(contenuto, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        controlla(len(testo.encode("utf-8")) < MASSIMO_FILE, f"{file.name} supera 5 MB")
        file.write_text(testo, encoding="utf-8")
        print(f"{file.relative_to(RADICE)}: {len(testo) / 1024:.0f} kB")
    print(f"Esame {finale['mae']:.3f} mm su {finale['n']}, 6 Hz {sei['mae']:.3f} mm su {sei['n']}, "
          f"v3.2 con il righello giusto {v32_giusto['mae']:.3f} mm. Codice {codice_oggi}, v4 invariata: {v4_pulita}")


if __name__ == "__main__":
    principale()
