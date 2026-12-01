import os
import requests
import pandas as pd
import matplotlib.pyplot as plt
import folium
from datetime import date, timedelta

chave = os.getenv("NASA_KEY", "DEMO_KEY")
inicio = input("Data inicial (AAAA-MM-DD) ou Enter para os ultimos 7 dias: ").strip()
fim = input("Data final (AAAA-MM-DD) ou Enter para hoje: ").strip()
if not inicio:
    inicio = (date.today() - timedelta(days=7)).isoformat()
if not fim:
    fim = date.today().isoformat()

apod = requests.get("https://api.nasa.gov/planetary/apod", params={"api_key": chave}, timeout=30)
if apod.ok:
    dados_apod = apod.json()
    print("\nIMAGEM ASTRONOMICA DO DIA")
    print(dados_apod.get("title"))
    print(dados_apod.get("url"))
    print(dados_apod.get("explanation", "")[:500])
else:
    print("Nao foi possivel consultar a APOD.")

asteroides = requests.get("https://api.nasa.gov/neo/rest/v1/feed", params={"start_date": inicio, "end_date": fim, "api_key": chave}, timeout=30)
if asteroides.ok:
    lista = []
    for dia in asteroides.json().get("near_earth_objects", {}).values():
        for item in dia:
            aproximacao = item.get("close_approach_data", [{}])[0]
            lista.append({"Nome": item["name"], "Diametro (m)": item["estimated_diameter"]["meters"]["estimated_diameter_max"], "Distancia (km)": float(aproximacao.get("miss_distance", {}).get("kilometers", 0)), "Velocidade (km/h)": float(aproximacao.get("relative_velocity", {}).get("kilometers_per_hour", 0))})
    if lista:
        tabela = pd.DataFrame(lista)
        print("\nASTEROIDES PROXIMOS")
        print(tabela.head(10).to_string(index=False))
        tabela.plot.scatter(x="Distancia (km)", y="Velocidade (km/h)", title="Distancia e velocidade dos asteroides")
        plt.tight_layout()
        plt.show()
else:
    print("Nao foi possivel consultar os asteroides:", asteroides.status_code)

exoplanetas = requests.get("https://exoplanetarchive.ipac.caltech.edu/TAP/sync", params={"query": "select pl_discmethod, count(*) as total from ps group by pl_discmethod", "format": "json"}, timeout=30)
if exoplanetas.ok:
    dados = exoplanetas.json()
    if dados:
        tabela = pd.DataFrame(dados).dropna()
        print("\nEXOPLANETAS POR METODO")
        print(tabela.to_string(index=False))
        coluna_metodo = next((c for c in tabela.columns if "discmethod" in c.lower()), None)
        coluna_total = next((c for c in tabela.columns if "total" in c.lower()), None)
        if coluna_metodo and coluna_total:
            tabela[coluna_total] = pd.to_numeric(tabela[coluna_total], errors="coerce")
            tabela.plot(x=coluna_metodo, y=coluna_total, kind="bar", legend=False, title="Metodos de descoberta de exoplanetas")
            plt.tight_layout()
            plt.show()

eventos = requests.get("https://eonet.gsfc.nasa.gov/api/v3/events", params={"status": "open", "limit": 100}, timeout=30)
if eventos.ok:
    mapa = folium.Map(location=[0, 0], zoom_start=2)
    quantidade = 0
    for evento in eventos.json().get("events", []):
        for geometria in evento.get("geometry", []):
            coordenadas = geometria.get("coordinates")
            if geometria.get("type") == "Point" and coordenadas:
                folium.Marker([coordenadas[1], coordenadas[0]], popup=evento.get("title", "Evento natural")).add_to(mapa)
                quantidade += 1
    mapa.save("eventos_naturais.html")
    print("\nMapa de eventos naturais salvo em eventos_naturais.html. Pontos:", quantidade)
else:
    print("Nao foi possivel consultar eventos naturais.")
