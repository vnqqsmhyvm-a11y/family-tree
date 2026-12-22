# Leach & Caffey Family Tree

Static site (plain HTML/CSS/JS, no build step). Open `index.html` through any web server, e.g. `python3 -m http.server`.

- `data.json` holds all content: people, relationships, events, places, artifacts, stories, research leads and the summary text.
- `build_data.py` regenerates `data.json` from the Phase 1 research (optional; needs the research files on the build machine).

## Adding records after Christmas

- **Scans / photos:** put the image in an `images/` folder, then add an object to `artifacts` in `data.json` with `type: "Photo"` (or the document type), `title`, `year`, `image: "images/your-file.jpg"`, and `people: ["P-..."]` for the people shown. It appears in the gallery, the viewer, and on each tagged person's Story tab.
- **Stories:** add `{ "year", "title", "text", "people", "places", "sources" }` to `stories`.
- **People:** add a person to `people` and link them through `parents`, `spouses`, `children`.
- Living people should carry only a name and family links (`"living": true`).
