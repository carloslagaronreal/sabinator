import requests
from bs4 import BeautifulSoup
import time
 
BASE_URL = "https://www.letras.com"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
 
 
def get_song_links(artist_url):
    soup = BeautifulSoup(requests.get(artist_url, headers=HEADERS).text, "html.parser")
 
    # La página incluye un top 20 antes del listado alfabético que se eliminan para no 
    # meter repetidos
    top = soup.find("ol", class_="cnt-list--num")
    if top:
        top.decompose()

    # Se itera sobre la parte del html que contiene todas las canciones y se almacenan los links
    links = [(t.get("title", ""), BASE_URL + t["href"])
             for t in soup.find_all("a", class_="songList-table-songName") if t.get("href")]
    print(f"{len(links)} canciones encontradas.")
    return links
 
 
def get_lyrics(url):
    r = requests.get(url, headers=HEADERS)
    r.encoding = "utf-8"  # forzamos utf-8 para evitar problemas con las tildes
    soup = BeautifulSoup(r.text, "html.parser")
 
    # Se accede a la parte del HTML que contiene la letra de la canción en cuestión 
    div = soup.find("div", class_="lyric-original")
    if not div:
        return None
 
    # Eliminamos divs internos que no forman parte de la canción y contaminarían el texto
    for tag in div.find_all("div"):
        tag.decompose()
 
    # Cada <p> es una estrofa y los <br> se convierten en saltos de línea
    return "\n\n".join(p.get_text(separator="\n").strip() for p in div.find_all("p"))
 
 
links = get_song_links(f"{BASE_URL}/joaquin-sabina/")
corpus = []
 
for i, (title, url) in enumerate(links, 1):
    print(f"[{i}/{len(links)}] {title}")
    lyrics = get_lyrics(url)
    if lyrics:
        corpus.append(f"<|song|>\n{lyrics}")
    time.sleep(1.5)  # pausa por posibles baneos de la página ante tantas peticiones
 
with open("sabina.txt", "w", encoding="utf-8") as f:
    f.write("\n\n".join(corpus))
 
print(f"{len(corpus)} canciones guardadas en sabina.txt")