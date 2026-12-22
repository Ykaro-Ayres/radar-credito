"""Baixa as séries do SGS/Banco Central e gera data/raw/series.csv e docs/data.json.

Se a API falhar ou devolver algo estranho, o script para sem mexer nos arquivos,
e o site continua com os últimos dados válidos.
"""
import csv
import json
import sys
import time
from datetime import date
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parent.parent
CSV = RAIZ / "data" / "raw" / "series.csv"
JSON = RAIZ / "docs" / "data.json"
INICIO = 2015
URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{}/dados"

# nome: (código SGS, mínimo aceitável, máximo aceitável)
SERIES = {
    "saldo": (20541, 1e6, 5e7),    # saldo do crédito a pessoas físicas, R$ milhões
    "pf": (21084, 0, 30),          # inadimplência, pessoas físicas, %
    "livre": (21112, 0, 40),       # inadimplência, recursos livres PF, %
    "pessoal": (21114, 0, 60),     # crédito pessoal não consignado, %
    "cartao": (21129, 0, 60),      # cartão de crédito total, %
    "veiculos": (21121, 0, 60),    # aquisição de veículos, %
    "cheque": (21113, 0, 60),      # cheque especial, %
    "juros": (20740, 5, 300),      # taxa média de juros, recursos livres PF, % a.a.
    "selic": (4189, 0, 60),        # Selic acumulada no mês, anualizada, % a.a.
    "comp": (29034, 0, 100),       # comprometimento de renda das famílias, %
}
ATRASADA = "comp"  # é divulgada um mês depois das demais


def meses(n):
    return [f"{INICIO + i // 12}-{i % 12 + 1:02d}" for i in range(n)]


def baixar(codigo):
    params = {"formato": "json", "dataInicial": f"01/01/{INICIO}",
              "dataFinal": date.today().strftime("%d/%m/%Y")}
    for tentativa in range(4):
        try:
            r = requests.get(URL.format(codigo), params=params, timeout=40,
                             headers={"Accept": "application/json"})
            r.raise_for_status()
            return {f"{p['data'][6:]}-{p['data'][3:5]}": float(p["valor"])
                    for p in r.json() if p["valor"] not in (None, "")}
        except (requests.RequestException, ValueError, KeyError) as erro:
            print(f"série {codigo}, tentativa {tentativa + 1}: {erro}", file=sys.stderr)
            time.sleep(5 * (tentativa + 1))
    raise SystemExit(f"Não consegui baixar a série {codigo}. Nada foi alterado.")


def montar(brutas):
    """Alinha as séries até o último mês em que todas (menos a atrasada) têm dado."""
    fim = min(max(v) for k, v in brutas.items() if k != ATRASADA)
    n = (int(fim[:4]) - INICIO) * 12 + int(fim[5:])
    eixo, saida = meses(n), {}
    for nome, valores in brutas.items():
        _, lo, hi = SERIES[nome]
        linha = [valores.get(m) for m in eixo]
        uteis = linha
        if nome == ATRASADA:
            while uteis and uteis[-1] is None:
                uteis = uteis[:-1]
            if n - len(uteis) > 4:
                raise SystemExit(f"{nome}: atraso maior que o esperado. Nada foi alterado.")
        if None in uteis:
            raise SystemExit(f"{nome}: falta o mês {eixo[uteis.index(None)]}. Nada foi alterado.")
        if not all(lo <= v <= hi for v in uteis):
            raise SystemExit(f"{nome}: valor fora da faixa esperada. Nada foi alterado.")
        saida[nome] = linha
    return eixo, saida


def main():
    eixo, dados = montar({nome: baixar(cod) for nome, (cod, _, _) in SERIES.items()})
    if JSON.exists():
        antes = len(json.loads(JSON.read_text(encoding="utf-8"))["pf"])
        if len(eixo) < antes:
            raise SystemExit("A API devolveu menos meses do que já temos. Nada foi alterado.")
    CSV.parent.mkdir(parents=True, exist_ok=True)
    with CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["mes", *dados])
        for i, m in enumerate(eixo):
            w.writerow([m, *("" if v[i] is None else v[i] for v in dados.values())])
    dados["saldo"] = [round(v / 1000, 1) for v in dados["saldo"]]  # R$ bilhões
    JSON.write_text(json.dumps(dados, separators=(",", ":")), encoding="utf-8")
    print(f"{len(eixo)} meses, até {eixo[-1]}")


if __name__ == "__main__":
    main()
