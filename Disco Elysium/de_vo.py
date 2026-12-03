"""
Disco Elysium voice-over extractor: list / export a character's VO clips and map them to dialogue text.

Usage (needs: pip install UnityPy):
    python -I de_vo.py measurehead                      # CSV only
    python -I de_vo.py measurehead --audio              # CSV + .wav files
    python -I de_vo.py kim-kitsuragi --out D:/out/kim   # any character slug
    python -I de_vo.py --list                           # list all character slugs with VO bundles

<slug> = the speaker part of the bundle name: <conversation>_<slug>_assets_all_<hash>.bundle
"""
import argparse, csv, json, os, re, sys, collections

GAME = r"D:\Games\DiscoElysium"


def paths(game):
    data = os.path.join(game, "Disco Elysium_Data")
    bundles = os.path.join(data, "StreamingAssets", "aa", "StandaloneWindows64")
    return data, bundles


def fields(o):
    return {x["title"]: x["value"] for x in o["fields"]}


def load_db(bundles, cache):
    """Dialogue database (Pixel Crushers DialogueDatabase) lives in dialoguebundle_*.bundle."""
    import UnityPy
    if os.path.exists(cache):
        return json.load(open(cache, encoding="utf-8"))
    f = next(x for x in os.listdir(bundles) if x.startswith("dialoguebundle_"))
    for obj in UnityPy.load(os.path.join(bundles, f)).objects:
        if obj.type.name == "MonoBehaviour":
            t = obj.read_typetree()
            if "conversations" in t:
                json.dump(t, open(cache, "w", encoding="utf-8"), ensure_ascii=False)
                return t
    sys.exit("dialogue database not found")


def articy_lookup(raw, name):
    """VO table in sharedassets1.assets: records of <name> <articyId> <bundle> <path>.
    Alternate clips ('alternative-N-...') are nested after their parent record."""
    i = raw.find(b"\x00" + name.encode() + b"\x00")
    if i < 0:
        return None
    i += 1
    if name.startswith("alternative-"):
        ids = re.findall(rb"\x12\x00\x00\x00(0x[0-9A-F]{16})", raw[max(0, i - 800):i])
        return ids[-1].decode() if ids else None
    m = re.match(rb".{0,8}?\x12\x00\x00\x00(0x[0-9A-F]{16})", raw[i + len(name) + 1:i + len(name) + 40], re.S)
    return m.group(1).decode() if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--game", default=GAME)
    ap.add_argument("--out")
    ap.add_argument("--audio", action="store_true", help="also export .wav files")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    data, bundles = paths(a.game)
    rx = re.compile(r"^(.+?)_(.+)_assets_all_[0-9a-f]{32}\.bundle$")

    if a.list:
        c = collections.Counter(m.group(2) for f in os.listdir(bundles) if (m := rx.match(f)))
        for s, n in sorted(c.items()):
            print(f"{n:4d}  {s}")
        return
    if not a.slug:
        ap.error("slug required")

    import UnityPy
    out = a.out or os.path.join(a.game, f"{a.slug}_VO")
    os.makedirs(out, exist_ok=True)
    mine = sorted(f for f in os.listdir(bundles) if (m := rx.match(f)) and m.group(2) == a.slug)
    print(len(mine), "bundles:", *mine, sep="\n  ")

    db = load_db(bundles, os.path.join(out, "_dialogue_db_cache.json"))
    actors = {str(x["id"]): fields(x).get("Name") for x in db["actors"]}
    conv_title = {c["id"]: fields(c).get("Title") for c in db["conversations"]}
    by_articy = {fields(e).get("Articy Id"): e for c in db["conversations"] for e in c["dialogueEntries"]}
    raw = open(os.path.join(data, "sharedassets1.assets"), "rb").read()

    rows = []
    for b in mine:
        for obj in UnityPy.load(os.path.join(bundles, b)).objects:
            if obj.type.name != "AudioClip":
                continue
            d = obj.read()
            name = d.m_Name
            if a.audio:
                for _, wav in d.samples.items():
                    open(os.path.join(out, name + ".wav"), "wb").write(wav)
            r = dict(clip=name + ".wav", seconds=round(d.m_Length, 1), speaker="", conversation="",
                     entry_id="", articy_id="", text="", plays_when="", note="", bundle=b)
            art = articy_lookup(raw, name)
            e = by_articy.get(art) if art else None
            if not e:
                r["note"] = "Not in game VO table (cut/unused or SFX); no text"
                rows.append(r)
                continue
            ef = fields(e)
            r.update(speaker=actors.get(ef.get("Actor"), "?"), conversation=conv_title.get(e["conversationID"]),
                     entry_id=e["id"], articy_id=art)
            m = re.match(r"alternative-(\d+)-", name)
            if m:
                k = int(m.group(1)) + 1
                r.update(text=ef.get(f"Alternate{k}", ""), plays_when=ef.get(f"Condition{k}", ""),
                         note=f"Alternate version of entry {e['id']}")
            else:
                r["text"] = ef.get("Dialogue Text", "")
            rows.append(r)

    rows.sort(key=lambda r: (r["conversation"] == "", r["conversation"], int(r["entry_id"] or 0), r["clip"]))
    csv_path = os.path.join(out, f"{a.slug}_lines.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} clips -> {csv_path}")
    print(collections.Counter(r["speaker"] or "(no text)" for r in rows))


if __name__ == "__main__":
    main()
