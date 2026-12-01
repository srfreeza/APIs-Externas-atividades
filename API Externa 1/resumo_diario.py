import os
import requests
from datetime import date

cidade = input("Digite a cidade: ").strip() or "Sao Paulo"
chave_clima = os.getenv("OPENWEATHER_KEY")
chave_noticias = os.getenv("NEWSAPI_KEY")
chave_cotacao = os.getenv("EXCHANGERATE_KEY")

print("\nRESUMO DIARIO")
print(date.today().strftime("%d/%m/%Y"))

if chave_clima:
    url = "https://api.openweathermap.org/data/2.5/weather"
    resposta = requests.get(url, params={"q": cidade, "appid": chave_clima, "units": "metric", "lang": "pt_br"}, timeout=20)
    if resposta.ok:
        dados = resposta.json()
        print(f"\nClima em {cidade}: {dados['weather'][0]['description']}")
        print(f"Temperatura: {dados['main']['temp']} °C")
        print(f"Umidade: {dados['main']['humidity']}%")
    else:
        print("\nNao foi possivel consultar o clima.")
else:
    print("\nConfigure OPENWEATHER_KEY para consultar o clima.")

if chave_noticias:
    resposta = requests.get("https://newsapi.org/v2/top-headlines", params={"country": "br", "apiKey": chave_noticias, "pageSize": 5}, timeout=20)
    if resposta.ok:
        print("\nPRINCIPAIS NOTICIAS")
        for noticia in resposta.json().get("articles", []):
            print("-", noticia.get("title"))
    else:
        print("\nNao foi possivel consultar as noticias.")
else:
    print("\nConfigure NEWSAPI_KEY para consultar as noticias.")

if chave_cotacao:
    url = f"https://v6.exchangerate-api.com/v6/{chave_cotacao}/pair/USD/BRL"
    resposta = requests.get(url, timeout=20)
    if resposta.ok and resposta.json().get("result") == "success":
        print(f"\nDolar: R$ {resposta.json()['conversion_rate']:.2f}")
    else:
        print("\nNao foi possivel consultar a cotacao.")
else:
    print("\nConfigure EXCHANGERATE_KEY para consultar a cotacao.")
