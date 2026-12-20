# Wine | Classificação de cultivares

MVP de classificação supervisionada multiclasse. A aplicação recebe 13 medições químicas de uma amostra de vinho e prevê a classe da cultivar de uva, identificada por 1, 2 ou 3. O projeto usa o [dataset Wine da UCI](https://archive.ics.uci.edu/dataset/109/wine).

## Estrutura do repositório

| Caminho | Conteúdo |
|---|---|
| [notebook/relatorio_wine.ipynb](notebook/relatorio_wine.ipynb) | Treinamento, validação cruzada, gráficos, avaliação e exportação |
| [wine_app/](wine_app/) | Aplicação Flask, interface HTML/CSS/JavaScript, Swagger UI, Dockerfile, modelo e testes |
| [video/demonstracao.mp4](video/demonstracao.mp4) | Demonstração da previsão pela interface |

## Modelo

O notebook compara KNN, Árvore de Classificação, Naive Bayes gaussiano e SVM. Das 178 amostras, 142 foram reservadas para treino e 36 para teste. Os hiperparâmetros e as transformações foram comparados com validação cruzada estratificada de cinco dobras no conjunto de treino.

O SVM com kernel RBF e normalização min-max obteve o maior F1 macro médio na validação cruzada. No conjunto de teste, o SVM e o KNN acertaram as 36 amostras. O Flask carrega o pipeline exportado em `modelo_wine.joblib` e recebe os valores químicos nas escalas originais.

### Executar o notebook no Google Colab

Importe o notebook no [Google Colab](https://colab.research.google.com/) e selecione **Ambiente de execução → Executar tudo**. O notebook carrega o dataset pelo scikit-learn e exporta o pipeline de forma independente da aplicação. Para salvar uma cópia no repositório, use **Arquivo → Salvar uma cópia no GitHub**.

## Executar com Docker

Com o Docker em execução, abra o terminal na raiz do repositório e rode:

```bash
cd wine_app
docker build -t wine-app .
docker run --rm -p 127.0.0.1:8000:8000 wine-app
```

- [Aplicação](http://127.0.0.1:8000/)
- [Swagger UI](http://127.0.0.1:8000/docs)
- [Especificação OpenAPI em JSON](http://127.0.0.1:8000/openapi.json)

## Executar localmente com Python

Com Python 3.12, a partir da raiz do repositório no macOS ou Linux:

```bash
cd wine_app
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app app run
```

Abra [a aplicação local](http://127.0.0.1:5000/) ou [o Swagger local](http://127.0.0.1:5000/docs).

## Fazer uma previsão

Na página **Classificar**, clique em **Preencher exemplo** e depois em **Prever classe**. O resultado esperado é **Classe prevista: 1**.

No Swagger UI, expanda **POST /api/predicao**, clique em **Try it out** e depois em **Execute** para enviar a amostra de exemplo. A resposta esperada é HTTP 200 com:

```json
{"classe": 1}
```

## Executar os testes

Na pasta `wine_app`, com o ambiente virtual ativado:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

A suíte tem 15 testes que cobrem a navegação, o formulário, a API de previsão, o exemplo documentado no Swagger, as entradas inválidas e o desempenho do pipeline exportado no conjunto de teste.
