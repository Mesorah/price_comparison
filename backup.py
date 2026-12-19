import sqlite3
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
DESTINO = BASE / "backups"
DESTINO.mkdir(exist_ok=True)

origem = BASE / "db.sqlite3"
arquivo = DESTINO / f"db-{datetime.now():%Y-%m-%d}.sqlite3"

src = sqlite3.connect(origem)
dst = sqlite3.connect(arquivo)
src.backup(dst)
dst.close()
src.close()

for velho in sorted(DESTINO.glob("db-*.sqlite3"))[:-30]:
    velho.unlink()

print("Backup criado:", arquivo)
