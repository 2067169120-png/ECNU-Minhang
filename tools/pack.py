"""Build a double-click, network-independent campus tour, using only Python."""
import argparse
import base64
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
from manifest import CONFIG, ROOT, WEB, manifest

def read(path):
    return path.read_text("utf-8")

def encode(path):
    return base64.b64encode(path.read_bytes()).decode("ascii")

def build():
    html = read(WEB / "index.html").replace('<html lang="zh-CN">','<html lang="zh-CN" data-offline>')
    html = html.replace("connect-src 'self'", "connect-src 'none'")
    html = html.replace("script-src 'self'", "script-src 'unsafe-inline'")
    html = html.replace("style-src 'self' 'unsafe-inline'", "style-src 'unsafe-inline'")
    html = html.replace("img-src 'self' data: blob:", "img-src data: blob:")
    html = re.sub(r'<link rel="(?:icon|preload)" [^>]+>\n', '', html)
    html = html.replace("三维漫游</title>", "离线漫游</title>")
    html = html.replace("漫游只加载本站的场景资源。", "此文件已内嵌三维场景。分镜相册和项目链接需联网。")
    html = html.replace('href="gallery.html"', 'href="https://2067169120-png.github.io/ECNU-Minhang/gallery.html" target="_blank" rel="noopener"')
    html = html.replace(">分镜相册</a>", ">在线相册 ↗</a>").replace(">浏览 45 张分镜</a>", ">分镜相册（在线）↗</a>")
    styles = re.findall(r'<link rel="stylesheet" href="(src/[\w.-]+)">',html)
    scripts = re.findall(r'<script defer src="(src/[\w.-]+)"></script>',html)
    if not styles or not scripts or scripts[-1] != "src/app.js":
        raise ValueError("Missing entry point")
    if read(WEB / "src/manifest.js") != manifest():
        raise ValueError("Run tools/manifest.py after data changes")
    poster = "data:image/webp;base64," + encode(WEB / "photos/01.webp")
    for path in styles:
        css = read(WEB / path).replace("../photos/01.webp", poster)
        html = html.replace('<link rel="stylesheet" href="' + path + '">', "<style>\n" + css + "\n</style>")
    html = re.sub(r'<script defer src="src/[\w.-]+"></script>\n', "", html)
    blocks = []
    for name,(file,_) in CONFIG.items():
        data = encode(WEB / "data" / file)
        blocks.append('<script type="application/octet-stream" id="packed-' + name + '">' + data + '</script>')
    code = "\n".join(read(WEB / path) for path in scripts)
    if "</script" in code.lower():
        raise ValueError("A source file includes an HTML closing tag")
    blocks.append('<script>\n(()=>{\n"use strict";\n' + code + '\n})();\n</script>')
    return html.replace("</body>", "\n".join(blocks) + "\n</body>")

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT/"dist")
    dest=parser.parse_args().out
    dest.mkdir(parents=True,exist_ok=True)
    page=dest/"ECNU-Walk.html"
    page.write_text(build(),encoding="utf-8",newline="\n")
    with ZipFile(dest/"ECNU-Walk.zip","w",compression=ZIP_DEFLATED,compresslevel=6) as z:
        z.write(page,page.name)
        for name in ("LICENSE","CREDITS.md","guide/controls.md"):
            z.write(ROOT/name,Path(name).name)
    print(page.name, page.stat().st_size, "bytes")
