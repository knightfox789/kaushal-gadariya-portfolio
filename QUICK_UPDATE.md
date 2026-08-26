# Quick update workflow

## Add something new

| You created | Copy this template | Save it in |
|---|---|---|
| GIS map | `templates/new-map.md` | `content/maps/` |
| Article | `templates/new-article.md` | `content/articles/` |
| Study/report | `templates/new-report.md` | `content/reports/` |
| Calculator/tool | `templates/new-tool.md` | `content/tools/` |
| Project/case study | `templates/new-project.md` | `content/projects/` |
| Training | `templates/new-training.md` | `content/training/` |

Then add any related image/PDF, edit the Markdown metadata, and push to GitHub. GitHub Actions rebuilds and redeploys the site automatically.

## Optional links supported

Add these lines to any relevant content file:

```text
document_url: "https://..."
tool_url: "https://..."
interactive_url: "https://..."
methodology_url: "https://..."
github_url: "https://..."
external_url: "https://..."
```

Only buttons with a real link appear on the generated detail page.

## Publish / hide

```text
featured: true
```
puts an item into relevant homepage feature sections.

```text
draft: true
```
keeps an unfinished item completely out of the public build.

## Windows preview

Double-click `PREVIEW_SITE.bat` if Python is installed, or run:

```text
python scripts/build_site.py
python -m http.server 8000
```
