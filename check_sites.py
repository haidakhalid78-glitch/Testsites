"""Contrôle des sites : lisibilité, robots.txt, et extraits de prix. Écrit report/check_sites.md et report/snippets.md."""
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib import robotparser
from urllib.parse import urlparse

import requests

SITES = [
    "https://www.oyamacar.fr/",
    "https://www.medloc-maroc.com/",
    "https://gorentcarmarrakech.com/",
    "https://www.marrakech-location-voiture.com/",
    "https://salascar.com/",
    "https://www.carrental-ltd.com/",
]
UA = "TestsitesResearch/1.0 (+https://github.com/haidakhalid78-glitch/Testsites)"
MODELS = re.compile(r"clio|logan|duster|picanto|sandero|kia|dacia", re.I)
PRICE = re.compile(r"(\d+[\.,]?\d*)\s?(€|eur\b|dh\b|mad\b)", re.I)


def visible_text(html):
    html = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", html)


def verdict(robots, code, models, prices):
    if robots == "INTERDIT":
        return "Ne pas utiliser"
    if code != "200":
        return "Inaccessible (peut venir de GitHub, retester ailleurs)"
    if prices >= 3 and models >= 1:
        return "Prix visibles dans le texte : à vérifier avec les extraits"
    if models >= 1 and prices == 0:
        return "Prix absents du texte (chargés par JavaScript ?)"
    return "Peu de données lisibles"


rows, snippets = [], []
for url in SITES:
    p = urlparse(url)
    rp = robotparser.RobotFileParser(f"{p.scheme}://{p.netloc}/robots.txt")
    try:
        rp.read()
        robots = "autorisé" if rp.can_fetch(UA, url) else "INTERDIT"
    except Exception:
        robots = "illisible"
    text, code = "", "erreur"
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=20)
        if not r.encoding or r.encoding.lower() == "iso-8859-1":
            r.encoding = r.apparent_encoding or "utf-8"
        code, text = str(r.status_code), visible_text(r.text)
    except Exception:
        pass
    models, prices = len(MODELS.findall(text)), len(PRICE.findall(text))
    rows.append((p.netloc, code, robots, models, prices, verdict(robots, code, models, prices)))
    snippets.append((p.netloc, [text[max(0, m.start() - 70): m.end() + 40].strip() for m in list(PRICE.finditer(text))[:8]]))
    print(rows[-1])

now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
md = ["# Contrôle des sites", "", f"Exécuté le {now} (comptage sur le texte visible, sans scripts)", "",
      "| Site | HTTP | robots.txt | Modèles | Prix | Verdict |", "| --- | --- | --- | --- | --- | --- |"]
md += [f"| {a} | {b} | {c} | {d} | {e} | {f} |" for a, b, c, d, e, f in rows]
sn = ["# Extraits de prix (8 premiers par site)", "", "Vérifie si chaque prix est bien lié à un modèle et à une durée.", ""]
for site, lst in snippets:
    sn += [f"## {site}", ""] + ([f"- …{s}…" for s in lst] or ["- Aucun prix trouvé dans le texte."]) + [""]
Path("report").mkdir(exist_ok=True)
Path("report/check_sites.md").write_text("\n".join(md) + "\n", encoding="utf-8")
Path("report/snippets.md").write_text("\n".join(sn) + "\n", encoding="utf-8")
