import os
import re
import requests
from collections import Counter
import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud

chave = os.getenv("NEWSAPI_KEY")
if not chave:
    print("Configure a variavel NEWSAPI_KEY antes de executar.")
    raise SystemExit

tema = input("Qual tema deseja pesquisar? ").strip() or "tecnologia"
resposta = requests.get("https://newsapi.org/v2/everything", params={"q": tema, "language": "pt", "sortBy": "publishedAt", "pageSize": 50, "apiKey": chave}, timeout=20)
if not resposta.ok:
    print("Erro na API:", resposta.status_code, resposta.text[:300])
    raise SystemExit

noticias = resposta.json().get("articles", [])
if not noticias:
    print("Nenhuma noticia encontrada.")
    raise SystemExit

palavras_vazias = {"para", "com", "uma", "que", "por", "dos", "das", "mais", "como", "sobre", "entre", "esta", "esse", "isso", "the", "and", "for", "from"}
texto = " ".join((n.get("title") or "") + " " + (n.get("description") or "") for n in noticias).lower()
palavras = re.findall(r"[a-zá-ú]{4,}", texto)
contagem = Counter(p for p in palavras if p not in palavras_vazias)

print("\nNOTICIAS")
for noticia in noticias[:10]:
    print("-", noticia.get("title"))
    print(noticia.get("url"))

tabela = pd.DataFrame(contagem.most_common(10), columns=["Palavra", "Frequencia"])
print("\nPALAVRAS MAIS FREQUENTES")
print(tabela.to_string(index=False))
tabela.plot(x="Palavra", y="Frequencia", kind="bar", legend=False, title=f"Palavras sobre {tema}")
plt.tight_layout()
plt.show()

nuvem = WordCloud(width=900, height=450, background_color="white").generate_from_frequencies(contagem)
plt.imshow(nuvem, interpolation="bilinear")
plt.axis("off")
plt.show()
