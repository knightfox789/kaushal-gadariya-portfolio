# Kaushal Gadariya – Professional Portfolio

A GitHub Pages-ready professional portfolio focused on water resources, groundwater, GIS & Remote Sensing, NRM planning, technical training, maps, reports and digital decision-support tools.

## Why this version is future-ready

This site intentionally uses **plain HTML/CSS/JavaScript plus a small Python content builder**. There are no npm packages, framework upgrades or database dependencies to maintain. Content is stored separately in Markdown files, so the design can remain stable while the portfolio grows.

The deployment workflow automatically:

1. Scans `content/*/*.md`.
2. Reads the frontmatter metadata.
3. Builds `assets/data/content-index.json` for search/filter cards.
4. Generates a shareable detail page at `work/<type>/<slug>/`.
5. Deploys the repository to GitHub Pages.

## Main site sections

- `index.html` – Home
- `portfolio.html` – GIS maps, project work and training
- `knowledge.html` – Articles, reports and publications
- `tools.html` – Calculators and digital products
- `consultancy.html` – Technical collaboration / consultancy

## Publish on GitHub Pages

1. Create a new GitHub repository, for example `kaushal-portfolio`.
2. Upload/push **all files and folders from this package** to the repository root.
3. Use the `main` branch.
4. In GitHub: **Settings → Pages → Build and deployment → Source → GitHub Actions**.
5. Push a commit or open **Actions → Deploy portfolio to GitHub Pages → Run workflow**.
6. GitHub will provide the published Pages URL after deployment.

The site uses relative links, so it works both as a user site and as a repository/project Pages site.

## Add a new map

1. Put a web thumbnail in `assets/images/maps/thumbs/`.
2. Put the full-resolution map in `assets/images/maps/full/`.
3. Copy `templates/new-map.md` into `content/maps/`.
4. Rename it, e.g. `groundwater-quality-banaskantha.md`.
5. Edit title, summary, tags, image paths and write-up.
6. Commit and push.

The new map will automatically appear in the searchable GIS portfolio after deployment.

## Add an article

1. Copy `templates/new-article.md` into `content/articles/`.
2. Rename the file using a clean slug, e.g. `scientific-recharge-site-selection.md`.
3. Write the article in Markdown.
4. Change `draft: true` to `draft: false` when ready.
5. Commit and push.

## Add a study report or document link

Copy `templates/new-report.md` into `content/reports/` and use:

```text
document_url: "https://..."
```

The document can be hosted on GitHub, Google Drive, an institutional website or any public URL. The detail page shows a **View document** button only when a link exists.

If you want to host the PDF inside this repository, place it in `assets/documents/` and use a relative path, for example:

```text
document_url: "assets/documents/reports/my-report.pdf"
```

## Add a calculator / digital product

Copy `templates/new-tool.md` into `content/tools/`. Optional fields supported by generated detail pages:

```text
tool_url: "https://..."
document_url: "https://..."
methodology_url: "https://..."
github_url: "https://github.com/..."
interactive_url: "https://..."
```

Leave any field blank or remove it if that output is not available. The corresponding button will not appear.

## Feature an item on the homepage

Set:

```text
featured: true
```

Set it back to `false` to remove it from homepage feature sections while keeping it in the archive.

## Keep work private until ready

Set:

```text
draft: true
```

The build script completely omits draft content. Change to `false` when ready to publish.

## Update profile details

Edit:

`assets/data/site.json`

This file contains the profile title, email, LinkedIn URL, resume path, stats, software list and geospatial methods.

## Update the resume

Replace:

`assets/documents/resume/Kaushal_Gadariya_Updated_Resume_2026.docx`

with the newer file, keeping the same filename, or update the links in `index.html` and `consultancy.html`.

## Local preview

Run from the repository folder:

```bash
python scripts/build_site.py
python -m http.server 8000
```

Then open `http://localhost:8000`.

## Content safety / confidentiality

Only publish project data, reports, maps, datasets and documents that you are authorised to make public. For restricted work, use a high-level project description without uploading confidential datasets or documents.
