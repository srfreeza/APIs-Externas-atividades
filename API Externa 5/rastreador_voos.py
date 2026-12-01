import requests
import folium

print("Informe uma area do Brasil. Exemplo: latitude -34 a 5 e longitude -74 a -34.")
lat_min = float(input("Latitude minima: ") or "-34")
lat_max = float(input("Latitude maxima: ") or "5")
lon_min = float(input("Longitude minima: ") or "-74")
lon_max = float(input("Longitude maxima: ") or "-34")

url = "https://opensky-network.org/api/states/all"
resposta = requests.get(url, params={"lamin": lat_min, "lamax": lat_max, "lomin": lon_min, "lomax": lon_max}, timeout=30)
if not resposta.ok:
    print("Erro ao consultar a OpenSky:", resposta.status_code)
    raise SystemExit

estados = resposta.json().get("states") or []
if not estados:
    print("Nenhuma aeronave encontrada nessa area.")
    raise SystemExit

mapa = folium.Map(location=[(lat_min + lat_max) / 2, (lon_min + lon_max) / 2], zoom_start=4)
for voo in estados:
    longitude = voo[5]
    latitude = voo[6]
    if latitude is not None and longitude is not None:
        nome = voo[1] or voo[0]
        altitude = voo[7]
        folium.Marker([latitude, longitude], popup=f"{nome} | Altitude: {altitude} m").add_to(mapa)

arquivo = "mapa_voos.html"
mapa.save(arquivo)
print("Aeronaves encontradas:", len(estados))
print("Mapa salvo em", arquivo, "- abra esse arquivo no navegador.")
