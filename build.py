#!/usr/bin/env python3
"""Gera index.html (arquivo único, com as miniaturas embutidas) a partir de
template.html + videos.json + thumbs/.

Uso:  python3 build.py
"""
import base64, datetime, html, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
REQUIRED = ["id", "title", "category", "token", "duration", "thumb"]
ISO_DT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?(\.\d+)?(Z|[+-]\d{2}:\d{2})$")

def main():
    videos = json.loads((HERE / "videos.json").read_text(encoding="utf-8"))
    ids = set()
    for v in videos:
        missing = [k for k in REQUIRED if k not in v or v[k] in ("", None) and k != "date"]
        if missing:
            sys.exit(f"Vídeo {v.get('id')!r}: faltam campos {missing}")
        if v["id"] in ids:
            sys.exit(f"id repetido: {v['id']}")
        ids.add(v["id"])
        # Datas para a ordenação: "added" (quando entrou na página) e "modified" (modificação do arquivo no OneDrive).
        for k in ("added", "modified"):
            val = v.get(k)
            if not isinstance(val, str) or not ISO_DT.match(val):
                sys.exit(f"Vídeo {v['id']!r}: campo {k!r} ausente ou fora do formato ISO (ex.: 2026-12-25T15:40:11-03:00)")
            try:
                datetime.datetime.fromisoformat(val.replace("Z", "+00:00"))
            except ValueError:
                sys.exit(f"Vídeo {v['id']!r}: campo {k!r} não é uma data válida: {val!r}")
        thumb = HERE / v["thumb"]
        if not thumb.exists():
            sys.exit(f"Miniatura não encontrada: {thumb}")
        mime = "image/png" if thumb.suffix.lower() == ".png" else "image/jpeg"
        v["thumb"] = f"data:{mime};base64," + base64.b64encode(thumb.read_bytes()).decode("ascii")
    data = json.dumps(videos, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    tpl = (HERE / "template.html").read_text(encoding="utf-8")
    marker = "/*__VIDEOS__*/[]"
    if marker not in tpl:
        sys.exit("Marcador /*__VIDEOS__*/[] não encontrado em template.html")
    out = tpl.replace(marker, data, 1)

    # Texto "Quem ele é nos vídeos" (retrato.txt, um parágrafo por bloco separado por linha em branco)
    rp = HERE / "retrato.txt"
    if "<!--__RETRATO__-->" in out:
        paras = [p.strip() for p in rp.read_text(encoding="utf-8").split("\n\n") if p.strip()] if rp.exists() else []
        html_p = "\n".join("      <p>" + html.escape(" ".join(p.splitlines())) + "</p>" for p in paras)
        out = out.replace("<!--__RETRATO__-->", html_p, 1)

    # Inventário "Vídeos já verificados" (inventory.json). Só campos de texto simples entram na página.
    ip = HERE / "inventory.json"
    if "/*__INVENTORY__*/[]" in out:
        inv = json.loads(ip.read_text(encoding="utf-8")) if ip.exists() else []
        allowed = ["name", "folder", "length", "checked", "result", "date"]
        clean = []
        for row in inv:
            extra = set(row) - set(allowed)
            if extra:
                sys.exit(f"inventory.json: campos não permitidos {sorted(extra)} em {row.get('name')!r}")
            for k, v in row.items():
                if v is not None and not isinstance(v, str):
                    sys.exit(f"inventory.json: {k} deve ser texto em {row.get('name')!r}")
                if v and re.search(r"https?://|www[.]|share=|sharepoint|onedrive|:v:/|(^|[^0-9])/|[\\]|01[A-Z0-9]{20,}", v, re.I):
                    sys.exit(f"inventory.json: {k} parece conter link ou caminho em {row.get('name')!r}")
            clean.append({k: row.get(k) for k in allowed if row.get(k) not in (None, "")})
        idata = json.dumps(clean, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        out = out.replace("/*__INVENTORY__*/[]", idata, 1)
    (HERE / "index.html").write_text(out, encoding="utf-8")
    print(f"index.html gerado com {len(videos)} vídeos ({len(out.encode('utf-8'))/1024:.0f} KB)")

if __name__ == "__main__":
    main()
