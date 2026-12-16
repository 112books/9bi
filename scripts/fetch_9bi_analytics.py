#!/usr/bin/env python3
"""
Genera static/stats/analytics.json amb les estadístiques del web per al
dashboard /stats/ (GoatCounter).

Ús:
    export GOATCOUNTER_API_KEY="..."   # GoatCounter → Settings → API key
    python3 scripts/fetch_9bi_analytics.py [--days 365] [--output static/stats/analytics.json]

Adaptat de goatcounter-dashboard (scripts/fetch_goatcounter_analytics.py),
amb:
  - end = demà a /stats/hits i /stats/total (allà el paràmetre és exclusiu:
    amb end=avui el dia d'avui no surt mai) i end = avui a les llistes per dia
  - trànsit directe (ref_scheme "o") etiquetat com a "Directe"
  - zero dependències (standard library, urllib)
"""

import argparse
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone

API = "https://9bi.goatcounter.com/api/v0/stats"

LANGS = {"ca", "es", "en", "fr", "de", "it", "pt"}


def gc_get(token, endpoint, params):
    url = f"{API}/{endpoint}?" + "&".join(f"{k}={v}" for k, v in params.items())
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def extract_lang(path):
    parts = [p for p in path.strip("/").split("/") if p]
    if parts and parts[0] in LANGS:
        return parts[0]
    if len(parts) >= 2 and parts[1] in LANGS:
        return parts[1]
    return None


def extract_section(path):
    if not path:
        return "inici"
    parts = [p for p in path.strip("/").split("/") if p]
    if not parts:
        return "inici"
    # Staging (linuxbcn.codeberg.page/9bi/) prefixa el path amb /9bi/
    if parts[0] == "9bi":
        parts = parts[1:]
    if not parts:
        return "inici"
    idx = 1 if parts[0] in LANGS else 0
    if idx == 0 and len(parts) > 1 and parts[1] in LANGS:
        idx = 2
    section = parts[idx] if idx < len(parts) else "inici"
    if section in ("index.html", "index"):
        section = "inici"
    return section


def norm_items(items):
    out = []
    for item in items:
        name = item.get("name") or item.get("id") or "Desconegut"
        # Directe (ref_scheme "o") o "(unknown)" → etiqueta llegible
        if item.get("ref_scheme") == "o":
            name = "Directe"
        if name in ("(unknown)", ""):
            name = "Desconegut"
        count = item.get("count", 0)
        if count > 0:
            out.append({"name": name, "id": item.get("id", name), "count": count})
    return sorted(out, key=lambda x: x["count"], reverse=True)


def fetch_analytics(token, days=365):
    now = datetime.now(timezone.utc)
    end = now.strftime("%Y-%m-%d")
    start = (now - timedelta(days=days)).strftime("%Y-%m-%d")
    # GoatCounter tracta el paràmetre "end" de dues maneres: a /stats/hits i
    # /stats/total és EXCLUSIU (compara marques de temps senceres, o sigui que
    # end=avui deixa fora el dia d'avui), mentre que a les llistes per dia
    # (browsers, systems, sizes, locations, toprefs) és INCLUSIU. Per això els
    # dies i el total es demanen amb end = demà; la resta, amb end = avui.
    end_dies = (now + timedelta(days=1)).strftime("%Y-%m-%d")
    params = {"start": start, "end": end, "limit": 50}
    params_dies = {"start": start, "end": end_dies, "limit": 50}

    try:
        hits_raw = gc_get(token, "hits", params_dies).get("hits", [])
    except Exception as exc:
        print(f"WARN: GoatCounter hits fetch failed: {exc}", file=sys.stderr)
        hits_raw = []

    by_lang, by_section = {}, {}
    pages_daily, sections_daily = {}, {}
    total, hits_by_day, hits_pages = 0, {}, {}

    for path_item in hits_raw:
        path = path_item.get("path", "")
        lang = extract_lang(path)
        section = extract_section(path)
        path_total = 0
        for stat in path_item.get("stats", []):
            d = (stat.get("day") or "")[:10]
            count = stat.get("daily", 0)
            if not count:
                continue
            total += count
            path_total += count
            if lang:
                by_lang[lang] = by_lang.get(lang, 0) + count
            by_section[section] = by_section.get(section, 0) + count
            if d:
                hits_by_day[d] = hits_by_day.get(d, 0) + count
                if path not in pages_daily:
                    pages_daily[path] = {}
                pages_daily[path][d] = pages_daily[path].get(d, 0) + count
                if section not in sections_daily:
                    sections_daily[section] = {}
                sections_daily[section][d] = sections_daily[section].get(d, 0) + count
        if path_total > 0:
            hits_pages[path] = hits_pages.get(path, 0) + path_total

    hits_by_day_list = [{"date": k, "count": v} for k, v in sorted(hits_by_day.items())]
    hits_top = sorted(
        [{"path": k, "count": v} for k, v in hits_pages.items()],
        key=lambda x: x["count"], reverse=True,
    )[:30]

    def safe(endpoint):
        try:
            return norm_items(gc_get(token, endpoint, params).get("stats", []))
        except Exception as exc:
            print(f"WARN: {endpoint} failed: {exc}", file=sys.stderr)
            return []

    total_data = {}
    try:
        total_data = gc_get(token, "total", {"start": start, "end": end_dies}) or {}
    except Exception as exc:
        print(f"WARN: /stats/total failed: {exc}", file=sys.stderr)

    # Total "oficial" de GoatCounter per al període. Sense això, el total era
    # la suma de les pàgines retornades per /stats/hits (límit 50) i quedava
    # per sota del que mostra el tauler (159 vs >200).
    total_oficial = total_data.get("total")
    if not isinstance(total_oficial, int) or total_oficial <= 0:
        total_oficial = total

    # Dies amb dades: /stats/total els dona per a TOT el web. Amb /stats/hits
    # (limitat a 50 pàgines) la suma per dia quedava curta i no quadrava amb
    # el total (159 vs 166). Si el total endpoint falla, emprem la dels hits.
    dies_total = []
    for stat in total_data.get("stats", []):
        d = (stat.get("day") or "")[:10]
        c = stat.get("daily", 0)
        if d and c:
            dies_total.append({"date": d, "count": c})
    dies_total.sort(key=lambda x: x["date"])
    if not dies_total:
        dies_total = hits_by_day_list

    return {
        "generated": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "period": {"start": start, "end": end},
        "total": total_oficial,
        "total_unique": total_data.get("total_unique", 0),
        "hits_by_day": dies_total,
        "hits": hits_top,
        "by_lang": by_lang,
        "by_section": by_section,
        "pages_daily": {k: dict(sorted(v.items())) for k, v in pages_daily.items()},
        "sections_daily": {k: dict(sorted(v.items())) for k, v in sections_daily.items()},
        "browsers": safe("browsers"),
        "systems": safe("systems"),
        "sizes": safe("sizes"),
        "locations": safe("locations"),
        "refs": safe("toprefs"),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--days", type=int, default=365)
    ap.add_argument("--output", default="static/stats/analytics.json")
    args = ap.parse_args()

    token = os.environ.get("GOATCOUNTER_API_KEY")
    if not token:
        print("Falta GOATCOUNTER_API_KEY (GoatCounter → Settings → API key).", file=sys.stderr)
        return 1

    data = fetch_analytics(token, days=args.days)
    if not (data["total"] > 0 and data["hits_by_day"] and data["hits"]):
        print("AVÍS: GoatCounter no ha retornat dades; es conserva "
              f"{args.output} tal com estava.", file=sys.stderr)
        return 0
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✓ {args.output}: total={data['total']} · {len(data['hits'])} pàgines · {len(data['hits_by_day'])} dies")
    return 0


if __name__ == "__main__":
    sys.exit(main())