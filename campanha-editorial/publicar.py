"""Publica um Pin da fila por execução com a API oficial do Pinterest."""
import argparse
import base64
import csv
import json
import os
import sqlite3
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", help="Identificador da peça em fila.csv")
    parser.add_argument("--publicar", action="store_true", help="Enviar para a pasta configurada")
    args = parser.parse_args()
    with (ROOT / "fila.csv").open(encoding="utf-8", newline="") as source:
        pins = {r["id"]: r for r in csv.DictReader(source)}
    if args.id not in pins:
        parser.error("Identificador ausente da fila.")
    pin = pins[args.id]
    image = (ROOT / pin["imagem"]).read_bytes()
    if not args.publicar:
        print(pin["titulo"], pin["descricao"], pin["destino"], sep="\n")
        return
    token = os.environ.get("PINTEREST_ACCESS_TOKEN")
    board = os.environ.get("PINTEREST_BOARD_ID", "")
    if not token or not board.isdigit():
        parser.error("Configure o token de escrita e o ID numérico da pasta de destino.")
    body = {"board_id": board, "title": pin["titulo"], "description": pin["descricao"],
            "link": pin["destino"], "alt_text": pin["titulo"],
            "media_source": {"source_type": "image_base64", "content_type": "image/png",
                             "data": base64.b64encode(image).decode("ascii")}}
    request = Request("https://api.pinterest.com/v5/pins", data=json.dumps(body).encode(),
                      headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    state_dir = Path(os.environ.get("CAMPANHA_STATE_DIR", str(Path.home() / ".campanha-editorial")))
    state_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(state_dir / "pinterest.sqlite3")
    key = (board, args.id)
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS envios (pasta TEXT, peca TEXT, resultado TEXT, PRIMARY KEY (pasta, peca))")
        inserted = db.execute("INSERT OR IGNORE INTO envios VALUES (?, ?, 'verificar no Pinterest')", key)
        if not inserted.rowcount:
            print("Envio anterior:", db.execute("SELECT resultado FROM envios WHERE pasta=? AND peca=?", key).fetchone()[0])
            return
    try:
        with urlopen(request, timeout=30) as response:
            pin_id = str(json.load(response)["id"])
        if not pin_id.isdigit():
            raise ValueError("Resposta sem ID de Pin reconhecido")
    except HTTPError as error:
        if error.code in {400, 401, 403, 404, 413, 422, 429}:
            with db:
                db.execute("DELETE FROM envios WHERE pasta=? AND peca=?", key)
        raise SystemExit(f"Pinterest retornou HTTP {error.code}. Confira o painel antes de repetir.") from error
    url = f"https://www.pinterest.com/pin/{pin_id}/"
    with db:
        db.execute("UPDATE envios SET resultado=? WHERE pasta=? AND peca=?", (url, *key))
    print(url)


if __name__ == "__main__":
    main()
