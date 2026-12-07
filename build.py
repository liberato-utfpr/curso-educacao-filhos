"""Gera a prévia estática do livro a partir do capítulo revisado."""

from __future__ import annotations

import html
import re
import unicodedata
from pathlib import Path
from shutil import copyfile


ROOT = Path(__file__).resolve().parent
SOURCES = sorted((ROOT.parent / "_livro_revisado").glob("Capítulo [0-9][0-9] - *.md"))
TITLE = "Educar Filhos: uma Escolha Intencional"
SUBTITLE = "Um caminho bíblico para cuidar, corrigir e abençoar"
AUTHORS = "Rafael Liberato e Michele Mandelli Liberato"

CHAPTERS = [
    "Casamento: O Fundamento da Família",
    "O Papel do Pai",
    "O Papel da Mãe",
    "A Consciência do Filho",
    "Conhecendo o seu filho",
    "Respeito",
    "Obediência",
    "Disciplina",
    "O Poder da Bênção dos Pais",
]


def slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = "".join(c for c in value if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def inline(value: str) -> str:
    value = html.escape(value.strip())
    value = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", value)
    value = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", value)
    value = re.sub(r"(?<!\w)_(.+?)_(?!\w)", r"<em>\1</em>", value)
    return value


def render_markdown(source: str) -> str:
    lines = source.splitlines()
    parts: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        picture = re.fullmatch(r"!\[([^]]+)\]\(\./([^)]+)\)", line.strip())
        if picture:
            parts.append(f'<figure><img src="{html.escape(picture[2], quote=True)}" alt="{html.escape(picture[1], quote=True)}" loading="lazy"></figure>')
            i += 1
            continue
        heading = re.match(r"^(#{2,3})\s+(.+)$", line)
        if heading:
            level, label = len(heading[1]), heading[2].strip()
            parts.append(f'<h{level} id="{slug(label)}">{inline(label)}</h{level}>')
            i += 1
            continue
        if line.startswith(">"):
            quote: list[str] = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(lines[i][1:].strip())
                i += 1
            paragraphs: list[str] = []
            current: list[str] = []
            for segment in quote + [""]:
                if segment:
                    current.append(inline(segment))
                elif current:
                    paragraphs.append("<p>" + "<br>".join(current) + "</p>")
                    current = []
            parts.append('<blockquote class="scripture">' + "".join(paragraphs) + "</blockquote>")
            continue
        ordered = re.match(r"^\d+\.\s+(.+)$", line)
        if ordered:
            entries = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i]):
                entries.append(re.sub(r"^\d+\.\s+", "", lines[i]))
                i += 1
            parts.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in entries) + "</ol>")
            continue
        if re.match(r"^[-*]\s+", line):
            entries = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i]):
                entries.append(re.sub(r"^[-*]\s+", "", lines[i]))
                i += 1
            parts.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in entries) + "</ul>")
            continue
        paragraph = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{2,3}\s|>|\d+\.\s|[-*]\s|!\[)", lines[i]):
            paragraph.append(lines[i].strip())
            i += 1
        parts.append("<p>" + inline(" ".join(paragraph)) + "</p>")
    return "\n".join(parts)


def page(body: str, page_title: str, description: str) -> str:
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta name="robots" content="noindex, nofollow">
  <meta name="description" content="{html.escape(description, quote=True)}">
  <title>{html.escape(page_title)} · {html.escape(TITLE)}</title>
  <link rel="stylesheet" href="styles.css">
  <script src="reader.js" defer></script>
</head>
<body>{body}</body>
</html>
'''


def home() -> str:
    chapters = "\n".join(
        f'<li class="chapter-item">'
        f'<span class="chapter-number">{i:02}</span>'
        f'<a href="capitulo-{i:02}.html">{html.escape(name)}<span aria-hidden="true"> ↗</span></a>'
        f'</li>' for i, name in enumerate(CHAPTERS, 1)
    )
    body = f'''
<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>
<header class="site-header wrap"><span class="wordmark">EF<span aria-hidden="true">✳</span></span><span class="header-label">Livro digital · Versão inicial</span></header>
<main id="conteudo">
  <section class="hero wrap" aria-labelledby="book-title">
    <div class="hero-copy"><p class="eyebrow">Uma leitura para a vida em família</p>
      <h1 id="book-title">Educar Filhos:<br><em>uma Escolha Intencional</em></h1>
      <p class="subtitle">{SUBTITLE}</p>
      <p class="byline">Rafael Liberato <span aria-hidden="true">&</span> Michele Mandelli Liberato</p>
      <a class="primary-link" href="capitulo-01.html" data-resume>Começar a leitura <span aria-hidden="true">↗</span></a>
    </div>
    <div class="hero-art" aria-hidden="true"><div class="orbit orbit-one"></div><div class="orbit orbit-two"></div><div class="orbit orbit-three"></div><div class="seed"><span></span></div><p>Presença<br>que cria raízes.</p></div>
  </section>
  <section class="overview wrap" aria-labelledby="about-title"><div class="section-mark">01 / 02</div><div>
    <h2 id="about-title">Uma escolha feita todos os dias.</h2>
    <p>Educar filhos envolve conhecer seu coração, ensinar a verdade, corrigir com amor e abençoar em voz alta. Este livro acompanha pais e mães nesse caminho, à luz da Palavra de Deus.</p>
  </div></section>
  <section class="contents wrap" id="sumario" aria-labelledby="contents-title"><div class="section-heading"><div><p class="eyebrow">Percurso do livro</p><h2 id="contents-title">Sumário</h2></div><span>Nove capítulos</span></div>
    <p class="preview-note">Escolha um capítulo para começar ou siga a leitura em sequência.</p>
    <ol class="chapter-list">{chapters}</ol>
  </section>
</main>
<footer class="site-footer wrap"><span>{html.escape(TITLE)}</span><span>Rafael & Michele · Versão inicial</span></footer>
'''
    return page(body, "Início", SUBTITLE)


def chapter(source: str, number: int) -> str:
    lines = source.splitlines()
    assert lines[0].startswith("# ")
    title = lines[0][2:].strip()
    content = "\n".join(line for line in lines[1:] if not line.startswith("@Rafael Liberato e @Michele Mandelli Liberato"))
    sections = [m.group(1) for m in re.finditer(r"^## (.+)$", content, re.M)
                if re.match(r"(?:\d+\.|Conclusão|Desafio da semana)", m.group(1))]
    contents = "\n".join(f'<li><a href="#{slug(x)}">{html.escape(x)}</a></li>' for x in sections)
    next_link = (f'<a href="capitulo-{number + 1:02}.html">Próximo capítulo: {html.escape(CHAPTERS[number])} →</a>'
                 if number < len(CHAPTERS) else '<a href="index.html#sumario">Voltar ao sumário ↗</a>')
    previous_link = (f'<a href="capitulo-{number - 1:02}.html">← Capítulo anterior</a>'
                     if number > 1 else '<a href="index.html#sumario">← Sumário</a>')
    body = f'''
<a class="skip-link" href="#texto">Pular para o capítulo</a>
<div class="reading-progress" aria-hidden="true"><span id="reading-progress-bar"></span></div>
<header class="reader-header"><div class="reader-header-inner wrap"><a class="wordmark" href="index.html" aria-label="Voltar ao início">EF<span aria-hidden="true">✳</span></a>
  <a class="back-link" href="index.html#sumario">← Sumário</a><div class="reader-tools" aria-label="Ajustes de leitura"><button type="button" id="font-down" aria-label="Diminuir tamanho do texto">A−</button><button type="button" id="font-up" aria-label="Aumentar tamanho do texto">A+</button><button type="button" id="theme-toggle" aria-label="Alternar tema de leitura">◐</button></div></div></header>
<main id="texto" class="reading-shell" data-chapter="{number:02}"><div class="reading-kicker"><span>Capítulo {number:02} de {len(CHAPTERS):02}</span><span class="kicker-line"></span><span>{html.escape(CHAPTERS[number - 1].split(':')[0])}</span></div>
  <h1>{html.escape(title)}</h1>
  <details class="in-this-chapter"><summary>Neste capítulo <span aria-hidden="true">⌄</span></summary><nav aria-label="Seções deste capítulo"><ol>{contents}</ol></nav></details>
  <article class="chapter-body">{render_markdown(content)}</article>
  <div class="chapter-end"><span class="end-ornament" aria-hidden="true">✳</span><p>Você concluiu o capítulo {number:02}.</p><nav aria-label="Navegação entre capítulos">{previous_link}{next_link}</nav></div>
</main>
<footer class="site-footer wrap"><span>{html.escape(TITLE)}</span><span>Capítulo {number:02} · Versão inicial</span></footer>
'''
    return page(body, title, f"Capítulo {number} do livro Educar Filhos: uma Escolha Intencional")


if __name__ == "__main__":
    assert len(SOURCES) == len(CHAPTERS), "A quantidade de capítulos não corresponde ao sumário."
    (ROOT / "index.html").write_text(home(), encoding="utf-8")
    for number, source_file in enumerate(SOURCES, 1):
        (ROOT / f"capitulo-{number:02}.html").write_text(chapter(source_file.read_text(encoding="utf-8"), number), encoding="utf-8")
    copyfile(ROOT.parent / "_livro_revisado" / "fluxograma.png", ROOT / "fluxograma.png")
    print("Livro digital gerado: página inicial e nove capítulos.")
