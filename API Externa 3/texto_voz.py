import os
import requests
import pyttsx3

texto = input("Digite um texto para analisar e ouvir: ").strip()
if not texto:
    raise SystemExit

token = os.getenv("HF_TOKEN")
if not token:
    print("Configure a variavel HF_TOKEN para usar a analise de sentimento.")
    raise SystemExit

url = "https://router.huggingface.co/hf-inference/models/cardiffnlp/twitter-xlm-roberta-base-sentiment"
resposta = requests.post(url, headers={"Authorization": f"Bearer {token}"}, json={"inputs": texto}, timeout=60)

if not resposta.ok:
    print("Erro na analise:", resposta.status_code, resposta.text[:300])
    raise SystemExit

resultado = resposta.json()
if isinstance(resultado, list) and resultado and isinstance(resultado[0], list):
    resultado = resultado[0]
melhor = max(resultado, key=lambda item: item["score"])
sentimento = melhor["label"].lower()
print("Sentimento:", sentimento)
print("Confianca:", round(melhor["score"] * 100, 1), "%")

voz = pyttsx3.init()
if "positive" in sentimento or "positivo" in sentimento:
    print("O texto parece positivo.")
elif "negative" in sentimento or "negativo" in sentimento:
    print("O texto parece negativo.")
else:
    print("O texto parece neutro.")
voz.say(texto)
voz.runAndWait()
