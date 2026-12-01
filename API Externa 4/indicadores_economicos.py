import requests
import pandas as pd
import matplotlib.pyplot as plt

series = {"Selic": 432, "IPCA": 433, "Dolar": 1}
inicio = input("Data inicial (DD/MM/AAAA): ").strip() or "01/01/2020"
fim = input("Data final (DD/MM/AAAA): ").strip() or "31/12/2026"
escolha = input("Indicadores (1 Selic, 2 IPCA, 3 Dolar; separados por virgula): ").strip() or "1,2,3"

selecionados = []
for numero in escolha.split(","):
    numero = numero.strip()
    if numero in {"1", "2", "3"}:
        selecionados.append(list(series.items())[int(numero) - 1])

dados = []
for nome, codigo in selecionados:
    url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
    resposta = requests.get(url, params={"formato": "json", "dataInicial": inicio, "dataFinal": fim}, timeout=30)
    if resposta.ok:
        tabela = pd.DataFrame(resposta.json())
        if not tabela.empty:
            tabela["data"] = pd.to_datetime(tabela["data"], dayfirst=True)
            tabela["valor"] = pd.to_numeric(tabela["valor"].str.replace(",", "."), errors="coerce")
            tabela = tabela.rename(columns={"valor": nome}).set_index("data")[[nome]]
            dados.append(tabela)
    else:
        print("Erro na serie", nome)

if len(dados) < 1:
    print("Nao foi possivel obter os indicadores.")
    raise SystemExit

base = pd.concat(dados, axis=1).sort_index().ffill().dropna()
normalizado = base.copy()
for coluna in normalizado.columns:
    primeiro = normalizado[coluna].iloc[0]
    if primeiro != 0:
        normalizado[coluna] = normalizado[coluna] / primeiro * 100

print("\nDADOS")
print(base.tail(10))
normalizado.plot(title="Indicadores economicos (base 100)")
plt.ylabel("Indice")
plt.tight_layout()
plt.show()

if len(base.columns) >= 2:
    a, b = base.columns[:2]
    print(f"Correlacao entre {a} e {b}: {base[a].corr(base[b]):.3f}")
    base.plot.scatter(x=a, y=b, title="Comparacao entre indicadores")
    plt.tight_layout()
    plt.show()
