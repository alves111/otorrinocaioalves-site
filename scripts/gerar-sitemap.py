#!/usr/bin/env python3
"""Gera o sitemap.xml a partir das páginas reais do repositório.

Uso:  python3 scripts/gerar-sitemap.py [raiz-do-repo]

Regras:
- entra todo index.html do repositório, exceto diretórios ocultos e o 404;
- fica de fora qualquer página com <meta name="robots" content="noindex">;
- lastmod vem da data do último commit que tocou o arquivo (ou de hoje, se ainda não commitado);
- uma <url> por linha, ordem alfabética, raiz primeiro.
"""
import os
import re
import subprocess
import sys
import datetime

BASE = "https://www.otorrinocaioalves.com.br"
ROOT = sys.argv[1] if len(sys.argv) > 1 else "."


def git_date(path):
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%ad", "--date=short", "--", path],
                             cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
        return out or datetime.date.today().isoformat()
    except Exception:
        return datetime.date.today().isoformat()


pages = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if not d.startswith(".")]
    if "index.html" not in filenames:
        continue
    rel = os.path.relpath(os.path.join(dirpath, "index.html"), ROOT).replace(os.sep, "/")
    if rel.startswith("404"):
        continue
    with open(os.path.join(dirpath, "index.html"), encoding="utf-8") as fh:
        html = fh.read()
    if re.search(r'<meta[^>]+name="robots"[^>]+content="[^"]*noindex', html, re.I):
        continue
    sub = os.path.dirname(rel)
    url = f"{BASE}/{sub + '/' if sub else ''}"
    pages.append((url, git_date(rel)))

pages.sort(key=lambda p: (p[0].count("/"), p[0]))
lines = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for url, lastmod in pages:
    lines.append(f"  <url><loc>{url}</loc><lastmod>{lastmod}</lastmod></url>")
lines.append("</urlset>")

out = os.path.join(ROOT, "sitemap.xml")
with open(out, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")

print(f"{len(pages)} URLs gravadas em {out}")
for url, lastmod in pages:
    print(f"  {lastmod}  {url}")
