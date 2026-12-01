import os
import requests
import pandas as pd
import matplotlib.pyplot as plt

chave = os.getenv("BALLDONTLIE_KEY")
if not chave:
    print("Configure a variavel BALLDONTLIE_KEY antes de executar.")
    raise SystemExit

cabecalho = {"Authorization": chave}
nomes = [input("Nome do primeiro jogador: ").strip(), input("Nome do segundo jogador: ").strip()]
jogadores = []

for nome in nomes:
    resposta = requests.get("https://api.balldontlie.io/v1/players", headers=cabecalho, params={"search": nome, "per_page": 5}, timeout=20)
    if not resposta.ok or not resposta.json().get("data"):
        print("Jogador nao encontrado:", nome)
        raise SystemExit
    lista = resposta.json()["data"]
    for i, jogador in enumerate(lista, 1):
        print(i, jogador["first_name"], jogador["last_name"], "-", jogador.get("team", {}).get("full_name", ""))
    indice = input("Escolha o jogador pelo numero: ").strip()
    jogadores.append(lista[int(indice) - 1])

temporada = input("Temporada (ex.: 2024): ").strip() or "2024"
dados = []
for jogador in jogadores:
    resposta = requests.get("https://api.balldontlie.io/v1/stats", headers=cabecalho, params={"player_ids[]": jogador["id"], "seasons[]": temporada, "per_page": 100}, timeout=20)
    if not resposta.ok:
        print("Erro ao buscar estatisticas:", resposta.status_code)
        raise SystemExit
    partidas = resposta.json().get("data", [])
    if partidas:
        dados.append({"Jogador": jogador["first_name"] + " " + jogador["last_name"], "Pontos": sum(p.get("pts") or 0 for p in partidas) / len(partidas), "Rebotes": sum(p.get("reb") or 0 for p in partidas) / len(partidas), "Assistencias": sum(p.get("ast") or 0 for p in partidas) / len(partidas)})

if not dados:
    print("Sem estatisticas para essa temporada.")
    raise SystemExit

tabela = pd.DataFrame(dados).set_index("Jogador")
print(tabela.round(2))
tabela.plot(kind="bar", title="Media por partida")
plt.ylabel("Media")
plt.tight_layout()
plt.show()
