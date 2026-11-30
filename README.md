# A história econômica do Real

Linha do tempo da história econômica do Real, de 1992 a novembro de 2026, com fonte em cada fato. Cobre o que as decisões de governo pesaram no dólar, nos impostos e no custo de vida.

Página no ar: <https://notaboutdollar.github.io/historia-do-real/>

## Versões

- **v3 (site principal, na raiz):** linha do tempo horizontal. Ao rolar a página para baixo (ou deslizar no celular), tudo anda para o lado, de 1992 a 2026. Cada período tem uma foto de fundo com tratamento de jornal, e os acontecimentos sobem presos a uma linha, com visual de revista no estilo MAD. Código gerado com o Claude Code (`index.html`, `style.css`, `app.js`), sem frameworks nem build. Os dados vêm de `timeline.js`.
- **v1 (arquivo):** a primeira versão, em página única, com filtros, fica em <https://notaboutdollar.github.io/historia-do-real/v1/>. É um único `v1/index.html` autocontido, sem CDN.

As duas versões usam os mesmos dados (`timeline.json`). Qualquer hospedagem estática serve.

## Conteúdo do repositório

| Caminho | O que é |
| --- | --- |
| `index.html`, `style.css`, `app.js` | Site v3 (raiz do GitHub Pages) |
| `timeline.js` | Os mesmos dados de `timeline.json`, como `window.TIMELINE = …` (funciona até abrindo o arquivo direto, sem servidor) |
| `imagens/` | Fotos de fundo de cada período e `CREDITOS.md` |
| `v1/index.html` | Versão 1 (página única com filtros) |
| `timeline.json` | Fonte dos dados das duas versões |
| `build.py` | Regenera `v1/index.html` e `timeline.js` a partir do JSON |
| `pesquisa/` | Linha do tempo, números, fontes e os textos de cada governo |
| `pesquisa/dados/` | Recortes e séries usados na pesquisa (fontes públicas) |
| `docs/` | Prévias das páginas (desktop e celular); não entram no ar |

## Créditos das fotos

As fotos de fundo vêm do [Wikimedia Commons](https://commons.wikimedia.org/) e têm licença de uso livre (domínio público, CC BY, CC BY-SA ou equivalente). Autoria, licença e link de cada uma estão em [`imagens/CREDITOS.md`](imagens/CREDITOS.md) e no painel final do site.

## Atualizar o conteúdo

1. Edite `timeline.json` (não edite o HTML nem o `timeline.js` na mão).
2. Na raiz do repositório, rode:

```bash
python3 build.py
```

Isso regenera `v1/index.html` e `timeline.js`. O site v3 lê `timeline.js`, então ele se atualiza sozinho.

Para atualizar um governo (ou acrescentar fato novo), edite o objeto correspondente em `governments` e preencha `period`, `president`, `numbers`, `summary`, `events`, `debate` (se houver) e `unconfirmed`, no mesmo formato dos governos já incluídos (`itamar` a `lula3`). Todos os governos de 1992 a novembro de 2026 já estão como `"pronto"`. O de Lula 3 tem `"ongoing": true` (selo “em curso”); números de 2026 são parciais, até a data de corte, sem previsão. Para uma atualização, edite o objeto correspondente e, se houver fonte nova, inclua em `sources` (código `F202` em diante). Depois rode o build.

Regras do conteúdo: só entre o que estiver nas fontes da pesquisa; sem fonte confirmada, use `"unconfirmed": true` e o selo “não confirmado”. Valores em moeda da época são nominais, salvo aviso. Fato e interpretação vão em campos separados.

Atenção às séries de carga tributária: Itamar usa Varsano/IPEA (F19); FHC 1, a série antiga da Receita (F30); FHC 2, a série da Receita de 2002 (F47); Lula 1, as duas séries da Receita (nova de 2007, com PIB revisado, e antiga de 2005; F70); Lula 2, as publicações da Receita de 2009 e 2011 (F84) e a reescrita de out/2015 (F89); Dilma 1, a série de out/2015 e as publicações anteriores com PIB antigo (F89); Dilma 2, as publicações de 2016 e 2017 (F109); Temer, as da Receita de 2017, 2018 e 2019 (F130); Bolsonaro, Tesouro (CTB do Governo Geral) e Receita Federal, que não batem (F168); Lula 3, Tesouro (F199: 32,44 / 32,32 / 32,40) e Receita 32,11% em 2023 (só busca). **Não misture as séries.**

Dívida bruta: a série atual do BC é a SGS 13762; a SGS 4537 é outro conceito (não chame de “série atual”). Reservas: a SGS 3546 é o conceito caixa (confere com a SGS 13621 em set/1998–dez/2017, F134), não liquidez. Dilma 2 vai até o afastamento (12/05/2016); Temer começa em 12/05/2016 (interino até 31/08). Números de 2016 devem distinguir jan–mai (Dilma), jun–dez (Temer) e o ano inteiro (misto). O PIB de 2016 não pode ser dividido. Bolsonaro cobre quatro anos inteiros (2019–2022), sem ano misto. Lula 3 está em curso (01/01/2023 a 26/11/2026): cada série tem data de corte (dólar 25/11/2026, Selic 26/11/2026, IPCA out/2026 etc.) e todo número de 2026 é parcial, sem previsão. O EMBI+ termina em 30/07/2024; depois o risco-país aparece como CDS de 5 anos (outra medida). O IBGE revisou o PIB em 2007 e depois: toda % do PIB depende da versão (aviso `gdpRevisionWarning` em `meta`).
