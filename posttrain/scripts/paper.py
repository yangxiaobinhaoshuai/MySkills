"""Build a local math lesson from JSON. Download only the pinned KaTeX distribution."""
import argparse
import hashlib
from html import escape
import json
from pathlib import Path
import re
import tarfile
from urllib.request import urlopen

HOME = Path.home() / "posttrain-lab" / "math"
VERSION = "0.16.22"
SHA = "e9e0d167db3175481cbadaff38e8d90b130f6a3ddb451a47e43c577fd511f365"


def assets():
    archive = HOME / "katex.tgz"
    if not archive.exists():
        with urlopen(f"https://registry.npmjs.org/katex/-/katex-{VERSION}.tgz", timeout=25) as r:
            data = r.read()
    else:
        data = archive.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("KaTeX 校验失败，请检查本地缓存")
    if not archive.exists():
        archive.write_bytes(data)
    with tarfile.open(archive) as bundle:
        for item in bundle:
            name = item.name.removeprefix("package/")
            if item.isfile() and re.fullmatch(r"LICENSE|dist/(katex\.min\.(css|js)|fonts/[\w-]+\.woff2)", name):
                target = HOME / name
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(bundle.extractfile(item).read())


def build(doc):
    title = escape(doc["title"])
    body = [f'<header>POSTTRAIN　 /　 {escape(doc["source"])}</header><h1>{title}</h1>']
    for part in doc["sections"]:
        body.append(f'<h2>{escape(part["heading"])}</h2>')
        if "tex" in part:
            body.append(f'<div class="formula">{escape(part["tex"])}</div>')
        body.append(f'<p>{escape(part["note"])}</p>')
        if "code" in part:
            body.append(f'<pre><code>{escape(part["code"])}</code></pre>')
    if doc.get("ratio_demo"):
        body.append('''<section><label for="prob">改变当前概率，采样概率固定为 50%</label>
<input id="prob" type="range" min="0" max="100" value="52.5" step="0.5">
<output id="result" for="prob"></output></section>''')
    return f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="dist/katex.min.css">
<style>
body{{background:#f7f6f0;color:#142f37;font:17px/1.8 system-ui;margin:7vh auto;max-width:740px;padding:0 6vw}}
header,output{{color:#12675f;font:600 15px monospace}}h1{{line-height:1.3;letter-spacing:-.03em}}
h2{{font-size:19px;margin-top:2em;border-top:1px solid #ccd5d0;padding-top:1em}}
.formula,pre,section{{overflow:auto;padding:20px;border-radius:12px;background:white}}
pre{{background:#142f37;color:#e2f8ee;font-size:15px}}input{{width:100%;accent-color:#097e76;margin:22px 0}}
</style><main>{"".join(body)}</main>
<script src="dist/katex.min.js"></script><script>
for (const el of document.querySelectorAll('.formula')) {{
  katex.render(el.textContent, el, {{displayMode:true, trust:false, maxSize:20}});
}}
const p=document.querySelector('#prob');
if(p) {{
  p.oninput=()=>document.querySelector('#result').value =
    p.value+'% ÷ 50% = '+(Number(p.value)/50).toFixed(2);
  p.oninput();
}}
</script></html>'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("lesson", type=Path)
    args = parser.parse_args()
    HOME.mkdir(parents=True, exist_ok=True)
    assets()
    out = HOME / (args.lesson.stem + ".html")
    out.write_text(build(json.loads(args.lesson.read_text(encoding="utf-8"))), encoding="utf-8")
    print(out)
