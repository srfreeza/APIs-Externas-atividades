import requests
import pandas as pd
import matplotlib.pyplot as plt

estado = input("Digite a sigla do estado (ex.: SP): ").strip().upper()
cultura = input("Digite a cultura (ex.: soja, milho): ").strip().lower()
ano = input("Ano da producao (ex.: 2022): ").strip() or "2022"

url = f"https://servicodados.ibge.gov.br/api/v3/agregados/5457/periodos/{ano}/variaveis/214?localidades=N3[all]"
resposta = requests.get(url, timeout=30)
if not resposta.ok:
    print("Nao foi possivel consultar os dados do IBGE.")
    raise SystemExit

registros = []
for variavel in resposta.json():
    for resultado in variavel.get("resultados", []):
        for serie in resultado.get("series", []):
            local = serie.get("localidade", {}).get("nome", "")
            valor = serie.get("serie", {}).get(ano, "")
            if estado in local.upper() or estado == local.upper():
                try:
                    registros.append({"Estado": local, "Producao": float(valor.replace(",", "."))})
                except (ValueError, AttributeError):
                    pass

if registros:
    tabela = pd.DataFrame(registros)
    print(tabela.to_string(index=False))
    tabela.plot(x="Estado", y="Producao", kind="bar", legend=False, title=f"Producao agricola - {cultura} - {ano}")
    plt.tight_layout()
    plt.show()
else:
    print("O IBGE nao retornou um valor para esse filtro. Consulte a tabela SIDRA 5457 para conferir o periodo e a variavel.")

codigo = input("Codigo CPTEC/INPE da cidade para consultar previsao (Enter para pular): ").strip()
if codigo:
    url_clima = f"http://servicos.cptec.inpe.br/XML/cidade/{codigo}/previsao.xml"
    clima = requests.get(url_clima, timeout=20)
    if clima.ok:
        print("\nPREVISAO CPTEC/INPE")
        print(clima.text[:3000])
    else:
        print("Nao foi possivel consultar a previsao do CPTEC/INPE.")
