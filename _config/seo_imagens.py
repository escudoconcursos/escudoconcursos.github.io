"""SEO de imagem nas páginas indexáveis (06/12/2026).

Leitura do Search Console de 06/12: os guias /concurso-*/ somam 58 mil das 86 mil impressões de 28 dias,
mas estavam sem og:image, sem imagem no Article e com twitter:card "summary". Hubs, amostras e simulados
também não tinham imagem. Este script, idempotente e chamado no fim do aplicar.py, faz em toda página
indexável (sem noindex):

  1. <meta name="robots" content="max-image-preview:large"> (deixa o Google usar a imagem grande no
     resultado e no Discover), quando a página não tem meta robots;
  2. og:image (+ tipo, largura, altura e alt) quando falta: guia usa a imagem do curso do "Ver o curso",
     amostra usa a do curso pai, simulado a do curso que ele cita; o resto usa og-escudo.jpg;
  3. twitter:card summary_large_image quando há og:image;
  4. "image" no JSON-LD Article que não tem imagem.

Não mexe em texto, preço, cupom nem em bloco de outra frente: só no <head> e no JSON-LD.
"""
import json, pathlib, re, html

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((RAIZ / "_config" / "site.json").read_text(encoding="utf-8"))
BASE = (CFG.get("url_base") or "https://escudoconcursos.com.br/").rstrip("/") + "/"
PADRAO = "assets/img/og-escudo.jpg"
ROBOTS = '<meta name="robots" content="max-image-preview:large">'


def og_de(pagina):
    """Caminho relativo (assets/img/...) da og:image de uma página do site, ou None."""
    p = RAIZ / pagina / "index.html"
    if not p.exists():
        return None
    m = re.search(r'<meta property="og:image" content="([^"]+)"', p.read_text(encoding="utf-8"))
    if not m:
        return None
    u = m.group(1)
    return u[len(BASE):] if u.startswith(BASE) else None


def imagem_para(rel, s):
    partes = rel.split("/")
    if len(partes) == 3 and partes[1] == "amostra":
        return og_de(partes[0]) or PADRAO
    m = re.search(r'class="topo-link" href="/([^"/]+)/"', s)
    if m and og_de(m.group(1)):
        return og_de(m.group(1))
    if partes[0].startswith("simulado-"):
        for alvo in re.findall(r'href="\.\./([a-z0-9-]+)/"', s):
            if og_de(alvo):
                return og_de(alvo)
    return PADRAO


def trata(p):
    rel = p.relative_to(RAIZ).as_posix()
    s = p.read_text(encoding="utf-8")
    if 'name="robots"' in s and "noindex" in s:
        return False
    if "<head>" not in s:
        return False
    novo = s
    if 'name="robots"' not in novo:
        novo = re.sub(r'(<meta name="viewport"[^>]*>)', r"\1\n" + ROBOTS, novo, count=1)
    img = None
    m = re.search(r'<meta property="og:image" content="([^"]+)"', novo)
    if m:
        img = m.group(1)
    elif 'property="og:url"' in novo:
        caminho = imagem_para(rel, novo)
        img = BASE + caminho
        t = re.search(r"<title>(.*?)</title>", novo, re.S)
        alt = html.escape(html.unescape(t.group(1).strip()) if t else "ESCUDO Concursos", quote=True)
        tags = ('<meta property="og:image" content="%s" data-abs="%s">\n'
                '<meta property="og:image:type" content="image/jpeg">\n'
                '<meta property="og:image:width" content="1200">\n'
                '<meta property="og:image:height" content="630">\n'
                '<meta property="og:image:alt" content="%s">') % (img, caminho, alt)
        novo = re.sub(r'(<meta property="og:url"[^>]*>)', lambda x: x.group(1) + "\n" + tags, novo, count=1)
    if img:
        novo = novo.replace('<meta name="twitter:card" content="summary">',
                            '<meta name="twitter:card" content="summary_large_image">', 1)

        def com_imagem(b):
            bloco = b.group(0)
            if '"@type": "Article"' not in bloco or re.search(r'^\s*"image"\s*:', bloco, re.M):
                return bloco
            return bloco.replace('"@type": "Article",', '"@type": "Article",\n "image": %s,' % json.dumps(img), 1)

        novo = re.sub(r'<script type="application/ld\+json">.*?</script>', com_imagem, novo, flags=re.S)
    if novo != s:
        p.write_text(novo, encoding="utf-8")
        return True
    return False


def main():
    mudou = 0
    for p in sorted(RAIZ.glob("**/index.html")):
        rel = p.relative_to(RAIZ).as_posix()
        if rel.startswith(("_config/", ".git/", "assets/")):
            continue
        mudou += trata(p)
    print("seo_imagens: %d páginas ajustadas" % mudou)


if __name__ == "__main__":
    main()
