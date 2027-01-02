# Lyrebird.nlp

**Escute. Conte. Entenda.** · *Hear it. Count it. Mean it.*

Jogo gratuito e bilíngue (PT/EN) para aprender **processamento de linguagem natural (NLP) e text mining** com Python: expressões regulares, tokenização, TF-IDF, busca, classificação, análise de sentimento, entidades, anonimização, temas, Word2Vec e BERT, sempre com medida, leitura dos erros e limites. É o 52º jogo da [Code Fauna](https://yucavalcante.com/code-fauna/).

- Jogar: https://yucavalcante.com/lyrebird-nlp/
- Ementa: https://yucavalcante.com/lyrebird-nlp/ementa/
- Aulas para ler, sem JavaScript: https://yucavalcante.com/lyrebird-nlp/aulas/

## O que tem

- 12 mundos, 36 missões, um caso novo em cada uma e um projeto final com nota. Cerca de 16 horas.
- **Peças de tipografia**: ligar etapas de limpeza e ver o que cada uma apaga, cortar um texto em tokens, fundir pares como o BPE, contar, marcar entidades, escrever regex, rotular e medir o acordo, adivinhar a palavra coberta.
- **Bancada**: preveja, escolha a configuração, rode, leia o caderno e abra a gaveta dos erros.
- **Python de verdade** no navegador (Pyodide), com scikit-learn e NLTK.
- **Oficina livre**: contar e procurar nos seus textos, sem enviar nada; as bancadas sem objetivo; e um cartaz com tipos de madeira.
- Três cadernos do Google Colab (`cadernos/`): temas, Word2Vec e FastText, e o ajuste fino do BERTimbau.
- Certificado, revisão espaçada, "Já sei um pouco" e conta.

## As cartas e as medidas

São 325 cartas escritas para o jogo, em português, com acento, gíria, ironia e variação regional (`ferramentas/dados/cartas.txt` e `cadernos/cartas.csv`). Nenhuma é de pessoa real. Os resultados das bancadas ficam em `conteudo/medidas.json`. Os do scikit-learn e do NLTK são refeitos e conferidos em todo pull request. Os do [BERTimbau](https://github.com/neuralmind-ai/portuguese-bert) (MIT) e dos vetores do [spaCy](https://spacy.io/models/pt) (CC BY-SA 4.0) foram medidos uma vez com `ferramentas/medir_modelos.py`, e o jogo diz isso na tela.

## Como mexer

Site estático, sem etapa de build. Para abrir: `python3 -m http.server 8765` na raiz.

| Onde | O quê |
| --- | --- |
| `ferramentas/ato1.py` a `ato4.py`, `projeto_final.py` | missões e projeto, nos dois idiomas |
| `ferramentas/gerar_conteudo.py`, `gerar_paginas.py`, `gerar_cadernos.py` | escrevem `conteudo/jogo.json`, as páginas e os cadernos |
| `ferramentas/gerar_medidas.py`, `medir_modelos.py` | calculam os resultados das bancadas |
| `ferramentas/arte/` | imprime cenas, personagens e peças, com entintagem e falhas de tinta |
| `js/jogo/tipos.js`, `bancada.js`, `medidas.js` | os exercícios com peças, as bancadas e os quadros de resultado |
| `js/jogo/oficina.js`, `textos.js` | a oficina livre e as contas de texto feitas no aparelho |

## Testes

```sh
pip install scikit-learn==1.8.0 nltk==3.9.4
for g in conteudo medidas paginas cadernos; do python3 ferramentas/gerar_$g.py --conferir; done
python3 ferramentas/conferir_respostas.py && python3 ferramentas/conferir_codigo.py && node ferramentas/conferir_exercicios.mjs
mkdir -p code-fauna/js && echo "// vazio" > code-fauna/js/medicao.js
npm install --no-save playwright axe-core && python3 -m http.server 8765 &
node testes/jogo.mjs && node testes/conta.mjs && node testes/acessibilidade.mjs
```

## Licenças

Código sob AGPL-3.0 (`LICENSE`); conteúdo educacional e arte sob CC BY-NC-SA 4.0 (`LICENSE-CONTEUDO`). Fontes tipográficas sob SIL OFL (`fontes/`). Nome e logo seguem a política de marca da Code Fauna.
