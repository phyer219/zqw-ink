# Deploy with docker-compose

## Local test running at <http://localhost:8000>

Use [docker-compose-dev.yml](./docker-compose-dev.yml).
(TODO: assuming with database)

```shell
docker compose -f docker-compose-dev.yml up
```

## Production running

Change the [docker-compose.yml](./docker-compose.yml) with your own settings.

### Set your environment variables

```python
ALLOWED_HOSTS: "your.domain.or.ip"
TIME_ZONE: "Asia/Tokyo"
CSRF_TRUSTED_ORIGINS: "https://i.zqw.ink"
```

### Set environment variable `SECRET_KEY`

First generate a key:

```bash
python - <<'PY'
import secrets, string
alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
print(''.join(secrets.choice(alphabet) for _ in range(64)))
PY
```

For example: `%(zKl8oKMl*qlqe7JDWb9DXIjA_NB-r360kd1PoVhovK7q)dpU#DDsTgS%tkS!ON`.

### Set SSL

Put your SSL certificate `fullchain.pem` and ssl certificate key `privkey.pem` on the path [./nginx_data/certs](./nginx_data/certs).

Config `nginx` in [./nginx_data/conf.d/default.conf](./nginx_data/conf.d/default.conf) if you want.