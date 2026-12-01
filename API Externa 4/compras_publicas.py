import requests
import pandas as pd
import matplotlib.pyplot as plt

inicio = input("Data inicial (AAAA-MM-DD): ").strip()
fim = input("Data final (AAAA-MM-DD): ").strip()
pagina = 1
contratos = []

while pagina <= 5:
    parametros = {"pagina": pagina, "tamanhoPagina": 100}
    if inicio:
        parametros["dataAssinaturaInicial"] = inicio
    if fim:
        parametros["dataAssinaturaFinal"] = fim
    resposta = requests.get("https://dadosabertos.compras.gov.br/modulo-contratos/1_consultarContratos", params=parametros, timeout=30)
    if not resposta.ok:
        print("A consulta falhou. Verifique os parametros na documentacao do Compras.gov.br.")
        print(resposta.status_code, resposta.text[:400])
        raise SystemExit
    dados = resposta.json()
    lote = dados.get("resultado", dados.get("data", []))
    if isinstance(lote, dict):
        lote = lote.get("contratos", [])
    if not lote:
        break
    contratos.extend(lote)
    pagina += 1

if not contratos:
    print("Nenhum contrato encontrado.")
    raise SystemExit

tabela = pd.json_normalize(contratos)
print("Contratos encontrados:", len(tabela))
print(tabela.head(10).to_string(index=False))

coluna_valor = next((c for c in tabela.columns if "valor" in c.lower() and pd.to_numeric(tabela[c], errors="coerce").notna().any()), None)
coluna_uf = next((c for c in tabela.columns if c.lower().endswith("uf") or "uf" in c.lower()), None)

if coluna_valor:
    tabela[coluna_valor] = pd.to_numeric(tabela[coluna_valor], errors="coerce")
    if coluna_uf:
        resumo = tabela.groupby(coluna_uf)[coluna_valor].sum().sort_values(ascending=False).head(10)
        resumo.plot(kind="bar", title="Valor contratado por UF")
        plt.ylabel("Valor")
        plt.tight_layout()
        plt.show()
    print("\n10 maiores valores")
    print(tabela.sort_values(coluna_valor, ascending=False).head(10).to_string(index=False))
else:
    print("A resposta nao trouxe uma coluna de valor reconhecida.")
