#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Col·lectiu 9 Barris Imatge
# Llicència i avisos (fitxer LICENSE a l'arrel del repositori)
"""Votacio - vot public d'un concurs fotografic. M1 (stdlib nomes).

App WSGI en Python pur (sense dependencies) compatible amb Passenger,
gunicorn/waitress i el servidor de desenvolupament WSGI.

Config: config.ini (exemple a config.example.ini). Variables d'entorn:
  VOTACIO_CONFIG (ruta), VOTACIO_SECRET, VOTACIO_ADMIN.

Routes public/votant:
  GET  /v/<token>        -> formulari de vot d'una edicio
  POST /v/<token>        -> envia el vot
Routes admin:
  GET/POST /admin/...    -> login, estat, tancament, export
"""
import configparser
import csv
import hashlib
import hmac
import html
import io
import json
import math
import os
import re
import secrets
import sqlite3
import sys
import time
import urllib.parse
from datetime import datetime, timezone
from functools import wraps
from wsgiref.simple_server import make_server

MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.environ.get(
    "VOTACIO_CONFIG", os.path.join(MODULE_DIR, "config.ini"))
DEFAULT_LANG = "ca"
SUPPORTED_LANGS = ("ca", "es", "en")


# ---------------------------------------------------------------- helpers

def load_config():
    # interpolation=None: sense això configparser tracta '%' com a sintaxi i
    # petaria amb títols que en portin ('50% de descompte') o amb la plantilla
    # del rang d'obres ('Obra %03d'). Els secrets tenen valors per defecte
    # explícits, no per interpolació, aix que es pot desactivar sense risc.
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read(CONFIG_PATH, encoding="utf-8")
    return cfg


def secret_key(cfg):
    s = os.environ.get("VOTACIO_SECRET") or cfg.get("general", "secret", fallback="")
    if not s or s in ("CHANGE-ME", "CANVIA-ME", "CANVIA-ME-TOKEN"):
        raise SystemExit("votacio: cal configurar general.secret (config.ini o VOTACIO_SECRET)")
    return s


def admin_key(cfg):
    s = os.environ.get("VOTACIO_ADMIN") or cfg.get("general", "admin_secret", fallback="")
    if not s or s in ("CHANGE-ME", "CANVIA-ME", "CANVIA-ME-ADMIN"):
        raise SystemExit("votacio: cal configurar general.admin_secret (config.ini o VOTACIO_ADMIN)")
    return s


def db_path(cfg):
    p = cfg.get("db", "path", fallback="data.db")
    if not os.path.isabs(p):
        p = os.path.join(MODULE_DIR, p)
    return p


def connect(cfg):
    conn = sqlite3.connect(db_path(cfg), timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    if conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='edicions'"
    ).fetchone() is None:
        inietit(conn)
    else:
        schema = os.path.join(MODULE_DIR, "schema.sql")
        with open(schema, encoding="utf-8") as f:
            conn.executescript(f.read())
        afegeix_columnes(conn)
        conn.commit()
    # el config.ini és la font de veritat dels ajustos de l'edició: així un
    # canvi de mode/lloc/dates/geofence s'aplica en reiniciar, sense esborrar la BD
    e = cfg["edicio"] if cfg.has_section("edicio") else {}
    row = conn.execute("SELECT id FROM edicions WHERE secret_token=?",
                       (e.get("secret_token", ""),)).fetchone()
    if row is not None:
        sync_edicio(conn, row["id"], e)
    return conn


# Columnes que s'han anat afegint a 'edicions' després de la creació. Una base
# existent no es recrea, així que s'afegeixen si falten (operació idempotent).
COLUMNES_EDICIONS = {
    "mode": "TEXT NOT NULL DEFAULT 'votacio'",
    "lloc": "TEXT NOT NULL DEFAULT ''",
    "adreca": "TEXT NOT NULL DEFAULT ''",
}


def afegeix_columnes(conn):
    """Afegeix a la taula edicions les columnes noves que hi faltin."""
    existents = {r["name"] for r in conn.execute("PRAGMA table_info(edicions)")}
    for nom, tipus in COLUMNES_EDICIONS.items():
        if nom not in existents:
            conn.execute("ALTER TABLE edicions ADD COLUMN %s %s" % (nom, tipus))


def mode_config(cfg, e=None):
    """Mode de l'edicio: 'proves' (sense limit de vots) o 'votacio' (un vot per
    obra i dispositiu). Es llegeix de [edicio] mode; si no hi es, es dedueix de
    vot_limit perquè els fitxers de configuració antics segueixin fent el que feien."""
    e = e if e is not None else (cfg["edicio"] if cfg.has_section("edicio") else {})
    m = (e.get("mode") or "").strip().lower()
    if m in ("proves", "prova", "test"):
        return "proves"
    if m in ("votacio", "real", "oficial"):
        return "votacio"
    return "proves" if try_int(e.get("vot_limit", "1")) == 0 else "votacio"


def limit_del_mode(mode):
    """vot_limit efectiu: mode proves = 0 (sense limit), mode votacio = 1."""
    return 0 if mode == "proves" else 1


def obres_del_config(cfg):
    """Llista d'obres del [obres] del config.

    Dues formes, que es poden barrejar:
      - línia per obra:  '12 = Titol | Autor | Categoria'
      - rang automàtic:  'rang = 1..100' o 'rang = 1..80, 90..100 | Obra %03d'
    El rang serveix per no escriure 100 línies a mà quan encara no hi ha títols
    (proves, o entitats que distribueixen el sistema i potser no saben el nombre final
    d'obres fins al dia del concurs). Les línies explícites tenen prioritat sobre
    el rang.
    """
    obres = {}
    if not cfg.has_section("obres"):
        return obres
    for clau, valor in cfg.items("obres"):
        if clau.strip().lower() in ("rang", "range", "numeros", "números"):
            trossos, _, plantilla = valor.partition("|")
            plantilla = plantilla.strip()
            for tros in trossos.replace(",", " ").split():
                nums = parse_rang(tros)
                for n in nums:
                    obres[n] = (plantilla % n if "%" in plantilla else plantilla, "", "")
            continue
        numero = try_int(clau)
        if not numero:
            continue
        parts = [p.strip() for p in valor.split("|")]
        obres[numero] = (parts[0] if len(parts) > 0 else "",
                         parts[1] if len(parts) > 1 else "",
                         parts[2] if len(parts) > 2 else "")
    return obres


def parse_rang(tros):
    """'1..100' o '1-100' -> llista de numeros. Ignora el que no s'entengui."""
    tros = tros.strip().replace("..", "-")
    if "-" in tros:
        a, _, b = tros.partition("-")
        ini, fi = try_int(a), try_int(b)
    else:
        ini = fi = try_int(tros)
    if not ini or not fi:
        return []
    if ini > fi:
        ini, fi = fi, ini
    if fi - ini > 5000:      # salvaguarda: un rang de 100.000 obres seria un error
        return []
    return list(range(ini, fi + 1))


def inietit(conn):
    """Crea l'esquema si cal i carrega l'edicio/obres de la config a la BD."""
    schema = os.path.join(MODULE_DIR, "schema.sql")
    with open(schema, encoding="utf-8") as f:
        conn.executescript(f.read())
    afegeix_columnes(conn)
    conn.commit()
    cfg = load_config()
    e = cfg["edicio"]
    token = e.get("secret_token", "")
    mode = mode_config(cfg, e)
    cur = conn.execute("SELECT id FROM edicions WHERE secret_token=?", (token,))
    row = cur.fetchone()
    if row is None:
        cur = conn.execute(
            "INSERT INTO edicions (nom,data_inici,data_fi,secret_token,mode_geo,lat,lon,"
            "radi,collect_data,vot_limit,activa,mode,lloc,adreca)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (e.get("nom", ""), e.get("data_inici", ""), e.get("data_fi", ""),
             token, e.get("mode_geo", "off"),
             try_float(e.get("lat")), try_float(e.get("lon")),
             try_int(e.get("radi")), e.get("collect_data", "none"),
             limit_del_mode(mode), try_int(e.get("activa", "0")),
             mode, e.get("lloc", ""), e.get("adreca", "")))
        ed_id = cur.lastrowid
        conn.commit()
    else:
        ed_id = row["id"]
    # Les obres només es carreguen en la creació de la base (o si es buida). Per
    # canviar la llista d'obres d'una edició ja_created cal esborrar la base o
    # inserir-les a mà: així els vots ja registrats no es queden penjats.
    cur.execute("SELECT COUNT(*) AS n FROM obres WHERE edicio_id=?", (ed_id,))
    if cur.fetchone()["n"] == 0:
        for numero, (titol, autor, cat) in sorted(obres_del_config(cfg).items()):
            cur.execute(
                "INSERT INTO obres (edicio_id,numero,titol,autor,categoria) VALUES (?,?,?,?,?)",
                (ed_id, numero, titol, autor, cat))
        conn.commit()


def sync_edicio(conn, ed_id, e):
    """Aplica al registre de l'edició els camps de configuració.

    Sense això, canviar mode/lloc/dates/geofence al config.ini no tindria cap
    efecte en una base ja creada (l'edició es va INSERTAR només el primer cop)
    i caldria esborrar data.db. Només es toquen els camps de configuració: ni
    les obres ni els vots.
    """
    mode = mode_config(None, e)
    wanted = {
        "nom": e.get("nom", ""),
        "data_inici": e.get("data_inici", ""),
        "data_fi": e.get("data_fi", ""),
        "mode_geo": e.get("mode_geo", "off"),
        "lat": try_float(e.get("lat")),
        "lon": try_float(e.get("lon")),
        "radi": try_int(e.get("radi")),
        "collect_data": e.get("collect_data", "none"),
        "vot_limit": limit_del_mode(mode),
        "activa": try_int(e.get("activa", "0")),
        "mode": mode,
        "lloc": e.get("lloc", ""),
        "adreca": e.get("adreca", ""),
    }
    row = conn.execute("SELECT * FROM edicions WHERE id=?", (ed_id,)).fetchone()
    canvis = {k: v for k, v in wanted.items() if row[k] != v}
    if canvis:
        sets = ",".join("%s=?" % k for k in canvis)
        conn.execute("UPDATE edicions SET %s WHERE id=?" % sets,
                     list(canvis.values()) + [ed_id])
        conn.commit()
        print("[votacio] edicio actualitzada des del config.ini: %s"
              % ", ".join(canvis))


def try_int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def try_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def get_i18n(lang):
    # L'ordre importa: primer el català (base) i després l'idioma triat, perquè
    # cada clau es va sobreescrivint. Abans era al revés i el català, que és
    # complet, tapava sempre l'es i l'en (la interfície no canviava mai).
    base = {}
    for path in (os.path.join(MODULE_DIR, "i18n", f"{DEFAULT_LANG}.ini"),
                 os.path.join(MODULE_DIR, "i18n", f"{lang}.ini")):
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith(("#", ";", "[")):
                        continue
                    if "=" in line:
                        k, v = line.split("=", 1)
                        base[k.strip()] = v.strip()
    return base


def pick_lang(environ):
    q = urllib.parse.parse_qs(environ.get("QUERY_STRING", ""))
    if q.get("lang"):
        l = q["lang"][0].lower()
        if l in SUPPORTED_LANGS:
            return l
    accept = environ.get("HTTP_ACCEPT_LANGUAGE", "")
    for part in accept.split(","):
        code = part.strip().split(";")[0].lower()
        if code.startswith(("ca", "es", "en")):
            return code.split("-")[0]
    return DEFAULT_LANG


# Disseny: els mateixos tipus de lletra, colors i mesures que
# 9barrisimatge.org (tema fosc per defecte, accent #e03131, Montserrat +
# Gillius ADF). Els tipus de lletra són els mateixos fitxers que servir el
# web, còpiats a /fonts/ del docroot del subdomini.
PAGE_CSS = """
@font-face{font-family:"Montserrat";font-style:normal;font-weight:400;font-display:swap;
  src:url(/fonts/montserrat/montserrat-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:"Montserrat";font-style:normal;font-weight:700;font-display:swap;
  src:url(/fonts/montserrat/montserrat-latin-700-normal.woff2) format("woff2")}
@font-face{font-family:"Gillius ADF";font-style:normal;font-weight:400;font-display:swap;
  src:url(/fonts/gillius/GilliusADF-Regular.otf) format("opentype")}
@font-face{font-family:"Gillius ADF";font-style:normal;font-weight:700;font-display:swap;
  src:url(/fonts/gillius/GilliusADF-Bold.otf) format("opentype")}
:root{
  --theme:#1d1e20; --entry:#2e2e33; --primary:#dadadb; --secondary:#9b9c9d;
  --tertiary:#414244; --content:#c4c4c5; --border:#333; --accent:#e03131;
  --gap:24px; --radius:8px;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{
  margin:0; background:var(--theme); color:var(--primary);
  font-family:"Montserrat",system-ui,-apple-system,"Segoe UI",sans-serif;
  font-size:17px; line-height:1.6;
}
.vwrap{max-width:720px;margin:0 auto;padding:0 var(--gap) 3rem}
.band{height:4px;background:var(--accent)}
.brand{display:flex;flex-wrap:wrap;gap:.35rem .8rem;align-items:baseline;
  justify-content:space-between;padding:1rem 0 .9rem;border-bottom:1px solid var(--border);
  font-size:.78rem;letter-spacing:.04em;text-transform:uppercase;color:var(--secondary)}
.brand a{color:var(--secondary);text-decoration:none}
.brand a:hover,.brand a:focus-visible{color:var(--primary)}
.brand strong{font-weight:700;color:var(--primary);letter-spacing:.02em;text-transform:none;font-size:.95rem}
main{padding-top:1.6rem}
h1,h2{font-family:"Gillius ADF","Montserrat",serif;font-weight:700;line-height:1.25}
h1{font-size:1.85rem;margin:0 0 .5rem}
.lead{color:var(--content);margin:0 0 1.4rem}
.conditions{background:var(--entry);border:1px solid var(--border);border-left:4px solid var(--accent);
  border-radius:var(--radius);padding:1rem 1.2rem;margin:0 0 1.6rem}
.conditions h2{font-size:1.1rem;margin:0 0 .5rem}
.conditions ul{margin:.2rem 0;padding-left:1.1rem}
.conditions li{margin:.3rem 0}
.note{background:var(--entry);border-left:4px solid var(--accent);border-radius:4px;
  padding:.7rem .9rem;margin:0 0 1.4rem;color:var(--content);font-size:.92rem}
form{display:flex;flex-direction:column;gap:.55rem}
label{font-size:.78rem;letter-spacing:.06em;text-transform:uppercase;color:var(--secondary)}
input#obra{width:100%;padding:.7rem .9rem;font-family:"Montserrat",sans-serif;font-size:2.1rem;
  font-weight:700;text-align:center;color:var(--primary);background:var(--entry);
  border:2px solid var(--tertiary);border-radius:var(--radius);-moz-appearance:textfield}
input#obra::-webkit-outer-spin-button,input#obra::-webkit-inner-spin-button{-webkit-appearance:none;margin:0}
input#obra:focus{outline:none;border-color:var(--accent)}
.hint{margin:.1rem 0 0;font-size:.85rem;color:var(--secondary)}
.geo-status{margin:.2rem 0 0;font-size:.9rem;min-height:1.2em;color:var(--secondary)}
.geo-status--wait{color:var(--secondary)}
.geo-status--warn{color:#ffb3b3}
.geo-status--ok{color:#9ce9b0}
button{margin-top:.9rem;padding:.9rem 1.2rem;font-family:"Montserrat",sans-serif;font-size:1rem;
  font-weight:700;color:#fff;background:var(--accent);border:0;border-radius:var(--radius);cursor:pointer}
button:hover{filter:brightness(1.08)}
button:focus-visible{outline:3px solid var(--primary);outline-offset:2px}
.geo-btn{display:block;width:100%;margin-top:.6rem;padding:.6rem 1rem;font-size:.92rem;
  font-weight:700;color:var(--primary);background:transparent;border:2px solid var(--tertiary)}
.geo-btn:hover{border-color:var(--accent);filter:none}
.geo-block{background:var(--entry);border:1px solid var(--border);border-left:4px solid var(--accent);
  border-radius:var(--radius);padding:.9rem 1.1rem;margin:.6rem 0 0;font-size:.92rem}
.geo-block strong{display:block;margin:0 0 .35rem;color:var(--primary)}
.geo-block p{margin:.2rem 0 .5rem;color:var(--content)}
.geo-block ul{margin:.2rem 0 0;padding-left:1.1rem;color:var(--content)}
.geo-block li{margin:.25rem 0}
button[disabled]{opacity:.55;cursor:not-allowed;filter:none}
.msg{background:var(--entry);border:1px solid var(--border);border-left:4px solid var(--secondary);
  border-radius:var(--radius);padding:1rem 1.2rem;margin:0 0 1.4rem}
.msg.ok{border-left-color:#2f9e44}
.msg.err{border-left-color:var(--accent)}
a{color:#ff8787}
table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem}
th,td{border:1px solid var(--border);padding:.4rem .5rem;text-align:left}
th{color:var(--secondary);font-weight:700}
input[type=password]{font-family:inherit;font-size:1rem;padding:.5rem .6rem;color:var(--primary);
  background:var(--entry);border:2px solid var(--tertiary);border-radius:var(--radius);width:100%}
.foot{margin-top:2.4rem;padding-top:1rem;border-top:1px solid var(--border);
  font-size:.8rem;color:var(--secondary)}
@media (max-width:420px){ body{font-size:16px} input#obra{font-size:1.9rem} }
.sum{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.6rem;margin:0 0 1.3rem}
.sum div{background:var(--entry);border:1px solid var(--border);border-radius:var(--radius);padding:.7rem .85rem}
.sum b{display:block;font-family:"Gillius ADF","Montserrat",serif;font-size:1.45rem;
  font-weight:700;color:var(--primary);line-height:1.25;word-break:break-word}
.sum span{display:block;font-size:.7rem;letter-spacing:.06em;text-transform:uppercase;color:var(--secondary)}
table.tally{width:100%;border-collapse:collapse;font-size:.95rem;table-layout:fixed}
table.tally th{text-align:left;font-size:.7rem;letter-spacing:.06em;text-transform:uppercase;
  color:var(--secondary);border-bottom:1px solid var(--tertiary);padding:.5rem .35rem}
table.tally td{padding:.6rem .35rem;border-bottom:1px solid var(--border);vertical-align:top;
  word-wrap:break-word}
table.tally th.c-v,table.tally td.c-v{text-align:right;white-space:nowrap;width:4.5rem}
table.tally th.c-n,table.tally td.c-n{width:5.5rem;color:var(--secondary)}
table.tally td.c-v{font-family:"Gillius ADF","Montserrat",serif;font-size:1.25rem;font-weight:700}
table.tally tr.lead{background:rgba(224,49,49,.16)}
table.tally tr.lead td{color:var(--primary)}
.t-aut{display:block;font-size:.78rem;color:var(--secondary);font-weight:400}
.bar{display:block;height:5px;background:var(--tertiary);border-radius:3px;margin-top:.35rem;overflow:hidden}
.bar i{display:block;height:100%;background:var(--accent)}
.tag{display:inline-block;font-size:.62rem;letter-spacing:.05em;text-transform:uppercase;
  background:var(--accent);color:#fff;border-radius:3px;padding:.12rem .3rem;margin-left:.25rem;
  vertical-align:.15em;font-weight:700}
p.toplink{margin:0 0 1.2rem;font-size:.9rem}
p.home{margin:1.5rem 0 0}
p.home{display:flex;flex-wrap:wrap;gap:.5rem;margin:1.6rem 0 0}
p.home a{display:inline-block;padding:.65rem 1.1rem;background:var(--entry);
  border:1px solid var(--tertiary);border-radius:var(--radius);color:var(--primary);
  text-decoration:none;font-size:.92rem;font-weight:700}
p.home a:hover,p.home a:focus-visible{border-color:var(--accent);color:var(--primary)}
.banner-test{background:rgba(224,49,49,.16);border:1px solid var(--accent);
  border-left:4px solid var(--accent);border-radius:var(--radius);padding:.8rem 1rem;
  margin:0 0 1.2rem;color:var(--primary);font-size:.92rem}
.banner-test strong{display:block;font-size:.8rem;letter-spacing:.08em;text-transform:uppercase;
  color:var(--accent);margin-bottom:.2rem}
p.where{background:var(--entry);border:1px solid var(--border);border-radius:var(--radius);
  padding:.7rem .9rem;margin:0 0 1.2rem;font-size:.92rem;color:var(--content)}
p.where b{color:var(--primary)}
@media print{
  .band,.brand,.foot,.toplink,.banner-test,.note,button{display:none !important}
  body{background:#fff;color:#000;font-size:12pt}
  .vwrap{max-width:none;padding:0}
  table.tally td,table.tally th{border-color:#999;color:#000}
  table.tally thead{display:table-header-group}
  tr{page-break-inside:avoid}
}
"""


def page_html(title, body, lang):
    return ("<!doctype html><html lang=\"%s\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<meta name=\"robots\" content=\"noindex,nofollow\">"
            "<title>%s</title>"
            "<style>%s</style></head><body>"
            "<div class=\"band\"></div>"
            "<div class=\"vwrap\">"
            "<div class=\"brand\"><strong>9 Barris Imatge</strong>"
            "<span>36è Concurs fotogràfic Josep Antón Cordoncillo</span></div>"
            "<main>%s</main>"
            "<p class=\"home\">"
            "<a href=\"https://9barrisimatge.org/concurs/\">%s</a>"
            "<a href=\"https://9barrisimatge.org/\">%s</a></p>"
            "<p class=\"foot\">"
            "<a href=\"https://9barrisimatge.org/privacitat/\">%s</a></p>"
            "</div></body></html>" % (
                html.escape(lang), html.escape(title), PAGE_CSS, body,
                html.escape(get_i18n(lang).get("link_concurs", "Torna al concurs")),
                html.escape(get_i18n(lang).get("link_home", "Web de 9 Barris Imatge")),
                html.escape(get_i18n(lang).get("link_privacy", "Protecció de dades"))))


def respond(environ, start_response, status, body, content_type="text/html; charset=utf-8",
            extra_headers=(), content_bytes=None):
    if content_bytes is None:
        content_bytes = body.encode("utf-8") if isinstance(body, str) else body
    headers = [("Content-Type", content_type),
               ("Content-Length", str(len(content_bytes))),
               ("Cache-Control", "no-store")]
    headers.extend(extra_headers)
    start_response(status, headers)
    return [content_bytes]


def hmac_sig(secret, parts):
    msg = "|".join(str(p) for p in parts).encode("utf-8")
    return hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()


def csrf_token(secret, device_id):
    return hmac_sig(secret, ("csrf", device_id))


def device_hash(secret, device_id):
    return hmac_sig(secret, ("device", device_id))


def client_ip(environ):
    # Darrere d'Apache mod_proxy REMOTE_ADDR és 127.0.0.1; la IP real arriba a
    # X-Forwarded-For (primer valor, els següents són proxies intermedis).
    fwd = environ.get("HTTP_X_FORWARDED_FOR", "")
    if fwd:
        return fwd.split(",")[0].strip()
    return environ.get("REMOTE_ADDR", "")


def ip_ua_hash(secret, environ):
    # Empremta secundària de dispositiu: IP de l'usuari + User-Agent. Permet
    # detectar un segon vot des del mateix navegador quan la cookie `vid` s'ha
    # esborrat o s'ha obert en mode incògnit. No és infal·lible (canvi de WiFi
    # a 4G canvia la IP), però no requereix JS extra ni fingerprinting agressiu.
    ip = client_ip(environ)
    ua = environ.get("HTTP_USER_AGENT", "")[:200]
    return hmac_sig(secret, ("ipua", ip, ua))


def haversine_m(lat1, lon1, lat2, lon2):
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def parse_iso_local(s):
    if not s:
        return None
    return datetime.fromisoformat(s)


def edition_open(cfg, row):
    if not row or not row["activa"] or row["tancada"]:
        return False
    now = datetime.now().replace(tzinfo=None)
    ini = parse_iso_local(row["data_inici"])
    fi = parse_iso_local(row["data_fi"])
    if ini and now < ini:
        return False
    if fi and now > fi:
        return False
    return True


# ------------------------------------------------------------- rate limit

_rate = {}


def rate_limited(environ, cfg, limit=None, bucket=""):
    if limit is None:
        limit = cfg.getint("general", "rate_limit", fallback=40)
    ip = bucket + (client_ip(environ) or "?")
    now = time.time()
    arr = _rate.setdefault(ip, [])
    arr = [t for t in arr if now - t < 60]
    _rate[ip] = arr
    if len(arr) >= limit:
        return True
    arr.append(now)
    return False


# ---------------------------------------------------------------- body

MAX_BODY = 64 * 1024


def read_body(environ):
    """Llegeix el cos de la petició amb un cap de mida (None = massa gran)."""
    try:
        n = int(environ.get("CONTENT_LENGTH", 0) or 0)
    except ValueError:
        n = 0
    if n <= 0:
        return b""
    if n > MAX_BODY:
        return None
    return environ["wsgi.input"].read(n)


# ---------------------------------------------------------------- app ui

def get_edition_and_works(conn, token):
    # SELECT * i no una llista de columnes: el row es fa servir a la pàgina de
    # vot (mode, lloc, adreça…) i una llista acoblada fa que afegir una columna
    # a la taula oblidi llegir-la aquí i peti amb IndexError.
    row = conn.execute(
        "SELECT * FROM edicions WHERE secret_token=?", (token,)).fetchone()
    if row is None:
        return None, None
    works = conn.execute(
        "SELECT id,numero,titol,autor FROM obres WHERE edicio_id=? ORDER BY numero",
        (row["id"],)).fetchall()
    return row, works


def h_radix(token):
    return html.escape(token)


def app_base(environ):
    return (environ.get("SCRIPT_NAME", "") or "").rstrip("/")


def fmt_dist(m):
    """Distància en text llegible: '340 m' o '1,2 km'."""
    if m is None:
        return "?"
    if m < 1000:
        return "%d m" % round(m)
    return ("%.1f" % (m / 1000.0)).replace(".", ",") + " km"


def make_vote_form(ed, works, lang, vot_token, csrf, include_geo, geo_js,
                   note="", conditions="", base=""):
    i18n = get_i18n(lang)
    extra = ""
    # Avís de mode proves: mentre sigui així els vots NO compten per al concurs.
    # És la xarxa de seguretat perquè ningú no confongui una votació de prova amb
    # la votació real de l'exposició.
    if ed["mode"] == "proves":
        extra += ("<p class=\"banner-test\"><strong>%s</strong> %s</p>" % (
            html.escape(i18n.get("mode_test_tag", "MODE PROVES")),
            html.escape(i18n.get("mode_test_banner",
                                 "Aquest formulari és de proves: es pot votar tantes "
                                 "voltes com vulguis i els vots no compten per al concurs."))))
    # Lloc de votació: es mostra el nom i l'adreça del punt on s'ha de estar.
    # En Taro, cada entitat hi posa el seu propi lloc.
    if ed["mode_geo"] != "off" and (ed["lloc"] or ed["adreca"]):
        extra += "<p class=\"where\">%s%s%s</p>" % (
            html.escape(i18n.get("vote_where", "Només es pot votar a l'exposició, al")),
            " <b>%s</b>" % html.escape(ed["lloc"]) if ed["lloc"] else "",
            "<br>%s" % html.escape(ed["adreca"]) if ed["adreca"] else "")
    if conditions:
        extra += "<div class=\"conditions\">%s</div>" % conditions
    if note:
        extra += "<p class=\"note\">%s</p>" % html.escape(note)
    form = (
        "<h1>%s</h1><p class=\"lead\">%s</p>%s"
        "<form method=\"post\" action=\"%s/v/%s\" id=\"vf\""
        " data-lat=\"%s\" data-lon=\"%s\" data-radi=\"%s\">"
        "<input type=\"hidden\" name=\"csrft\" value=\"%s\">"
        "<label for=\"obra\">%s</label>"
        "<input id=\"obra\" name=\"obra\" type=\"text\" inputmode=\"numeric\""
        " pattern=\"[0-9]*\" autocomplete=\"off\" autocapitalize=\"off\""
        " spellcheck=\"false\" enterkeyhint=\"go\" required>"
        "<p class=\"hint\">%s</p>"
        "<input type=\"hidden\" name=\"geo\" id=\"geo\" value=\"none\">"
        "<p class=\"geo-status\" id=\"geo-status\" data-denied=\"%s\""
        " data-unavailable=\"%s\" data-timeout=\"%s\" data-insecure=\"%s\""
        " data-wait=\"%s\" data-ok=\"%s\" data-far=\"%s\" data-imprecis=\"%s\">%s</p>"
        "<div class=\"geo-block\" id=\"geo-block\" hidden>"
        "<strong>%s</strong><p>%s</p><ul><li>%s</li><li>%s</li></ul></div>"
        "<button type=\"button\" class=\"geo-btn\" id=\"geo-btn\">%s</button>"
        "<button type=\"submit\" id=\"vote-btn\" data-blocked=\"%s\">%s</button>"
        "</form>"
        "<p class=\"note\">%s</p>"
        "<script>%s</script>")
    return form % (
        html.escape(ed["nom"]), i18n.get("vote_intro", ""), extra,
        html.escape(base, quote=True), h_radix(vot_token),
        html.escape(str(ed["lat"] or ""), quote=True),
        html.escape(str(ed["lon"] or ""), quote=True),
        html.escape(str(ed["radi"] or ""), quote=True),
        html.escape(csrf),
        i18n.get("select_prompt", "Obra"),
        html.escape(i18n.get("vote_hint_num", ""), quote=True),
        html.escape(i18n.get("geo_msg_denied", ""), quote=True),
        html.escape(i18n.get("geo_msg_unavailable", ""), quote=True),
        html.escape(i18n.get("geo_msg_timeout", ""), quote=True),
        html.escape(i18n.get("geo_msg_insecure", ""), quote=True),
        html.escape(i18n.get("geo_wait", ""), quote=True),
        html.escape(i18n.get("geo_ok_fmt", ""), quote=True),
        html.escape(i18n.get("geo_far_fmt", "").replace("%d", "%s"), quote=True),
        html.escape(i18n.get("geo_imprecis_fmt", "").replace("%d", "%s"), quote=True),
        html.escape(i18n.get("geo_wait", "")),
        html.escape(i18n.get("geo_block_title", "")),
        html.escape(i18n.get("geo_block_body", "")),
        html.escape(i18n.get("geo_block_iphone", "")),
        html.escape(i18n.get("geo_block_android", "")),
        html.escape(i18n.get("geo_btn", "")),
        html.escape(i18n.get("geo_submit_blocked", "")),
        i18n.get("btn_vote", "Vota"),
        html.escape(i18n.get("vote_privacy_note", "")),
        geo_js)


GEO_JS = """
(function(){
  var form=document.getElementById('vf');
  var geo=document.getElementById('geo');
  var st=document.getElementById('geo-status');
  var btn=document.getElementById('geo-btn');
  var blk=document.getElementById('geo-block');
  var vbtn=document.getElementById('vote-btn');
  if(!geo) return;
  var vlabel=vbtn?vbtn.textContent:'';
  var CFG={lat:parseFloat(form.getAttribute('data-lat')),
           lon:parseFloat(form.getAttribute('data-lon')),
           radi:parseFloat(form.getAttribute('data-radi'))};
  function dist(a,b){
    var R=6371000, toR=Math.PI/180, dLa=(b.lat-a.lat)*toR, dLo=(b.lon-a.lon)*toR;
    var h=Math.sin(dLa/2)*Math.sin(dLa/2)+Math.cos(a.lat*toR)*Math.cos(b.lat*toR)*
          Math.sin(dLo/2)*Math.sin(dLo/2);
    return 2*R*Math.asin(Math.sqrt(h));
  }
  function fmt(m){
    if(m<1000) return Math.round(m)+' m';
    return (m/1000).toFixed(1).replace('.',',')+' km';
  }
  function say(msg,kind){ if(st){ st.textContent=msg||''; st.className='geo-status'+(kind?' geo-status--'+kind:''); } }
  function warn(msg){ say(msg,'warn'); }
  /* Sense ubicació confirmada el vot no es pot registrar: el servidor el
     rebutjaria (mode hard). Es bloqueja l'enviament i s'expliquen els passos
     per activar-la, en comptes de deixar que l'usuari enviï i rebi un 403. */
  function blocked(on){
    if(blk) blk.hidden=!on;
    if(vbtn){
      vbtn.disabled=!!on;
      var alt=vbtn.getAttribute('data-blocked');
      vbtn.textContent=(on&&alt)?alt:vlabel;
    }
  }
  function ask(){
    if(window.isSecureContext===false || !navigator.geolocation){
      geo.value='insecure';
      warn(st && st.getAttribute('data-insecure'));
      blocked(true);
      return;
    }
    blocked(true);
    say(st && st.getAttribute('data-wait'),'wait');
    navigator.geolocation.getCurrentPosition(
      function(pos){
        if(!pos.coords) return;
        var c=pos.coords, acc=Math.round(c.accuracy||0);
        geo.value='ok;'+c.latitude+';'+c.longitude+(acc?';'+acc:'');
        var d=dist(CFG, {lat:c.latitude, lon:c.longitude});
        if(!(d<=CFG.radi)){
          warn(st.getAttribute('data-far').replace('%s', fmt(d)).replace('%s', fmt(CFG.radi)));
        }else if(acc>250){
          say(st.getAttribute('data-ok').replace('%s', fmt(d))+' '+
              st.getAttribute('data-imprecis').replace('%s', fmt(acc)),'warn');
        }else{
          say(st.getAttribute('data-ok').replace('%s', fmt(d)),'ok');
        }
        blocked(false);
        if(btn) btn.style.display='none';
      },
      function(err){
        geo.value='none';
        blocked(true);
        if(!st||!err) return;
        var m=st.getAttribute('data-denied');
        if(err.code===2) m=st.getAttribute('data-unavailable');
        else if(err.code===3) m=st.getAttribute('data-timeout');
        warn(m);
      },
      { enableHighAccuracy:true, timeout:10000, maximumAge:0 }
    );
  }
  if(btn){ btn.addEventListener('click', ask); }
  /* Xarxa de seguretat: si algú prem «Envia el vot» sense ubicació, no es fa
     el POST; es mostra el bloc d'ajuda i es torna a demanar la ubicació. */
  form.addEventListener('submit', function(ev){
    if((geo.value||'').indexOf('ok;')!==0){
      ev.preventDefault();
      blocked(true);
      ask();
    }
  });
  ask();
})();
"""


def vote_page(environ, start_response, token, base=""):
    cfg = load_config()
    conn = connect(cfg)
    try:
        ed, works = get_edition_and_works(conn, token)
        lang = pick_lang(environ)
        i18n = get_i18n(lang)
        if ed is None:
            return respond(environ, start_response, "404 Not Found",
                           page_html(i18n.get("msg_token_invalid", ""),
                                     "<p>%s</p>" % html.escape(i18n.get("msg_token_invalid", "Enllaç no vàlid")), lang))
        if not edition_open(cfg, ed):
            msg = i18n.get("msg_edition_inactive",
                           "msg_edition_inactive")
            if ed["tancada"]:
                msg = i18n.get("msg_edition_closed", "msg_edition_closed")
            return respond(environ, start_response, "200 OK",
                           page_html(msg, "<h1>%s</h1><p>%s</p>" % (
                               html.escape(ed["nom"]), html.escape(msg)), lang))
        include_geo = ed["mode_geo"] in ("soft", "hard")
        geo_js = GEO_JS if include_geo else ""
        if not works:
            return respond(environ, start_response, "200 OK",
                           page_html(i18n.get("msg_no_works", ""),
                                     "<p>%s</p>" % html.escape(i18n.get("msg_no_works", "")), lang))
        device = get_device_id(environ, cfg)
        csrf = csrf_token(secret_key(cfg), device)
        conn.execute(
            "INSERT INTO visites (edicio_id, dispositiu_hash, ts) VALUES (?,?,?)",
            (ed["id"], device_hash(secret_key(cfg), device), int(time.time())))
        conn.commit()
        note = i18n.get("vote_note_mbl", "")
        conditions = ""
        if cfg.getboolean("edicio", "mostrar_condicions", fallback=False):
            conditions = i18n.get("vote_conditions", "")
        body = make_vote_form(ed, works, lang, token, csrf, include_geo, geo_js,
                              note=note, conditions=conditions, base=base)
        return respond(environ, start_response, "200 OK",
                       page_html(i18n.get("vote_header", "Vot"),
                                 body, lang),
                       extra_headers=[set_device_cookie(cfg, device, (base or "") + "/")])
    finally:
        conn.close()


def get_device_id(environ, cfg):
    cookies = parse_cookies(environ.get("HTTP_COOKIE", ""))
    name = cfg.get("general", "cookie_name", fallback="vid")
    dev = cookies.get(name)
    if dev:
        return dev
    dev = secrets.token_hex(16)
    return dev


def set_device_cookie(cfg, device_id, path="/"):
    name = cfg.get("general", "cookie_name", fallback="vid")
    maxage = 60 * 60 * 24 * 30
    secure = "; Secure" if cfg.getboolean("general", "ssl", fallback=True) else ""
    return ("Set-Cookie", "%s=%s; Path=%s; HttpOnly; SameSite=Lax; Max-Age=%d%s"
            % (name, device_id, path, maxage, secure))


def parse_cookies(s):
    out = {}
    for part in s.split(";"):
        if "=" in part:
            k, v = part.strip().split("=", 1)
            out[k] = v
    return out


def submit_vote(environ, start_response, token):
    cfg = load_config()
    conn = connect(cfg)
    try:
        lang = pick_lang(environ)
        i18n = get_i18n(lang)
        if rate_limited(environ, cfg):
            return respond(environ, start_response, "429 Too Many Requests",
                           page_html(i18n.get("msg_rate_limited", ""),
                                     "<p>%s</p>" % html.escape(i18n.get("msg_rate_limited", "")), lang))
        ed, works = get_edition_and_works(conn, token)
        if ed is None or not edition_open(cfg, ed):
            return respond(environ, start_response, "400 Bad Request",
                           page_html(i18n.get("msg_edition_inactive", ""),
                                     "<p>%s</p>" % html.escape(i18n.get("msg_edition_inactive", "")), lang))
        body = read_body(environ)
        if body is None:
            return respond(environ, start_response, "413 Payload Too Large", "413",
                           content_type="text/plain")
        fields = urllib.parse.parse_qs(body.decode("utf-8", "replace"))
        obra_s = fields.get("obra", [""])[0]
        csrf_s = fields.get("csrft", [""])[0]
        geo_s = fields.get("geo", ["none"])[0]
        try:
            obra_num = int(obra_s)
        except ValueError:
            obra_num = None
        device = get_device_id(environ, cfg)
        if not hmac.compare_digest(csrf_s, csrf_token(secret_key(cfg), device)):
            return respond(environ, start_response, "403 Forbidden",
                           page_html("403", "<p>403</p>", lang))
        obra = next((w for w in works if w["numero"] == obra_num), None)
        if obra is None:
            return respond(environ, start_response, "400 Bad Request",
                           page_html(i18n.get("msg_invalid_obra", ""),
                                     "<p>%s</p>" % html.escape(i18n.get("msg_invalid_obra", "")), lang))
        geo_estat = "none"
        geo_dist = None
        if ed["mode_geo"] != "off":
            if geo_s.startswith("ok;"):
                parts = geo_s.split(";")
                try:
                    lat, lon = float(parts[1]), float(parts[2])
                except (IndexError, ValueError):
                    lat = lon = None
                if lat is not None and ed["lat"] and ed["lon"] and ed["radi"]:
                    geo_dist = haversine_m(lat, lon, ed["lat"], ed["lon"])
                    geo_estat = "ok" if geo_dist <= ed["radi"] else "out"
                else:
                    geo_estat = "out"
            else:
                geo_estat = "none"
        if ed["mode_geo"] == "hard" and geo_estat != "ok":
            if geo_dist is not None:
                msg = i18n.get("geo_error_hard_fmt", "") % (ed["radi"], fmt_dist(geo_dist))
            else:
                msg = i18n.get("geo_error_hard", "")
            return respond(environ, start_response, "403 Forbidden",
                           page_html(i18n.get("msg_geo_blocked", ""),
                                     "<p>%s</p>" % html.escape(msg), lang))
        devhash = device_hash(secret_key(cfg), device)
        ipuhash = ip_ua_hash(secret_key(cfg), environ)
        vot_limit = ed["vot_limit"] or 0
        # Finestra de re-vot en minuts; només té sentit en mode proves
        # (vot_limit = 0). En producció ni tan sols es consulta.
        revote_min = cfg.getint("edicio", "revote_minutes", fallback=0)

        # Hi ha un vot previ d'aquest dispositiu en aquesta edició?
        # Capa 1: cookie `vid` (dispositiu_hash).
        # Capa 2: IP + User-Agent, per atrapar incògnit / cookies netejades
        #         des del mateix navegador.
        prev_cookie = conn.execute(
            "SELECT obra_id, ts FROM vots "
            "WHERE edicio_id=? AND dispositiu_hash=? LIMIT 1",
            (ed["id"], devhash)).fetchone()
        prev_ipua = None
        if ipuhash:
            prev_ipua = conn.execute(
                "SELECT obra_id, ts FROM vots "
                "WHERE edicio_id=? AND ip_ua_hash=? AND ip_ua_hash!='' LIMIT 1",
                (ed["id"], ipuhash)).fetchone()
        prev = prev_cookie or prev_ipua
        repetit = prev is not None

        if vot_limit > 0 and prev is not None:
            # Mode producció: un sol vot per dispositiu i edició. S'avisa l'usuari
            # amb el número d'obra i la data/hora del vot previ.
            obra_prev = conn.execute(
                "SELECT numero FROM obres WHERE id=?",
                (prev["obra_id"],)).fetchone()
            num_prev = obra_prev["numero"] if obra_prev else "?"
            prev_txt = time.strftime("%d/%m/%Y a les %H:%M",
                                     time.localtime(prev["ts"]))
            cos = "<p>%s</p><p class=\"note\">%s</p>" % (
                html.escape(i18n.get("msg_vote_already_fmt",
                                     "Ja vas votar l'obra %s el %s.") % (num_prev, prev_txt)),
                html.escape(i18n.get("msg_vote_only_one_per_device",
                                     "Només es permet un vot per dispositiu.")))
            return respond(environ, start_response, "200 OK",
                           page_html(i18n.get("msg_vote_repeat", ""), cos, lang),
                           extra_headers=[set_device_cookie(
                               cfg, device, (app_base(environ) or "") + "/")])

        if vot_limit == 0 and revote_min > 0 and prev_cookie is not None:
            # Mode proves amb finestra: evita doble clic involuntari.
            cutoff = int(time.time()) - revote_min * 60
            recent = conn.execute(
                "SELECT COUNT(*) AS n FROM vots WHERE edicio_id=? AND obra_id=?"
                " AND dispositiu_hash=? AND ts>?",
                (ed["id"], obra["id"], devhash, cutoff)).fetchone()["n"]
            if recent > 0:
                wait = i18n.get("msg_vote_repeat_wait", "") % revote_min
                return respond(environ, start_response, "200 OK",
                               page_html(i18n.get("msg_vote_repeat", ""),
                                         "<p>%s</p>" % html.escape(wait), lang))

        ts = int(time.time())
        sig = hmac_sig(secret_key(cfg), (ed["id"], obra["id"], devhash, ts))
        # En producció, la UNIQUE (edicio_id, dispositiu_hash) impedeix inserir
        # dues files; en mode proves (vot_limit=0) INSERT OR REPLACE substitueix
        # el vot anterior del mateix dispositiu.
        conn.execute(
            "INSERT OR REPLACE INTO vots (edicio_id,obra_id,dispositiu_hash,"
            "ip_ua_hash,geo_estat,signatura,ts,paper)"
            " VALUES (?,?,?,?,?,?,?,0)",
            (ed["id"], obra["id"], devhash, ipuhash, geo_estat, sig, ts))
        conn.commit()

        if vot_limit == 0 and repetit:
            missatge = i18n.get("msg_vote_again", "")
        else:
            missatge = i18n.get("msg_vote_ok", "")
        cos = "<p>%s</p>" % html.escape(missatge)
        cookies = [set_device_cookie(cfg, device, (app_base(environ) or "") + "/")]
        return respond(environ, start_response, "200 OK",
                       page_html(missatge, cos, lang),
                       extra_headers=cookies)
    finally:
        conn.close()


# -------------------------------------------------------------- admin

ADMIN_SESSION_TTL = 60 * 60 * 4  # 4 h (també validat server-side)


def make_admin_session(cfg):
    """Cookie de sessió: HMAC(key, ("admin", ts)) + timestamp, amb caducitat server-side."""
    ts = int(time.time())
    sig = hmac_sig(admin_key(cfg), ("admin", ts))
    return "%s:%d" % (sig, ts)


def admin_session_valid(cfg, value):
    if not value or ":" not in value:
        return False
    sig, _, ts_s = value.rpartition(":")
    try:
        ts = int(ts_s)
    except ValueError:
        return False
    expect = hmac_sig(admin_key(cfg), ("admin", ts))
    if not hmac.compare_digest(sig, expect):
        return False
    return 0 <= time.time() - ts <= ADMIN_SESSION_TTL


def admin_csrf_token(cfg, session_value):
    return hmac_sig(admin_key(cfg), ("admin-csrf", session_value))


def admin_ok(environ, cfg):
    cookies = parse_cookies(environ.get("HTTP_COOKIE", ""))
    return admin_session_valid(cfg, cookies.get("admin", ""))


def admin_login_form(lang, base=""):
    i18n = get_i18n(lang)
    body = ("<h1>%s</h1>"
            "<form method=\"post\" action=\"%s/admin/login\">"
            "<label>%s</label> <input type=\"password\" name=\"pass\" autocomplete=\"current-password\">"
            "<button type=\"submit\">%s</button>"
            "</form>" % (html.escape(i18n.get("app_name", "Admin")),
                         html.escape(base, quote=True),
                         html.escape(i18n.get("admin_pass", "Contrasenya")),
                         html.escape(i18n.get("btn_login", "Entra"))))
    return page_html(i18n.get("app_name", "Admin"), body, lang)


def admin_handle(environ, start_response, sub="", base=""):
    cfg = load_config()
    lang = pick_lang(environ)
    i18n = get_i18n(lang)
    if not admin_ok(environ, cfg):
        return respond(environ, start_response, "401 Unauthorized",
                       admin_login_form(lang, base))
    conn = connect(cfg)
    try:
        ed = conn.execute("SELECT * FROM edicions ORDER BY id LIMIT 1").fetchone()
        ed_id = ed["id"] if ed is not None else None
        if sub == "stat":
            # Recompte privat. Cap dada publica: nomes l'administrador hi accedeix
            # (admin_ok) i, a mesura que la votacio esta oberta, el resultat no es
            # publica enlloc per no condicionar la votacio de la resta.
            rows = conn.execute(
                "SELECT o.numero,o.titol,o.autor,COUNT(v.id) AS v "
                "FROM obres o LEFT JOIN vots v ON v.obra_id=o.id "
                "WHERE o.edicio_id=? "
                "GROUP BY o.id ORDER BY v DESC, o.numero", (ed_id,)).fetchall()
            total = sum(r["v"] for r in rows)
            amb_vots = sum(1 for r in rows if r["v"] > 0)
            maxv = rows[0]["v"] if rows else 0
            darrer = conn.execute(
                "SELECT MAX(ts) AS t FROM vots WHERE edicio_id=?", (ed_id,)).fetchone()["t"]
            darrer_txt = "—" if not darrer else time.strftime(
                "%d/%m/%Y %H:%M", time.localtime(darrer))
            if ed is not None and ed["tancada"]:
                estat = i18n.get("admin_state_closed", "Votació tancada")
            elif ed is not None and edition_open(cfg, ed):
                estat = i18n.get("admin_state_open", "Votació oberta")
            else:
                estat = i18n.get("admin_state_out", "Fora de termini")
            if estat == i18n.get("admin_state_closed", "Votació tancada"):
                body_estat = ("<p class=\"note\">%s</p>" % html.escape(estat))
            else:
                body_estat = ""
            enllaç = "<p class=\"toplink\"><a href=\"%s/admin/\">&#8592; %s</a></p>" % (
                html.escape(base, quote=True), html.escape(i18n.get("btn_back", "Torna")))
            resument = [("sum", [(str(total), i18n.get("admin_sum_total", "Vots registrats")),
                                 ("%d/%d" % (amb_vots, len(rows)),
                                  i18n.get("admin_sum_works", "Obres amb vots")),
                                 (str(len(rows) - amb_vots), i18n.get("admin_sum_zero", "Sense vots")),
                                 (darrer_txt, i18n.get("admin_sum_last", "Darrer vot")),
                                 (i18n.get("mode_" + (ed["mode"] if ed is not None else "votacio"),
                                           "Mode"), i18n.get("admin_sum_mode", "Mode"))])]
            body = ["<h1>%s</h1>" % html.escape(i18n.get("admin_stat_title", "Recompte")), enllaç]
            body.append("<div class=\"sum\">" + "".join(
                "<div><b>%s</b><span>%s</span></div>" % (html.escape(v), html.escape(l))
                for v, l in resument[0][1]) + "</div>")
            if total == 0:
                body.append("<p class=\"note\">%s</p>"
                            % html.escape(i18n.get("admin_no_votes", "Encara no hi ha cap vot.")))
            elif maxv > 0:
                caps = [r for r in rows if r["v"] == maxv]
                if len(caps) > 1:
                    body.append("<p class=\"note\">%s</p>" % html.escape(
                        i18n.get("admin_tie_fmt",
                                 "Empaten %d obres amb %d vots: cal decidir com es resol l'empat.")
                        % (len(caps), maxv)))
            body.append("<table class=\"tally\"><thead><tr><th class=\"c-n\">%s</th>"
                        "<th>%s</th><th class=\"c-v\">%s</th></tr></thead><tbody>" % (
                            html.escape(i18n.get("admin_num", "Núm.")),
                            html.escape(i18n.get("admin_obra", "Obra")),
                            html.escape(i18n.get("admin_count", "Vots"))))
            for r in rows:
                pct = 0 if maxv <= 0 else int(round(100.0 * r["v"] / maxv))
                lead = maxv > 0 and r["v"] == maxv
                body.append(
                    "<tr%s><td class=\"c-n\">%d%s</td><td>%s<span class=\"t-aut\">%s</span>"
                    "<span class=\"bar\"><i style=\"width:%d%%\"></i></span></td>"
                    "<td class=\"c-v\">%d</td></tr>" % (
                        " class=\"lead\"" if lead else "", r["numero"],
                        ("<span class=\"tag\">%s</span>" % html.escape(
                            i18n.get("admin_lead", "més votada"))) if lead else "",
                        html.escape(r["titol"] or ""),
                        html.escape(r["autor"] or ""), pct, r["v"]))
            body.append("</tbody></table>" + body_estat)
            body.append("<p class=\"toplink\"><a href=\"%s/admin/\">&#8592; %s</a></p>" % (
                html.escape(base, quote=True), html.escape(i18n.get("btn_back", "Torna"))))
            return respond(environ, start_response, "200 OK",
                           page_html("admin", "".join(body), lang))
        if sub == "obres":
            # Catàleg privat: número i títol de cada obra, per posar-los al costat
            # de les fotografies a l'exposició i poder-los imprimir. L'AUTOR no
            # apareix aquí: és anònim fins a l'entrega de premis. L'únic lloc on
            # surt és el CSV del jurat (/admin/export).
            rows = conn.execute(
                "SELECT o.numero,o.titol,COUNT(v.id) AS v "
                "FROM obres o LEFT JOIN vots v ON v.obra_id=o.id "
                "WHERE o.edicio_id=? GROUP BY o.id ORDER BY o.numero", (ed_id,)).fetchall()
            body = ["<h1>%s</h1>" % html.escape(i18n.get("admin_obres_title", "Llista d'obres")),
                    "<p class=\"toplink\"><a href=\"%s/admin/\">&#8592; %s</a></p>" % (
                        html.escape(base, quote=True), html.escape(i18n.get("btn_back", "Torna"))),
                    "<p class=\"note\">%s</p>" % html.escape(i18n.get(
                        "admin_obres_note",
                        "L'autor de cada fotografia no apareix en aquesta llista ni al "
                        "formulari de votació: és anònim fins a l'entrega de premis. "
                        "El CSV del jurat sí que l'inclou.")),
                    "<p><button type=\"button\" onclick=\"window.print()\">%s</button></p>"
                    % html.escape(i18n.get("btn_print", "Imprimeix la llista")),
                    "<table class=\"tally\"><thead><tr><th class=\"c-n\">%s</th><th>%s</th>"
                    "<th class=\"c-v\">%s</th></tr></thead><tbody>" % (
                        html.escape(i18n.get("admin_num", "Núm.")),
                        html.escape(i18n.get("admin_obra", "Obra")),
                        html.escape(i18n.get("admin_count", "Vots")))]
            for r in rows:
                body.append("<tr><td class=\"c-n\">%d</td><td>%s</td><td class=\"c-v\">%d</td></tr>"
                            % (r["numero"], html.escape(r["titol"] or ""), r["v"]))
            body.append("</tbody></table>")
            body.append("<p class=\"toplink\"><a href=\"%s/admin/\">&#8592; %s</a></p>" % (
                html.escape(base, quote=True), html.escape(i18n.get("btn_back", "Torna"))))
            return respond(environ, start_response, "200 OK",
                           page_html("admin", "".join(body), lang))
        if sub == "visites":
            total = conn.execute(
                "SELECT COUNT(*) AS n FROM visites WHERE edicio_id=?", (ed_id,)).fetchone()["n"]
            unics = conn.execute(
                "SELECT COUNT(DISTINCT dispositiu_hash) AS n FROM visites WHERE edicio_id=?",
                (ed_id,)).fetchone()["n"]
            rows = conn.execute(
                "SELECT datetime(ts,'unixepoch','localtime') AS d, COUNT(*) AS n "
                "FROM visites WHERE edicio_id=? GROUP BY strftime('%Y-%m-%d', datetime(ts,'unixepoch','localtime')) "
                "ORDER BY d DESC LIMIT 30", (ed_id,)).fetchall()
            body = ("<h1>%s</h1><p>%s: <b>%d</b> · %s: <b>%d</b></p>"
                    "<table border=\"1\" cellpadding=\"6\" cellspacing=\"0\"><tr><th>%s</th><th>%s</th></tr>"
                    % (html.escape(i18n.get("admin_visits_title", "Visites via QR")),
                       html.escape(i18n.get("admin_visits_total", "Visites")), total,
                       html.escape(i18n.get("admin_visits_uniq", "Dispositius únics")), unics,
                       html.escape(i18n.get("admin_visits_day", "Dia")),
                       html.escape(i18n.get("admin_visits_count", "Visites"))))
            for r in rows:
                body += "<tr><td>%s</td><td>%d</td></tr>" % (html.escape(r["d"]), r["n"])
            body += "</table><p><a href=\"%s/admin/\">↩</a></p>" % html.escape(base, quote=True)
            return respond(environ, start_response, "200 OK", page_html("admin", body, lang))
        if sub == "tancar" and environ.get("REQUEST_METHOD") == "POST":
            cookies = parse_cookies(environ.get("HTTP_COOKIE", ""))
            body = read_body(environ)
            if body is None:
                return respond(environ, start_response, "413 Payload Too Large", "413",
                               content_type="text/plain")
            fields = urllib.parse.parse_qs(body.decode("utf-8", "replace"))
            if not hmac.compare_digest(fields.get("csrft", [""])[0],
                                       admin_csrf_token(cfg, cookies.get("admin", ""))):
                return respond(environ, start_response, "403 Forbidden",
                               page_html("403", "<p>403</p>", lang))
            conn.execute("UPDATE edicions SET tancada=1, tancada_a=datetime('now')")
            conn.commit()
            body = "<p>%s</p><p><a href=\"%s/admin/\">↩</a></p>" % (
                html.escape(i18n.get("admin_closed", "Votació tancada")),
                html.escape(base, quote=True))
            return respond(environ, start_response, "200 OK", page_html("admin", body, lang))
        if sub == "export":
            rows = conn.execute(
                "SELECT e.nom AS edicio,o.numero,o.titol,o.autor,v.geo_estat,v.ts,v.signatura,v.paper "
                "FROM vots v JOIN edicions e ON e.id=v.edicio_id JOIN obres o ON o.id=v.obra_id "
                "ORDER BY v.ts").fetchall()
            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow(["edicio", "obra", "titol", "autor", "geo", "ts", "paper", "signatura"])
            for r in rows:
                writer.writerow([r["edicio"], r["numero"], r["titol"] or "",
                                 r["autor"] or "", r["geo_estat"], r["ts"], r["paper"], r["signatura"]])
            data = buf.getvalue().encode("utf-8")
            digest = hashlib.sha256(data).hexdigest()
            return respond(environ, start_response, "200 OK",
                           data, content_type="text/csv; charset=utf-8",
                           extra_headers=[
                               ("Content-Disposition", 'attachment; filename="vots.csv"'),
                               ("X-Content-SHA256", digest)])
        mode = ed["mode"] if ed is not None else "votacio"
        recordatori = ("<p class=\"banner-test\"><strong>%s</strong> %s</p>" % (
            html.escape(i18n.get("mode_test_tag", "MODE PROVES")),
            html.escape(i18n.get("mode_test_admin",
                                 "Ara mateix el formulari és de proves. Abans del dia "
                                 "de la votació posa mode = votacio al config i reinicia.")))
            if mode == "proves" else "")
        body = (
            "<h1>%s</h1>%s"
            "<p><a href=\"%s/admin/stat\">%s</a> · "
            "<a href=\"%s/admin/obres\">%s</a> · "
            "<a href=\"%s/admin/visites\">%s</a> · "
            "<a href=\"%s/admin/export\">%s (CSV)</a></p>"
            "<form method=\"post\" action=\"%s/admin/tancar\">"
            "<input type=\"hidden\" name=\"csrft\" value=\"%s\">"
            "<button type=\"submit\" onclick=\"return confirm('%s')\">%s</button></form>"
            "<p><a href=\"%s/admin/logout\">%s</a></p>"
            % (html.escape(i18n.get("admin_dashboard", "Admin")), recordatori,
               html.escape(base, quote=True),
               html.escape(i18n.get("admin_stat", "Recompte en viu")),
               html.escape(base, quote=True),
               html.escape(i18n.get("admin_obres_title", "Llista d'obres")),
               html.escape(base, quote=True),
               html.escape(i18n.get("admin_visits_title", "Visites via QR")),
               html.escape(base, quote=True),
               html.escape(i18n.get("btn_export", "Exporta")),
               html.escape(base, quote=True),
               html.escape(admin_csrf_token(cfg, parse_cookies(
                   environ.get("HTTP_COOKIE", "")).get("admin", ""))),
               html.escape(i18n.get("close_confirm", "Segur que vols tancar la votació?")),
               html.escape(i18n.get("btn_close", "Tanca la votació")),
               html.escape(base, quote=True),
               html.escape(i18n.get("btn_logout", "Surt"))))
        return respond(environ, start_response, "200 OK", page_html("admin", body, lang))
    finally:
        conn.close()


def admin_login(environ, start_response, base=""):
    cfg = load_config()
    lang = pick_lang(environ)
    i18n = get_i18n(lang)
    if environ.get("REQUEST_METHOD") == "POST":
        if rate_limited(environ, cfg, limit=10, bucket="admin:"):
            return respond(environ, start_response, "429 Too Many Requests",
                           page_html(i18n.get("msg_rate_limited", ""),
                                     "<p>%s</p>" % html.escape(i18n.get("msg_rate_limited", "")), lang))
        body = read_body(environ)
        if body is None:
            return respond(environ, start_response, "413 Payload Too Large", "413",
                           content_type="text/plain")
        fields = urllib.parse.parse_qs(body.decode("utf-8", "replace"))
        if hmac.compare_digest(fields.get("pass", [""])[0], admin_key(cfg)):
            tok = make_admin_session(cfg)
            exp = ADMIN_SESSION_TTL
            secure = "; Secure" if cfg.getboolean("general", "ssl", fallback=True) else ""
            return respond(environ, start_response, "302 Found", "",
                           extra_headers=[
                                ("Location", base + "/admin/"),
                               ("Set-Cookie", "admin=%s; Path=/; HttpOnly; SameSite=Lax; Max-Age=%d%s" % (tok, exp, secure))])
        return respond(environ, start_response, "401 Unauthorized", admin_login_form(lang, base))
    return respond(environ, start_response, "200 OK", admin_login_form(lang, base))


def admin_logout(environ, start_response, base=""):
    return respond(environ, start_response, "302 Found", "",
                   extra_headers=[("Location", base + "/admin/"),
                                  ("Set-Cookie", "admin=; Path=/; Max-Age=0")])


# ---------------------------------------------------------------- wsgi

def application(environ, start_response):
    path = environ.get("PATH_INFO", "/")
    method = environ.get("REQUEST_METHOD", "GET")
    base = app_base(environ)
    if path.startswith("/v/"):
        token = path[3:]
        if method == "GET":
            return vote_page(environ, start_response, token, base)
        if method == "POST":
            return submit_vote(environ, start_response, token)
        return respond(environ, start_response, "405 Method Not Allowed", "405")
    if path == "/admin/login":
        return admin_login(environ, start_response, base)
    if path == "/admin/logout":
        return admin_logout(environ, start_response, base)
    if path.startswith("/admin/"):
        sub = path[len("/admin/"):]
        return admin_handle(environ, start_response, sub, base)
    if path == "/admin" or path == "/admin/":
        return admin_handle(environ, start_response, "", base)
    if path == "/health":
        return respond(environ, start_response, "200 OK", "ok", content_type="text/plain")
    return respond(environ, start_response, "404 Not Found", "404")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", sys.argv[1] if len(sys.argv) > 1 else 8010))
    server = make_server("127.0.0.1", port, application)
    print("Votacio M1 a http://127.0.0.1:%d" % port)
    server.serve_forever()