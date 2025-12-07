# Develope Note

## Frame
- Blog (RichText, StreamField, no Latex)
  - date
  - time (optional)
  - title
  - slug
  - tags
  - category
  - intro (optional)
  - body

- Note (Markdown, with Latex)
  - date
  - time (optional)
  - title
  - slug
  - tags
  - category
  - intro (optional)
  - body

- Jot (Text + image gallery)
  - datetime
  - tags (optional)
  - body (optional)
  - gallery (optional if body exist)

## TODO:

- [ ] Write export and import for `Jot` and `Note`
- [ ] Write the templates for all pages
- [ ] add svg suppport, upgrate wagtail to 7.0

## Local test

```bash
docker build -t zqw-ink:latest .

docker run -p 8000:8000 \
  --name zqw-ink-local \
  -v $(pwd)/db.sqlite3:/app/db.sqlite3 \
  -v $(pwd)/media:/app/media \
  -e DJANGO_SETTINGS_MODULE=zqw_ink.settings.dev \
  -e MIGRATE=false \
  zqw-ink:latest
```
