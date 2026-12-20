"""Check that the published map, still album, shot table and offline export agree."""
import base64
import gzip
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
from manifest import ROOT, WEB, CONFIG, manifest
from pack import build, read

def load(name):
    return json.loads(read(WEB/"data"/name))

def ensure(ok, detail):
    if not ok:
        raise ValueError(detail)

def check():
    ensure(len(CONFIG)==30,"Asset count")
    ensure({f.name for f in (WEB/"data").iterdir()}=={p for p,_ in CONFIG.values()},"Asset list")
    ensure(manifest()==read(WEB/"src/manifest.js"),"Rebuild manifest")
    for file,kind in CONFIG.values():
        data = (WEB/"data"/file).read_bytes()
        if kind=="gzip":
            raw=gzip.decompress(data)
            ensure(len(raw)>0,file)
        if kind=="webp":
            ensure(data[:4]==b"RIFF" and data[8:12]==b"WEBP",file)
        if kind=="png":
            ensure(data[:8]==b"\x89PNG\r\n\x1a\n",file)
        if kind=="json":
            json.loads(data)
    places=load("places.json")
    ensure(len(places)==len({p[0] for p in places})==281, "Destination count")
    ensure(sum(p[1]==7 for p in places)==126 and sum(p[1]==8 for p in places)==108,"Entrance and parking count")
    ensure(all(len(p)==10 and all(math.isfinite(x) for x in p[3]) for p in places),"Walking anchors")
    ensure("OpenStreetMap" in load("campus.json")["credit"],"OSM")
    scene=load("scene.json")
    ensure(scene["format"]==12 and scene["digest"]==load("walk.json")["source"],"R12 scene and grid")
    cuts=load("film.json")
    traj=json.loads(gzip.decompress((WEB/"data/flights.bin").read_bytes()))
    ensure(traj["fps"]==24 and len(cuts)==45 and len(traj["frames"])==5760,"Timeline")
    notes=json.loads(read(WEB/"src/chapters.js").split("const chapterNotes = ")[1].strip().removesuffix(";"))
    subs=read(ROOT/"guide/film.zh-CN.srt").strip().split("\n\n")
    ensure(len(subs)==len(notes)==45,"Subtitles")
    n=0
    for i,cut in enumerate(cuts):
        ensure(cut["start_frame"]==n+1 and abs(cut["start"]-n/24)<1e-6,cut["id"])
        end=n+cut["frames"]
        ensure(all(f[0]==i and len(f)==10 and all(math.isfinite(q) for q in f) for f in traj["frames"][n:end]),"Camera track")
        ensure((WEB/"photos"/f"{i+1:02}.webp").read_bytes()[8:12]==b"WEBP","Album image")
        ensure(subs[i].splitlines()[2:]==notes[i][:2],"Caption mismatch")
        n=end
    ensure(n==5760 and len(list((ROOT/"model").glob("r12_*.py")))==42,"Scope")
    page=build()
    blocks=re.findall(r'<script type="application/octet-stream" id="packed-(\w+)">([^<]+)</script>',page)
    ensure(len(blocks)==len(CONFIG) and "connect-src 'none'" in page and 'script defer src="' not in page,"Standalone build")
    for key,data in blocks:
        ensure(base64.b64decode(data,validate=True)==(WEB/"data"/CONFIG[key][0]).read_bytes(), key)
    if shutil.which("node"):
        for js in (WEB/"src").glob("*.js"):
            subprocess.run(["node","--check",str(js)],check=True)
        subprocess.run(["node","--check"],input=page.split("<script>\n")[-1].split("</script>")[0].encode(),check=True)
        print("Node syntax checks passed")
    print("OK: R12, 30 resources, 281 destinations, 45 shots, 5760 frames, 45 captions, 42 detail modules.")
if __name__=="__main__":
    check()
