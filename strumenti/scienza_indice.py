"""Verifiche di coerenza della v3.2 e della v4, senza dati locali."""
import csv
import json
import math
from pathlib import Path
import re
from statistics import mean, median
import sys

import verifica_v32 as v

RISULTATI_V4 = Path("v4/risultati")
SOGLIA_ESAME_V4 = 0.25


def righe(nome):
    with (v.TEST / nome).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def confronta(valore, atteso, nome):
    x = float(valore)
    v.controlla(math.isfinite(x) and math.isclose(x, atteso, abs_tol=1e-10),
                f"{nome} incoerente, atteso {atteso:.6g}")


def controlla_unsw(unsw):
    # Ricostruzione della mediana causale dal CSV, indipendente da pandas.
    gruppi = {}
    registrazioni = righe("unsw_per_registrazione.csv")
    for r in registrazioni:
        gruppi.setdefault(int(r["test"]), []).append(r)
    v.controlla(set(gruppi) == {1, 2, 3}, "Prove UNSW errate")
    for test, serie in gruppi.items():
        serie.sort(key=lambda r: int(r["giri"]))
        v.controlla(len({int(r["giri"]) for r in serie}) == len(serie),
                    f"UNSW test {test}, registrazioni duplicate")
        for i, r in enumerate(serie):
            v.controlla(0 <= float(r["frac_difetto"]) <= 1, "Frazione UNSW non valida")
            for campo in ("L_rete", "L_fisica"):
                finestra = [float(s[campo + "_grezza"]) for s in serie[max(i-4, 0):i+1]]
                v.controlla(math.isfinite(finestra[-1]), "Stima grezza non finita")
                confronta(r[campo], median(finestra), f"UNSW mediana {campo} nel test {test}")
    rilevate = sum(float(r["frac_difetto"]) >= .5 for r in registrazioni)
    v.controlla(f"{rilevate}/{len(registrazioni)}" == unsw["registrazioni_rilevate"] == "326/326",
                "Conteggio rilevamenti UNSW v3.2 incoerente")

    errori = {f"test_{t}": [] for t in gruppi}
    for misura in righe("unsw_confronto_misure.csv"):
        t = int(misura["test"])
        giri = int(misura["giri"])
        vicino = min(gruppi[t], key=lambda r: abs(int(r["giri"]) - giri))
        v.controlla(abs(int(vicino["giri"]) - giri) <= 15000, "UNSW oltre 15.000 giri")
        for campo in ("L_rete", "L_rete_grezza", "L_fisica", "frac_difetto"):
            confronta(misura[campo], float(vicino[campo]), f"UNSW abbinamento {campo} a {giri} giri")
        vera = float(misura["L_misurata"])
        if vera >= 2:
            errori[f"test_{t}"].append(float(vicino["L_rete"]) - vera)
    for nome, scarti in errori.items():
        gruppo = unsw["per_test_sopra_2mm"][nome]
        v.controlla(len(scarti) == gruppo["n_sopra_2mm"], f"Conteggio UNSW errato per {nome}")
        confronta(gruppo["MAE_mm"], mean(map(abs, scarti)), f"MAE {nome}")
        confronta(gruppo["bias_mm"], mean(scarti), f"Errore con segno {nome}")
    tutti = [x for valori in errori.values() for x in valori]
    confronta(unsw["bias_mm_L_rete_sopra_2mm"], mean(tutti), "Errore con segno UNSW")
    return mean(map(abs, tutti))


def controlla_simulato(m):
    v.controlla((m["gruppo_train"], m["gruppo_test"]) == ("principale", "test"),
                "Gruppi di addestramento e test diversi dal riferimento")
    uscita = m["uscita_D100_test_lunghezza"]
    # Il CSV del simulato contiene solo riepiloghi. Confronto con la matrice D100.
    v.controlla(uscita["confusione_righe_vere"] == [[145, 3], [11, 57]],
                "D100, matrice del test simulato diversa dal riferimento v3.2")
    confronta(uscita["accuratezza"], 202/216, "Accuratezza simulata D100")
    for chiave, attesi in [("allarme_3.5mm_test_lunghezza", ([57, 68], [3, 148])),
                           ("unsw", ([14, 17], [2, 19]))]:
        dati = m[chiave] if chiave != "unsw" else m["unsw"]["allarme_3.5mm"]
        v.controlla((dati["segnalati_su_veri"], dati["falsi_su_sotto_soglia"]) == attesi,
                    f"Conteggi D100 incoerenti in {chiave}")
    lunghezza = m["lunghezza"]
    fasce = righe("errore_per_fascia_test.csv")
    attese = {x["fascia_mm"]: x for x in lunghezza["test_per_fascia"]}
    v.controlla(len(fasce) == len({x["fascia_mm"] for x in fasce}) == len(attese) == 6,
                "Attese sei fasce distinte")
    for r in fasce:
        fascia = r["fascia_mm"]
        v.controlla(int(r["n"]) > 0, f"Fascia {fascia} vuota")
        for campo in ("n", "MAE_mm", "bias_mm", "MAE_rel"):
            confronta(r[campo], attese[fascia][campo], f"{campo} fascia {fascia}")
    n = sum(int(r["n"]) for r in fasce)
    v.controlla(n == lunghezza["n_test"], "Numero totale di prove per fascia errato")
    for campo in ("MAE_mm", "bias_mm"):
        media = sum(float(r[campo]) * int(r["n"]) for r in fasce) / n
        confronta(lunghezza["test_" + campo], media, f"Media ponderata {campo}")


def controlla_d100(p, riga):
    """Controlla i due campioni separatamente, senza confondere i sottogruppi."""
    rapporti = re.findall(r"\b(\d+)\s*(?:/|su)\s*(\d+)\b", riga)
    if ("uscita corretta in" in riga or ("allarme d100" in riga and "|" in riga)
            or ("soglia di allarme" in riga and "unsw:" in riga)):
        v.controlla(("31", "36") in rapporti, f"{p} D100, atteso 31/36 nel riepilogo UNSW")
    for num, den in rapporti:
        if num in ("31", "202") or den in ("36", "216"):
            v.controlla((num, den) in (("31", "36"), ("202", "216")),
                        f"{p} D100, rapporto inatteso {num}/{den}")
    for soglia in re.findall(r"soglia di allarme(?: a)?\s+(\d+(?:\.\d+)?)\s*mm", riga):
        confronta(soglia, 3.5, f"{p} soglia D100 in mm")
    if "allarme per una stima" in riga:
        v.controlla(re.search(r"allarme per una stima\s*(?:superiore a|maggiore di|>|oltre)"
                              r"\s*3\.50*\s*mm\b", riga),
                    f"{p} D100, allarme solo oltre 3,5 mm")
    if "3.5 mm esatti" in riga:
        v.controlla(re.search(r"3\.5 mm esatti[^.]*sotto soglia", riga),
                    f"{p} D100, a 3,5 mm esatti l'uscita resta sotto soglia")
    return rapporti


def controlla_documento(p, mae):
    """Controlla le affermazioni numeriche riconoscibili nei riepiloghi v3.2."""
    testo = re.sub(r"[*_\x60]", "", v.testo(p).casefold())
    testo = re.sub(r"(?<=\d),(?=\d)", ".", testo)
    rapporti = []
    valori = []
    for riga in testo.splitlines():
        if "allarme" in riga or "d100" in riga:
            rapporti.extend(controlla_d100(p, riga))
        valori += re.findall(r"(?:unsw[,:]?\s+mae|sopra\s+2\s*mm[,:]?(?:\s+(?:errore medio|mae))?)"
                             r"\s*[:=]?\s*(\d+(?:\.\d+)?)\s*mm", riga)
        for limite in re.findall(r"\bobiettivo\s+d87(?:\.3)?\s+di\s+(\d+(?:\.\d+)?)\s*mm", riga):
            confronta(limite, 1, f"{p} limite D87.3 in mm")
        if mae > 1 and re.search(r"\bd87(?:\.3)?\b", riga):
            for frase in re.findall(r"\bd87(?:\.3)?\b[^.;|\n]{0,45}?\b(?:raggiunt[oa]|superat[oa]|"
                                    r"rispettat[oa]|soddisfatt[oa])\b", riga):
                v.controlla(re.search(r"\bnon\b", frase), f"{p} D87.3 non raggiunto")
    v.controlla(("31", "36") in rapporti, f"{p} riepilogo D100 UNSW da verificare, atteso 31/36")
    if p.name == "README.md":
        v.controlla(("202", "216") in rapporti, f"{p} D100 simulato, atteso 202/216")
    v.controlla(valori, f"{p} riepilogo D87 UNSW da verificare, MAE atteso {mae:.3f} mm")
    for valore in valori:
        cifre = len(valore.partition(".")[2])
        v.controlla(cifre >= 1 and float(valore) == round(mae, cifre),
                    f"{p} D87, MAE UNSW atteso {mae:.3f} mm")


def controlla_v4(documenti):
    testi = {
        p: re.sub(r"(?<=\d),(?=\d)", ".", re.sub(r"[*_`]", "", v.testo(p).casefold()))
        for p in documenti
    }
    if not RISULTATI_V4.exists() and not any(
        "difetti da 2 mm in su: errore medio" in testo for testo in testi.values()
    ):
        return  # Compatibilità con gli indici precedenti all'introduzione della v4.

    banco = json.loads(v.testo(RISULTATI_V4 / "riassunto.json"))["unsw_6hz_gia_visti"]
    esame = json.loads(v.testo(RISULTATI_V4 / "esame_finale.json"))
    finale = esame["tutte"]
    errore = esame["errore_medio_mm"]
    v.controlla(esame["passato"] is False and errore > SOGLIA_ESAME_V4,
                "v4: l'esame finale deve risultare non passato")
    confronta(finale["errore_medio_mm"], errore, "v4: riepilogo esame")
    v.controlla(finale["misure_da_2_mm"] == esame["registrazioni_con_voto"],
                "v4: numero di registrazioni d'esame incoerente")

    numero = r"(\d+(?:\.\d+)?)"
    verdetto = r"non (?:è )?passato"
    for p, testo in testi.items():
        riepilogo = re.search(
            rf"difetti da 2 mm in su: errore medio\s+{numero}\s*mm([^\n]*)", testo
        )
        v.controlla(riepilogo, f"{p} v4: riepilogo a 6 Hz mancante")
        confronta(riepilogo[1], banco["errore_medio_mm"], f"{p} v4: errore medio a 6 Hz")
        esami = re.findall(r"^(?:- )?esame (?:finale|v4)\b[^\n]*errore medio[^\n]*",
                           testo, re.MULTILINE)
        v.controlla(esami, f"{p} v4: riepilogo esame mancante")
        for riga in esami:
            valore = re.search(rf"errore medio\s+{numero}\s*mm", riga)
            soglia = re.search(rf"soglia(?: prestabilita di| di)?\s+{numero}\s*mm", riga)
            v.controlla(valore and soglia and re.search(verdetto, riga),
                        f"{p} v4: il riepilogo deve indicare soglia ed esame non passato")
            confronta(valore[1], errore, f"{p} v4: errore medio d'esame")
            confronta(soglia[1], SOGLIA_ESAME_V4, f"{p} v4: soglia d'esame")
            n = re.search(r"(\d+) registrazioni", riga)
            v.controlla(n and int(n[1]) == esame["registrazioni_con_voto"],
                        f"{p} v4: registrazioni d'esame incoerenti")
        controlla_riepiloghi_v4(p, testo, riepilogo[2], esami[0], banco, finale, esame["per_velocita"])


def controlla_riepiloghi_v4(p, testo, banco_riga, esame_riga, banco, finale, velocita):
    def rapporti(testo_riga):
        return re.findall(r"\b\d+/\d+\b", testo_riga)

    def allarmi(dati):
        return [dati["allarmi_visti"], dati["falsi_allarmi"]]

    if p.name == "README.md":
        for riga, dati in [(banco_riga, banco), (esame_riga, finale)]:
            attesi = allarmi(dati)
            if dati is finale:
                attesi.append(dati["dentro_il_margine"])
            v.controlla(rapporti(riga) == attesi, f"{p} v4: allarmi o copertura incoerenti")
        misure = re.search(r"\bsu (\d+) misure; massimo (\d+(?:\.\d+)?) mm", banco_riga)
        v.controlla(misure and int(misure[1]) == banco["misure_da_2_mm"],
                    f"{p} v4: misure a 6 Hz incoerenti")
        confronta(misure[2], banco["errore_massimo_mm"], f"{p} v4: massimo a 6 Hz")
        return

    v.controlla(rapporti(banco_riga) == allarmi(banco),
                f"{p} v4: allarmi a 6 Hz incoerenti")
    for etichetta, atteso in (
        (rf"errore medio, difetti da 2 mm in su \({banco['misure_da_2_mm']} misure\)",
         f"{banco['errore_medio_mm']:g} mm"),
        (r"errore massimo, difetti da 2 mm in su", f"{banco['errore_massimo_mm']:g} mm"),
        (r"allarmi corretti \(lunghezza vera > 3\.5 mm\)", banco["allarmi_visti"]),
        (r"falsi allarmi \(lunghezza vera ≤ 3\.5 mm\)", banco["falsi_allarmi"]),
    ):
        valori = re.findall(rf"^\|\s*{etichetta}\s*\|[^|\n]+\|\s*([^|\n]+)\|",
                            testo, re.MULTILINE)
        v.controlla([valore.strip() for valore in valori] == [atteso],
                    f"{p} v4: tabella a 6 Hz incoerente, atteso {atteso}")

    for nome, dati in {**velocita, "tutte": finale}.items():
        righe = re.findall(rf"^\|\s*{re.escape(nome)}\s*\|(.+)\|\s*$", testo, re.MULTILINE)
        v.controlla(len(righe) == 1, f"{p} v4: riga d'esame {nome} mancante o duplicata")
        campi = [campo.strip() for campo in righe[0].split("|")]
        v.controlla(len(campi) == 5, f"{p} v4: riga d'esame {nome} incompleta")
        for valore, chiave in zip(campi[:2], ("errore_medio_mm", "errore_massimo_mm")):
            confronta(valore, dati[chiave], f"{p} v4: {nome}, {chiave}")
        v.controlla(campi[2:] == [*allarmi(dati), dati["dentro_il_margine"]],
                    f"{p} v4: {nome}, allarmi o copertura incoerenti")


def main():
    # L'installazione del controllo può trovarsi fuori dalla copia dell'indice.
    v.ROOT = Path.cwd()
    v.risultati()
    m = json.loads(v.testo(v.TEST / "metriche.json"))
    mae = controlla_unsw(m["unsw"])
    controlla_simulato(m)
    documenti = (Path("README.md"), Path("report/report_progetto_meccatronica.md"))
    for p in documenti:
        controlla_documento(p, mae)
    print("v3.2: mediane, abbinamenti, gruppi UNSW, fasce e riepiloghi coerenti.")
    controlla_v4(documenti)
    if RISULTATI_V4.exists():
        print("v4: riepiloghi coerenti con i JSON. Esame finale non passato.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as exc:
        sys.exit(f"Verifica scientifica interrotta: {exc}")
