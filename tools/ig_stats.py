#!/usr/bin/env python3
"""Statistiques des Reels (lecture seule) -> ~/studio-local/stats/reels.json, et résumé pour écrire les scénarios suivants.

  python3 tools/ig_stats.py            met à jour puis affiche le tableau
  python3 tools/ig_stats.py --resume   met à jour puis affiche le bilan court ajouté à la consigne de recharge (refill.sh)

Seuls les Reels de plus de 48 h comptent dans le bilan. Rien n'est écrit dans le dépôt (il est public).
"""
import datetime as dt, json, statistics as st, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ig_publish import API, call, load_env  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
OUT = Path.home() / "studio-local/stats/reels.json"
M = "views,reach,likes,comments,shares,saved,ig_reels_avg_watch_time,reels_skip_rate"


def fetch():
    env = load_env(); tok = env["IG_TOKEN"]
    r = call("GET", f"{API}/{env['IG_USER_ID']}/media", {"fields": "id,caption,media_product_type,timestamp,permalink", "limit": 60, "access_token": tok})
    meta = {h.get("media_id"): h for h in json.load(open(REPO / "state.json")).get("history", [])}
    out = []
    for x in r["data"]:
        if x["media_product_type"] != "REELS": continue
        try: ins = call("GET", f"{API}/{x['id']}/insights", {"metric": M, "access_token": tok})
        except SystemExit: continue                                   # un Reel sans statistiques ne bloque pas les autres
        v = {d["name"]: d["values"][0]["value"] for d in ins["data"]}
        h = meta.get(x["id"], {})
        out.append({"id": x["id"], "sujet": h.get("id"), "voix": h.get("voix"), "format": h.get("format"), "titre": (x.get("caption") or "").split("\n")[0][:90], "le": x["timestamp"],
                    "duree": h.get("duration_s"), "url": x["permalink"], "vues": v.get("views", 0), "portee": v.get("reach", 0),
                    "regarde_s": round(v.get("ig_reels_avg_watch_time", 0) / 1000, 1), "skip": v.get("reels_skip_rate"),
                    "likes": v.get("likes", 0), "com": v.get("comments", 0), "partages": v.get("shares", 0), "enreg": v.get("saved", 0)})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    json.dump({"maj": dt.datetime.now().isoformat(timespec="seconds"), "reels": out}, open(OUT, "w"), ensure_ascii=False, indent=1)
    return out


def main():
    R = fetch()
    if "--resume" not in sys.argv:
        for x in R: print(f"{x['le'][:16]} {x['vues']:>5} vues  {x['regarde_s']:>5} s  skip {x['skip']} %  {x['partages']} part.  {x['enreg']} enr.  {x['titre'][:60]}")
        return
    lim = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=48)
    R = [x for x in R if dt.datetime.strptime(x["le"], "%Y-%m-%dT%H:%M:%S%z") < lim and x["le"] >= "2026-11-22" and x["skip"] and x["format"] not in ("schema-auto", "pixel-auto")]
    if len(R) < 4: return
    R.sort(key=lambda x: x["skip"])
    L = lambda x: f"- « {x['titre']} » : {x['skip']} % partis avant 3 s, {x['regarde_s']} s regardées, {x['vues']} vues, {x['partages']} partages, {x['enreg']} enregistrements"
    k = min(5, len(R) // 2)
    print(f"Médiane : {st.median(x['skip'] for x in R):.0f} % partis avant 3 s, {st.median(x['vues'] for x in R):.0f} vues.\n\nLes accroches qui retiennent le mieux :")
    print("\n".join(map(L, R[:k]))); print("\nCelles qui font fuir :"); print("\n".join(map(L, R[-k:])))


if __name__ == "__main__":
    main()
