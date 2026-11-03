"""Contrôle rapide : ces sites sont-ils lisibles et autorisés ? Écrit report/check_sites.md."""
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
UA = "DataPipelineBot/1.0 (contact: ton-email@exemple.com)"
MODELS = re.compile(r"clio|logan|duster|picanto|sandero|kia|dacia", re.I)
PRICE = re.compile(r"(\d+[\.,]?\d*)\s?(€|eur|dh|mad)", re.I)


def verdict(robots, code, models, prices):
    if robots == "INTERDIT":
        return "Ne pas utiliser"
    if code != "200":
        return "Inaccessible (peut venir de GitHub, retester ailleurs)"
    if prices >= 3 and models >= 1:
        return "Lisible : candidat"
    if models >= 1 and prices == 0:
        return "Prix absents du HTML (chargés par JavaScript ?)"
    return "Peu de données lisibles"


rows = []
for url in SITES:
    p = urlparse(url)
    rp = robotparser.RobotFileParser(f"{p.scheme}://{p.netloc}/robots.txt")
    try:
        rp.read()
        robots = "autorisé" if rp.can_fetch(UA, url) else "INTERDIT"
    except Exception:
        robots = "illisible"
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=20)
        code, models, prices = str(r.status_code), len(MODELS.findall(r.text)), len(PRICE.findall(r.text))
    except Exception as e:
        code, models, prices = "erreur", 0, 0
    rows.append((p.netloc, code, robots, models, prices, verdict(robots, code, models, prices)))
    print(rows[-1])

now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
md = ["# Contrôle des sites", "", f"Exécuté le {now}", "",
      "| Site | HTTP | robots.txt | Modèles | Prix | Verdict |", "| --- | --- | --- | --- | --- | --- |"]
md += [f"| {a} | {b} | {c} | {d} | {e} | {f} |" for a, b, c, d, e, f in rows]
Path("report").mkdir(exist_ok=True)
Path("report/check_sites.md").write_text("\n".join(md) + "\n", encoding="utf-8")
