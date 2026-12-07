# Educar Filhos: uma Escolha Intencional — versão online inicial

Esta pasta contém a página inicial e nove capítulos para leitura em celular. Os textos são gerados a partir dos arquivos Markdown em `../_livro_revisado`; as fontes originais não são alteradas.

Para atualizar as páginas depois de revisar os capítulos:

```powershell
python _site_prototipo/build.py
```

Para conferir a versão no navegador, na raiz do projeto:

```powershell
python -m http.server 8765 --directory _site_prototipo
```

Abra `http://localhost:8765/`. Também é possível abrir `index.html` diretamente. O tamanho de fonte, o tema e o ponto de leitura são guardados apenas no navegador do leitor. A fonte externa tem substitutas locais caso a conexão esteja indisponível.

Esta é uma versão local para avaliação editorial e visual; não foi publicada na internet.
