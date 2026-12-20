"""Aplicação Flask para servir o pipeline Wine exportado no notebook."""

import math
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
modelo = joblib.load(Path(__file__).with_name("modelo_wine.joblib"))

ROTULOS = {
    "alcohol": "Teor alcoólico",
    "malic_acid": "Ácido málico",
    "ash": "Cinzas",
    "alcalinity_of_ash": "Alcalinidade das cinzas",
    "magnesium": "Magnésio",
    "total_phenols": "Fenóis totais",
    "flavanoids": "Flavonoides",
    "nonflavanoid_phenols": "Fenóis não flavonoides",
    "proanthocyanins": "Proantocianinas",
    "color_intensity": "Intensidade da cor",
    "hue": "Matiz",
    "od280/od315_of_diluted_wines": "OD280/OD315 do vinho diluído",
    "proline": "Prolina",
}
ATRIBUTOS = list(modelo.feature_names_in_)


# Métricas do experimento registrado no notebook, na mesma divisão de teste.
RESULTADOS = (
    ("SVM", "1,0000", "100,00%", "1,0000"),
    ("KNN", "0,9789", "100,00%", "1,0000"),
    ("Naive Bayes gaussiano", "0,9727", "97,22%", "0,9743"),
    ("Árvore de Classificação", "0,9058", "94,44%", "0,9457"),
)
EXEMPLO = (14.23, 1.71, 2.43, 15.6, 127, 2.8, 3.06, 0.28, 2.29, 5.64, 1.04, 3.92, 1065)


@app.get("/")
def inicio():
    return render_template("index.html")


@app.get("/classificar")
def classificar():
    campos = [(nome, ROTULOS[nome], valor) for nome, valor in zip(ATRIBUTOS, EXEMPLO, strict=True)]
    return render_template("classificar.html", campos=campos)


@app.get("/modelo")
def sobre_modelo():
    return render_template("modelo.html", resultados=RESULTADOS)


@app.get("/docs")
def documentacao():
    return render_template("documentacao.html")


@app.get("/openapi.json")
def especificacao_api():
    atributos = {
        nome: {"type": "number", "description": ROTULOS[nome]}
        for nome in ATRIBUTOS
    }
    erro = {
        "type": "object",
        "required": ["erro"],
        "properties": {"erro": {"type": "string"}},
    }
    respostas = {
        "200": {
            "description": "Predição realizada",
            "content": {"application/json": {
                "schema": {
                    "type": "object",
                    "required": ["classe"],
                    "properties": {
                        "classe": {"type": "integer", "enum": modelo.classes_.tolist()}
                    },
                },
                "example": {"classe": 1},
            }},
        },
        "400": {
            "description": "Corpo inválido ou atributos incorretos",
            "content": {"application/json": {"schema": erro}},
        },
        "413": {
            "description": "Corpo da requisição acima de 16 KiB",
            "content": {"application/json": {"schema": erro}},
        },
    }
    operacao = {
        "summary": "Classificar uma amostra de vinho",
        "description": "Envie os valores químicos nas escalas originais. O pipeline aplica a normalização.",
        "requestBody": {
            "required": True,
            "content": {"application/json": {
                "schema": {
                    "type": "object",
                    "required": ATRIBUTOS,
                    "additionalProperties": False,
                    "properties": atributos,
                },
                "example": dict(zip(ATRIBUTOS, EXEMPLO, strict=True)),
            }},
        },
        "responses": respostas,
    }
    return jsonify({
        "openapi": "3.0.3",
        "info": {"title": "Wine API", "version": "1.0.0"},
        "paths": {"/api/predicao": {"post": operacao}},
    })


@app.errorhandler(413)
def corpo_grande(_erro):
    return jsonify(erro="O corpo da requisição excede 16 KiB."), 413


@app.post("/api/predicao")
def predicao():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or set(dados) != set(ATRIBUTOS):
        return jsonify(erro="Envie os 13 atributos do formulário."), 400

    valores = []
    for nome in ATRIBUTOS:
        valor = dados[nome]
        try:
            valido = type(valor) in (float, int) and math.isfinite(valor)
        except OverflowError:
            valido = False
        if not valido:
            return jsonify(erro=f"Informe um número finito para {ROTULOS[nome]}."), 400
        valores.append(float(valor))

    amostra = pd.DataFrame([valores], columns=ATRIBUTOS, dtype=float)
    try:
        classe = int(modelo.predict(amostra)[0])
    except ValueError:
        return jsonify(erro="O modelo não conseguiu processar esses valores."), 400
    return jsonify(classe=classe)
