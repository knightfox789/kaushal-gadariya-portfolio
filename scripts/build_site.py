#!/usr/bin/env python3
"""Tiny zero-dependency content builder for the portfolio.

Scans content/*/*.md, reads simple JSON-compatible frontmatter, writes:
- assets/data/content-index.json
- work/<type>/<slug>/index.html

This keeps the public site dependency-free and easy to redeploy on GitHub Pages.
"""
from __future__ import annotations

import html
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
WORK = ROOT / "work"
INDEX = ROOT / "assets" / "data" / "content-index.json"

TYPE_LABELS = {
    "maps": "GIS Portfolio",
    "projects": "Projects",
    "tools": "Digital Tools",
    "reports": "Study Reports",
    "articles": "Articles",
    "training": "Training",
    "publications": "Publications",
}


def parse_value(value: str):
    value = value.strip()
    if not value:
        return ""
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    if value.lower() in {"null", "none"}:
        return None
    if value[0:1] in {'"', "'"}:
        try:
            return json.loads(value) if value.startswith('"') else value[1:-1]
        except Exception:
            return value.strip('"\'')
    if value.startswith("[") or value.startswith("{"):
        try:
            return json.loads(value)
        except Exception:
            return value
    return value


def parse_markdown_file(path: Path):
    text = path.read_text(encoding="utf-8")
    meta = {}
    body = text
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            fm = text[4:end]
            body = text[end + 5 :]
            for line in fm.splitlines():
                if not line.strip() or line.lstrip().startswith("#") or ":" not in line:
                    continue
                key, value = line.split(":", 1)
                meta[key.strip()] = parse_value(value)
    return meta, body.strip()


def inline_md(text: str) -> str:
    text = html.escape(text, quote=False)
    # Markdown links
    text = re.sub(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)
    # Bold and emphasis
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return text


def markdown_to_html(md: str) -> str:
    lines = md.splitlines()
    out = []
    para = []
    list_mode = None

    def flush_para():
        nonlocal para
        if para:
            out.append("<p>" + inline_md(" ".join(x.strip() for x in para)) + "</p>")
            para = []

    def close_list():
        nonlocal list_mode
        if list_mode:
            out.append(f"</{list_mode}>")
            list_mode = None

    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            flush_para(); close_list(); continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            flush_para(); close_list()
            lvl = min(4, len(m.group(1)) + 1)
            out.append(f"<h{lvl}>{inline_md(m.group(2))}</h{lvl}>")
            continue
        m = re.match(r"^[-*]\s+(.*)$", line)
        if m:
            flush_para()
            if list_mode != "ul":
                close_list(); out.append("<ul>"); list_mode = "ul"
            out.append("<li>" + inline_md(m.group(1)) + "</li>")
            continue
        m = re.match(r"^\d+\.\s+(.*)$", line)
        if m:
            flush_para()
            if list_mode != "ol":
                close_list(); out.append("<ol>"); list_mode = "ol"
            out.append("<li>" + inline_md(m.group(1)) + "</li>")
            continue
        if line.startswith("> "):
            flush_para(); close_list(); out.append("<blockquote>" + inline_md(line[2:]) + "</blockquote>")
            continue
        para.append(line)
    flush_para(); close_list()
    return "\n".join(out)


def action_buttons(meta):
    fields = [
        ("tool_url", "Launch tool", "↗"),
        ("interactive_url", "Open interactive map", "↗"),
        ("document_url", "View document", "↗"),
        ("methodology_url", "Methodology", "↗"),
        ("github_url", "View source", "↗"),
        ("external_url", "External link", "↗"),
        ("full_image", "Open full-resolution image", "↗"),
    ]
    buttons = []
    for key, label, icon in fields:
        url = meta.get(key)
        if url:
            buttons.append(f'<a class="button button--secondary" href="{html.escape(str(url), quote=True)}" target="_blank" rel="noopener">{label} <span aria-hidden="true">{icon}</span></a>')
    return "\n".join(buttons)


def render_detail(item, body_html):
    meta = item
    title = html.escape(str(meta.get("title", "Untitled")))
    summary = html.escape(str(meta.get("summary", "")))
    image = meta.get("image", "")
    full = meta.get("full_image") or image
    tags = meta.get("tags") or []
    tag_html = "".join(f'<span class="tag">{html.escape(str(tag))}</span>' for tag in tags)
    meta_pairs = []
    for label, key in [("Year", "year"), ("Location", "location"), ("Project", "project"), ("Role", "role"), ("Status", "status")]:
        if meta.get(key):
            meta_pairs.append(f'<div><span>{label}</span><strong>{html.escape(str(meta[key]))}</strong></div>')
    tools = meta.get("tools") or []
    if tools:
        meta_pairs.append(f'<div><span>Tools / methods</span><strong>{html.escape(" • ".join(str(x) for x in tools))}</strong></div>')
    media = ""
    if image:
        media = f'''<a class="detail-visual" href="{html.escape(str(full), quote=True)}" target="_blank" rel="noopener">
          <img src="{html.escape(str(image), quote=True)}" alt="{title}" loading="eager">
          <span>View full size ↗</span>
        </a>'''
    actions = action_buttons(meta)
    type_label = html.escape(TYPE_LABELS.get(meta["type"], meta["type"].title()))
    canonical_path = meta["url"]
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <base href="../../../">
  <title>{title} | Kaushal Gadariya</title>
  <meta name="description" content="{summary}">
  <meta name="theme-color" content="#0b2339">
  <link rel="icon" href="assets/images/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="assets/css/styles.css">
</head>
<body>
  <header class="site-header">
    <a class="brand" href="index.html"><span class="brand-mark">KG</span><span><strong>Kaushal Gadariya</strong><small>Water Resources & Geospatial Specialist</small></span></a>
    <button class="nav-toggle" aria-label="Open navigation">☰</button>
    <nav class="nav-links">
      <a href="index.html#expertise">Expertise</a><a href="portfolio.html">GIS & Projects</a><a href="knowledge.html">Knowledge</a><a href="tools.html">Tools</a><a href="consultancy.html">Work With Me</a>
    </nav>
  </header>

  <main>
    <section class="detail-hero shell">
      <a class="eyebrow back-link" href="portfolio.html">← {type_label}</a>
      <h1>{title}</h1>
      <p class="lead">{summary}</p>
      <div class="tag-row">{tag_html}</div>
    </section>

    <section class="shell detail-grid">
      <div>
        {media}
        <article class="prose">{body_html}</article>
      </div>
      <aside class="detail-aside">
        <div class="meta-card">{''.join(meta_pairs)}</div>
        <div class="detail-actions">{actions}</div>
        <div class="contact-mini">
          <span class="eyebrow">Technical collaboration</span>
          <h3>Discuss a related assignment</h3>
          <p>For suitable work in water resources, groundwater, GIS, NRM planning, technical studies or training.</p>
          <a class="button" href="consultancy.html">Work with me →</a>
        </div>
      </aside>
    </section>
  </main>

  <footer class="site-footer shell"><div><strong>Kaushal Gadariya</strong><p>Water Resources • GIS • Groundwater • NRM</p></div><div class="footer-links"><a href="index.html">Home</a><a href="knowledge.html">Knowledge</a><a href="consultancy.html">Contact</a></div></footer>
  <script src="assets/js/site.js"></script>
</body>
</html>'''


def main():
    items = []
    for type_dir in sorted(p for p in CONTENT.iterdir() if p.is_dir()):
        typ = type_dir.name
        for path in sorted(type_dir.glob("*.md")):
            meta, body = parse_markdown_file(path)
            if meta.get("draft") is True:
                continue
            slug = path.stem
            meta["type"] = typ
            meta["slug"] = slug
            meta["file"] = path.relative_to(ROOT).as_posix()
            meta["url"] = f"work/{typ}/{slug}/"
            meta.setdefault("featured", False)
            meta.setdefault("tags", [])
            items.append(meta)
            outdir = WORK / typ / slug
            outdir.mkdir(parents=True, exist_ok=True)
            (outdir / "index.html").write_text(render_detail(meta, markdown_to_html(body)), encoding="utf-8")

    items.sort(key=lambda x: (str(x.get("date", "")), str(x.get("title", ""))), reverse=True)
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(json.dumps({"generated": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"), "items": items}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Built {len(items)} items")


if __name__ == "__main__":
    main()
