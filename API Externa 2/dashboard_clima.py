import os
import requests
import pandas as pd
import matplotlib.pyplot as plt

chave = os.getenv("OPENWEATHER_KEY")
if not chave:
    print("Configure a variavel OPENWEATHER_KEY.")
    raise SystemExit

cidades = input("Digite as cidades separadas por virgula: ").split(",")
dados = []

for cidade in cidades:
    cidade = cidade.strip()
    resposta = requests.get("https://api.openweathermap.org/data/2.5/weather",
                            params={"q": cidade, "appid": chave, "units": "metric", "lang": "pt_br"},
                            timeout=20)
    if resposta.ok:
        clima = resposta.json()
        dados.append({"Cidade": cidade, "Temperatura": clima["main"]["temp"],
                      "Umidade": clima["main"]["humidity"], "Pressao": clima["main"]["pressure"],
                      "Clima": clima["weather"][0]["description"]})
    else:
        print("Nao foi possivel consultar", cidade)

if dados:
    tabela = pd.DataFrame(dados)
    print(tabela.to_string(index=False))
    tabela.plot(x="Cidade", y="Temperatura", kind="bar", legend=False, title="Temperatura por cidade")
    plt.ylabel("Temperatura (C)")
    plt.tight_layout()
    plt.show()
else:
    print("Nenhum dado foi encontrado.")
