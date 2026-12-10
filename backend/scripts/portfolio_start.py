"""Start only the isolated portfolio database; never the original AXIOUS database."""
import os
import runpy
import subprocess
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ALLOWED_HOST = 'ep-dawn-art-av8s0lvm-pooler.c-11.us-east-1.aws.neon.tech'


def configure():
    raw = os.environ['DATABASE_URL']
    url = urlsplit(raw)
    if url.hostname != ALLOWED_HOST:
        if not (os.environ.get('ENVIRONMENT') == 'test' and url.hostname == 'localhost' and url.path == '/portfolio_qa'):
            raise RuntimeError('Portfolio startup refuses a database outside the dedicated demo')
    if os.environ.get('SALMOTRACK_BOOTSTRAP_PILOT_BI'):
        raise RuntimeError('The portfolio demo does not provision BI roles')
    params = dict(parse_qsl(url.query))
    params.pop('channel_binding', None)
    sync_url = urlunsplit(('postgresql+psycopg2', url.netloc.replace('-pooler.', '.'), url.path, urlencode(params), ''))
    sslmode = params.pop('sslmode', None)
    if sslmode:
        params['ssl'] = sslmode
    async_url = urlunsplit(('postgresql+asyncpg', url.netloc, url.path, urlencode(params), ''))
    os.environ['DATABASE_URL_SYNC'] = sync_url
    os.environ['DATABASE_URL'] = async_url
    return async_url


if __name__ == '__main__':
    configure()
    subprocess.run(['alembic', 'upgrade', 'head'], check=True)
    runpy.run_module('scripts.portfolio_seed', run_name='__main__')
    if os.environ.get('PORTFOLIO_SEED_ONLY') != '1':
        os.execv(sys.executable, [sys.executable, '-m', 'uvicorn', 'app.main:app', '--host', '0.0.0.0', '--port', os.environ.get('PORT','10000'), '--workers', '1'])
