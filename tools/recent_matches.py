"""List finished cricket matches of the last days with their result, to pick a good one for a sample replay.
python tools/recent_matches.py DAYS OUT.json"""
import datetime as dt
import json
import sys

from live import espn


def main(days, out):
    leagues = sorted({str(m[0]) for m in espn.matches(extra=True) if m[0]})
    today = dt.datetime.now(dt.timezone.utc).date()
    found, seen = [], set()
    for lg in leagues:
        for k in range(1, days + 1):
            try:
                j = espn._get(espn.SCOREBOARD.format(league=lg), dates=f"{today - dt.timedelta(days=k):%Y%m%d}")
            except Exception:
                continue
            for ev in j.get("events") or []:
                if ev.get("id") in seen:
                    continue
                seen.add(ev.get("id"))
                st = (ev.get("status") or {}).get("type") or {}
                if st.get("state") != "post":
                    continue
                comp = (ev.get("competitions") or [{}])[0]
                found.append({"league": lg, "event": str(ev.get("id")), "name": ev.get("name"), "date": ev.get("date"),
                              "tournament": espn.LEAGUE_NAMES.get(lg, ""),
                              "result": st.get("detail") or comp.get("status", {}).get("summary") or "",
                              "note": " | ".join(n.get("headline", "") for n in comp.get("notes") or []),
                              "scores": [(c.get("team", {}).get("displayName"), c.get("score")) for c in comp.get("competitors") or []]})
    json.dump(found, open(out, "w"), indent=1)
    for f in found:
        print(f["league"], f["event"], f["name"], "|", f["note"] or f["result"], "|", f["scores"])


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2])
