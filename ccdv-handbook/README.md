# CCDV-F Handbook & Mock Exam — Study Site

A self-contained, single-file study website for the **Claude Certified Developer – Foundations (CCDV-F)** exam:

- **Handbook** — the complete study guide, verbatim
- **Mock Exam** — a full 53-question practice exam with inline "show answer" reveals, mapped to the answer key

Zero runtime dependencies, no external requests: the built `index.html` embeds the content and the markdown renderer, so it works offline and can be hosted anywhere as a static file.

## Project layout

```
ccdv-handbook/
├── index.html          # the built site (this is all a host needs)
├── build.py            # rebuilds index.html from src/
├── serve.py            # dev server: build + watch + live reload
├── netlify.toml        # Netlify deploy config
├── src/
│   ├── template.html   # page shell, styles, app logic
│   ├── handbook.md     # handbook content (verbatim markdown)
│   ├── mock-exam.md    # mock exam content (verbatim markdown)
│   └── marked.min.js   # markdown renderer, inlined at build time
└── README.md
```

## Editing content

Edit `src/handbook.md` or `src/mock-exam.md`, then:

```bash
python3 build.py        # rebuild index.html
```

Inline answers in the mock exam are generated automatically from the answer-key table — just keep the key table format (`| Q# | Answer | Domain | Why |`) and it keeps working.

## Local development (with live reload)

```bash
python3 serve.py
```

Opens http://127.0.0.1:8760/ and rebuilds + hot-reloads whenever anything in `src/` changes. Any static server works too (e.g. `python3 -m http.server`) after building.

Opening `index.html` directly by double-click also works — no server required.

## Deploying

### Netlify (easiest)

1. Push this folder to a GitHub/GitLab repo, then in Netlify: **Add new site → Import an existing project** and pick the repo. `netlify.toml` builds and publishes it automatically.
2. Or with no repo at all: drag the `ccdv-handbook` folder onto https://app.netlify.com/drop (it uses the committed, prebuilt `index.html`).

### Any other static host

The deploy artifact is just `index.html`:

- **GitHub Pages**: push the folder, enable Pages on the repo root (or add a `.nojekyll` if you serve from a subpath).
- **Cloudflare Pages / Vercel**: same idea — build command `python3 build.py`, output directory `.` (or just commit `index.html` and deploy with no build).

No environment variables, no server code, no database.
