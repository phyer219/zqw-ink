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
- [ ] add `svg` support, update wagtail to 7.0

## Use docker

### Build the images:

```bash
docker build -t zqw-ink:latest .
```

### local test running at <http://localhost:8080>:

```bash
docker run -p 8080:8000 \
  --name zqw-ink \
  -v $(pwd)/data:/data \
  -e DJANGO_SETTINGS_MODULE=zqw_ink.settings.dev \
  zqw-ink:latest
```

### deploy running:

First generate a key:
```bash
python - <<'PY'
import secrets, string
alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
print(''.join(secrets.choice(alphabet) for _ in range(64)))
PY
```

for example `%(zKl8oKMl*qlqe7JDWb9DXIjA_NB-r360kd1PoVhovK7q)dpU#DDsTgS%tkS!ON`

Then run:

```bash
docker run -p 80:8000 \
  --name zqw-ink \
  -v $(pwd)/data:/data \
  -e SECRET_KEY="%(zKl8oKMl*qlqe7JDWb9DXIjA_NB-r360kd1PoVhovK7q)dpU#DDsTgS%tkS!ON"\
  -e DJANGO_SETTINGS_MODULE=zqw_ink.settings.production \
  -e ALLOWED_HOSTS="your.domain"\
  zqw-ink:latest
```

### docker-compose

