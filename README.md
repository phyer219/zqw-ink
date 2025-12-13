# Develop Note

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

## TODO

- [ ] Write export and import for `Jot` and `Note`
- [ ] Write the templates for all pages
- [x] Add `svg` support, update wagtail to 7.0
- [ ] Put the builded image on github
- [ ] Add a script to generate an example database

## Usage with docker

Build image:

```bash
docker build -t zqw-ink:latest .
```

Then [Deploy with docker-compose](./deploy/README.md).