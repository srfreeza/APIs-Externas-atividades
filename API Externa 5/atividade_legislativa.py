import requests
import pandas as pd
import matplotlib.pyplot as plt

tema = input("Tema (ex.: saude, educacao): ").strip() or "educacao"
ano = input("Ano: ").strip() or "2025"
url = "https://dadosabertos.camara.leg.br/api/v2/proposicoes"
parametros = {"keywords": tema, "dataInicio": f"{ano}-01-01", "dataFim": f"{ano}-12-31", "itens": 100, "ordem": "DESC", "ordenarPor": "id"}
resposta = requests.get(url, params=parametros, headers={"accept": "application/json"}, timeout=30)

if not resposta.ok:
    print("Erro na API da Camara:", resposta.status_code)
    raise SystemExit

proposicoes = resposta.json().get("dados", [])
if not proposicoes:
    print("Nenhuma proposicao encontrada.")
    raise SystemExit

linhas = []
for proposicao in proposicoes:
    autores_url = proposicao.get("uriAutores")
    autores = []
    if autores_url:
        r = requests.get(autores_url, headers={"accept": "application/json"}, timeout=20)
        if r.ok:
            autores = [a.get("nome", "Nao identificado") for a in r.json().get("dados", [])]
    for autor in autores:
        linhas.append({"Deputado": autor, "Proposicoes": 1})

if linhas:
    tabela = pd.DataFrame(linhas).groupby("Deputado")["Proposicoes"].sum().sort_values(ascending=False).head(10)
    print("\nDEPUTADOS COM MAIS PROPOSICOES")
    print(tabela.to_string())
    tabela.sort_values().plot(kind="barh", title=f"Proposicoes sobre {tema} em {ano}")
    plt.xlabel("Quantidade")
    plt.tight_layout()
    plt.show()
else:
    print("A API retornou proposicoes, mas nao trouxe autores para montar o ranking.")

print("\nTotal de proposicoes consultadas:", len(proposicoes))
