# Classificação de vinhos

Aplicação acadêmica com Flask, HTML, CSS e JavaScript. O back-end carrega
na inicialização o pipeline SVM treinado no notebook Wine. O pipeline inclui
o normalizador min-max, por isso o formulário recebe os valores originais.

## Execução local

Com Python 3.11 ou 3.12, abra o terminal na pasta que contém app.py e execute:

```bash
python -m pip install -r requirements.txt
python -m flask --app app run
```

Abra http://127.0.0.1:5000 no navegador. Use o menu para abrir **Classificar**
ou consultar as métricas em **Modelo**. No formulário, preencha os 13 campos
e selecione **Prever classe**. O botão **Preencher exemplo** insere a amostra abaixo. A saída é uma das classes do dataset (1, 2 ou 3).

## Amostra para experimentar

Preencha os campos na ordem em que aparecem no formulário com estes valores:

```text
14.23, 1.71, 2.43, 15.6, 127, 2.8, 3.06, 0.28, 2.29, 5.64, 1.04, 3.92, 1065
```

A classe prevista para essa amostra é 1.

## Testes automatizados

No terminal, a partir da pasta que contém app.py e com o ambiente virtual
ativado, instale as dependências de desenvolvimento e execute o Pytest:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

A suíte usa o cliente de testes do Flask. Ela verifica a presença dos campos
do formulário, a navegação entre páginas, a previsão de uma amostra conhecida,
as respostas a requisições inválidas e o F1 macro do pipeline exportado.

## Swagger UI

Com o servidor ligado, abra [a documentação da API](http://127.0.0.1:5000/docs).
Expanda **POST /api/predicao**, clique em **Try it out** e depois em **Execute**.
A amostra preenchida retorna `{"classe": 1}`. A especificação OpenAPI em JSON
está disponível em [openapi.json](http://127.0.0.1:5000/openapi.json).

## Docker

Com o Docker em execução, rode estes comandos na pasta que contém o Dockerfile.

```bash
docker build -t wine-app .
docker run --rm -p 127.0.0.1:8000:8000 wine-app
```

Abra [a aplicação](http://127.0.0.1:8000/) ou
[o Swagger UI](http://127.0.0.1:8000/docs). O pipeline e os arquivos do Swagger
estão incluídos na imagem. Pressione **Control + C** para parar o contêiner.
