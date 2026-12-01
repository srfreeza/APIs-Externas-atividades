import os
import requests
import pandas as pd
import matplotlib.pyplot as plt

chave = os.getenv("TMDB_KEY")
if not chave:
    print("Configure a variavel TMDB_KEY antes de executar.")
    raise SystemExit

cabecalho = {"Authorization": f"Bearer {chave}", "accept": "application/json"}
generos = requests.get("https://api.themoviedb.org/3/genre/movie/list", headers=cabecalho, params={"language": "pt-BR"}, timeout=20).json().get("genres", [])

print("Generos:")
for genero in generos:
    print(genero["id"], "-", genero["name"])

genero_id = input("Digite o ID do genero (Enter para todos): ").strip()
parametros = {"language": "pt-BR", "sort_by": "vote_average.desc", "vote_count.gte": 100}
if genero_id:
    parametros["with_genres"] = genero_id

resposta = requests.get("https://api.themoviedb.org/3/discover/movie", headers=cabecalho, params=parametros, timeout=20)
if not resposta.ok:
    print("Erro ao buscar filmes:", resposta.status_code)
    raise SystemExit

filmes = resposta.json().get("results", [])[:10]
if not filmes:
    print("Nenhum filme encontrado.")
    raise SystemExit

tabela = pd.DataFrame([{"Filme": f.get("title"), "Nota": f.get("vote_average"), "Lancamento": f.get("release_date")} for f in filmes])
print(tabela.to_string(index=False))
tabela.plot(x="Filme", y="Nota", kind="bar", legend=False, title="Filmes mais bem avaliados")
plt.ylabel("Nota")
plt.tight_layout()
plt.show()

escolha = input("Digite o numero de um filme para ver detalhes ou Enter para sair: ").strip()
if escolha.isdigit() and 1 <= int(escolha) <= len(filmes):
    filme = filmes[int(escolha) - 1]
    detalhe = requests.get(f"https://api.themoviedb.org/3/movie/{filme['id']}", headers=cabecalho, params={"language": "pt-BR"}, timeout=20).json()
    elenco = requests.get(f"https://api.themoviedb.org/3/movie/{filme['id']}/credits", headers=cabecalho, timeout=20).json().get("cast", [])[:5]
    print("\n", detalhe.get("title"))
    print(detalhe.get("overview") or "Sem descricao.")
    print("Elenco:", ", ".join(p.get("name", "") for p in elenco))
