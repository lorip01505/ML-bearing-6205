"""Rimandi Markdown della versione preparata per il commit. Richiede Mistune 3."""
from html import unescape
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote

import mistune


def _nodi(lista):
    for nodo in lista:
        yield nodo
        yield from _nodi(nodo.get("children", ()))


def _ancore(nodi):
    """Titoli in stile GitHub, inclusi duplicati, e ancore HTML esplicite."""
    titoli = set()
    ancore = set()
    for nodo in nodi:
        if nodo["type"] == "heading":
            testo = "".join(x["raw"] for x in _nodi(nodo["children"])
                            if x["type"] in {"text", "codespan"})
            base = re.sub(r"[^\w -]", "", unescape(testo).strip().lower()).replace(" ", "-")
            titolo = base
            numero = 0
            while titolo in titoli:
                numero += 1
                titolo = f"{base}-{numero}"
            titoli.add(titolo)
        elif nodo["type"] in {"inline_html", "block_html"}:
            ancore.update(re.findall(r"""\b(?:id|name)\s*=\s*["']([^"']+)["']""",
                                      nodo["raw"], flags=re.I))
    return titoli | ancore


def _con_cartelle(file):
    percorsi = set(file)
    for nome in file:
        cartella = posixpath.dirname(nome)
        while cartella:
            percorsi.add(cartella)
            cartella = posixpath.dirname(cartella)
    return percorsi


def problemi_link(testi: dict[str, str], percorsi: set[str], modificati: set[str],
                  root: Path) -> list[str]:
    """Verifica solo la sorgente o la destinazione coinvolte nella modifica.

    I percorsi sono relativi a root. Il disco potrebbe differire dall'indice,
    quindi non viene consultato, neppure per risolvere le ancore.
    """
    if not modificati:
        return []
    disponibili = _con_cartelle(percorsi) | {"."}
    coinvolti = _con_cartelle(modificati)
    markdown = mistune.create_markdown(renderer="ast", plugins=["table"])
    rimandi = []
    ancore = {}
    for nome, testo in testi.items():
        if not nome.lower().endswith(".md"):
            continue
        nodi = list(_nodi(markdown(testo.lstrip("\ufeff"))))
        ancore[nome] = _ancore(nodi)
        for nodo in nodi:
            if nodo["type"] in {"image", "link"}:
                rimandi.append((nome, nodo["attrs"]["url"]))

    problemi = set()
    for nome, url in rimandi:
        if re.match(r"(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)", url):
            continue
        base, _, ancora = url.partition("#")
        percorso = unquote(base.partition("?")[0]).replace("\\", "/")
        ancora = unquote(ancora)
        if percorso.startswith("/"):
            percorso = percorso.lstrip("/") or "."
        elif percorso:
            percorso = posixpath.join(posixpath.dirname(nome), percorso)
        arrivo = posixpath.normpath(percorso) if percorso else nome
        if nome not in modificati and arrivo not in coinvolti:
            continue
        # Queste due cartelle del progetto sono escluse da Git.
        if arrivo.split("/")[0] in {"dati", "_archivio"}:
            continue
        righe = re.fullmatch(r"L(\d+)(?:-L(\d+))?", ancora)
        if arrivo not in disponibili or (percorso.endswith("/") and arrivo in percorsi):
            problemi.add(f"{nome}: destinazione mancante nell'indice {arrivo!r}")
        elif righe and arrivo in testi:
            inizio = int(righe[1])
            fine = int(righe[2] or righe[1])
            if not 1 <= inizio <= fine <= len(testi[arrivo].splitlines()):
                problemi.add(f"{nome}: righe mancanti {arrivo}#{ancora}")
        elif ancora and arrivo in ancore and ancora not in ancore[arrivo]:
            problemi.add(f"{nome}: ancora mancante {arrivo}#{ancora}")
    return sorted(problemi)
