import requests
from bs4 import BeautifulSoup
from collections import deque
import re
import time

start_urls = [
    # "https://en.wikipedia.org/wiki/Web_crawler",
    # "https://en.wikipedia.org/wiki/Artificial_intelligence",
    # "https://en.wikipedia.org/wiki/Machine_learning",
    # "https://www.bbc.com",
    # "https://www.cnn.com",
    # "https://www.nytimes.com",
    # "https://www.theguardian.com",
    # "https://www.techcrunch.com",
    "https://stackoverflow.com/questions",
    # "https://www.wikipedia.org"
]

max_depth = 10
crawl_delay = 1

def bfs_crawler(start_urls, search_pattern, max_depth=10):
    visitados = set()
    fila = deque([(url, 0) for url in start_urls])

    while fila:
        url_atual, profundidade = fila.popleft()
        if url_atual in visitados or profundidade > max_depth:
            continue

        try:
            resposta = requests.get(url_atual, timeout=5)
            if resposta.status_code != 200:
                continue
            html = resposta.text
        except:
            continue

        visitados.add(url_atual)
        print(f"[Profundidade {profundidade}] Visitando: {url_atual}")

        if re.search(search_pattern, html, re.IGNORECASE):
            soup = BeautifulSoup(html, "html.parser")
            paragrafos = soup.find_all("p")
            conteudo_relevante = []
            for p in paragrafos:
                if re.search(search_pattern, p.get_text(), re.IGNORECASE):
                    conteudo_relevante.append(p.get_text().strip())
            print(f"\n*** Encontrado '{search_pattern}' em {url_atual} ***\n")
            print("Conteúdo relevante:\n")
            for texto in conteudo_relevante:
                print("-", texto, "\n")
            return url_atual

        soup = BeautifulSoup(html, "html.parser")
        for link_tag in soup.find_all("a", href=True):
            link = link_tag['href']
            if link.startswith("/"):
                base = "/".join(url_atual.split("/")[:3])
                link = base + link
            elif not link.startswith("http"):
                continue

            if link not in visitados:
                fila.append((link, profundidade + 1))

        time.sleep(crawl_delay)

    print("Busca completa. Informação não encontrada.")
    return None

texto_busca = input("Digite o texto que deseja buscar: ")

encontrado = bfs_crawler(start_urls, texto_busca, max_depth)
if encontrado:
    print(f"\nInformação encontrada em: {encontrado}")
else:
    print("Informação não encontrada nos links visitados.")
