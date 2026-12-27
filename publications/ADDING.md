# How to add a publication

The publications section is a static GitHub Pages site. After you add a piece, run the build script and commit the generated HTML.

## 1. Create the source files

Make a folder named with a short slug:

```
publications/sources/my-new-article/en.html
publications/sources/my-new-article/ru.html
```

Use HTML for scientific papers (headings, tables, figures, references). Markdown is also accepted if the file ends in `.md`.

Keep figures in `research/figures/` or next to the article, and keep PDF files in `research/` if you want the old `/research/` URLs to keep working.

Do not invent results, credentials, or citations. If an AI assistant prepared the text, keep that disclosure in the article.

## 2. Add a catalog entry

Edit `publications/catalog.json` and add an object to `articles`:

```json
{
  "slug": "my-new-article",
  "date": "2027-01-15",
  "topic": "science",
  "kind": "preprint",
  "featured": false,
  "cover": "/research/figures/example.png",
  "code": "https://github.com/farulev/example",
  "defaultLang": "en",
  "langs": {
    "en": {
      "title": "Article title",
      "dek": "One sentence summary.",
      "source": "publications/sources/my-new-article/en.html",
      "path": "/research/my-new-article-en.html",
      "pdf": "/research/my-new-article-en.pdf"
    }
  }
}
```

`topic` can be `science`, `music`, `ai`, or `artificial-life`.
`kind` can be `preprint`, `article`, `note`, or `essay`.
`path` is the public URL. Keep existing URLs unchanged.

## 3. Build the pages

```
python3 scripts/build-publications.py
```

This writes:

- listing pages at `/research/`, `/ru/research/`, `/zh/research/`, `/ko/research/`
- article pages at the `path` values in the catalog
- sitemap entries

## 4. Check and publish

Open the listing and the article locally, then commit the source files, catalog, and generated HTML. GitHub Pages will publish them.

To feature a piece on the listing, set `"featured": true` on that catalog entry.
