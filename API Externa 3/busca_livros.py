import requests
import pandas as pd
import matplotlib.pyplot as plt

busca = input("Digite o titulo ou autor: ").strip()
if not busca:
    raise SystemExit

resposta = requests.get("https://www.googleapis.com/books/v1/volumes", params={"q": busca, "maxResults": 40}, timeout=20)
if not resposta.ok:
    print("Erro ao consultar livros.")
    raise SystemExit

livros = []
for item in resposta.json().get("items", []):
    info = item.get("volumeInfo", {})
    ano = (info.get("publishedDate") or "")[:4]
    livros.append({"Titulo": info.get("title", "Sem titulo"), "Autor": ", ".join(info.get("authors", [])), "Ano": int(ano) if ano.isdigit() else None, "Categoria": ", ".join(info.get("categories", [])) or "Nao informada"})

if not livros:
    print("Nenhum livro encontrado.")
    raise SystemExit

tabela = pd.DataFrame(livros)
print("\nRESULTADOS")
print(tabela.head(15).to_string(index=False))
antigos = tabela.dropna(subset=["Ano"]).sort_values("Ano").head(10)
print("\n10 LIVROS MAIS ANTIGOS")
print(antigos.to_string(index=False))

anos = tabela.dropna(subset=["Ano"]).groupby("Ano").size().sort_index()
if not anos.empty:
    anos.plot(kind="bar", title="Livros por ano de publicacao")
    plt.ylabel("Quantidade")
    plt.tight_layout()
    plt.show()

categorias = tabela["Categoria"].value_counts().head(10)
categorias.plot(kind="bar", title="Categorias mais encontradas")
plt.ylabel("Quantidade")
plt.tight_layout()
plt.show()
