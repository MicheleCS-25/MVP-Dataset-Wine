import pytest

from app import app


@pytest.fixture
def cliente():
    with app.test_client() as cliente:
        yield cliente


@pytest.fixture
def amostra():
    return {
        "alcohol": 14.23,
        "malic_acid": 1.71,
        "ash": 2.43,
        "alcalinity_of_ash": 15.6,
        "magnesium": 127,
        "total_phenols": 2.8,
        "flavanoids": 3.06,
        "nonflavanoid_phenols": 0.28,
        "proanthocyanins": 2.29,
        "color_intensity": 5.64,
        "hue": 1.04,
        "od280/od315_of_diluted_wines": 3.92,
        "proline": 1065,
    }


def test_formulario_exibe_os_atributos(cliente, amostra):
    resposta = cliente.get("/classificar")
    assert resposta.status_code == 200
    html = resposta.get_data(as_text=True)
    for atributo in amostra:
        assert f'name="{atributo}"' in html


def test_preve_classe_da_amostra(cliente, amostra):
    resposta = cliente.post("/api/predicao", json=amostra)
    assert resposta.status_code == 200
    assert resposta.get_json() == {"classe": 1}


def test_rejeita_atributo_ausente(cliente, amostra):
    del amostra["alcohol"]
    resposta = cliente.post("/api/predicao", json=amostra)
    assert resposta.status_code == 400
    assert "erro" in resposta.get_json()


@pytest.mark.parametrize("valor", ["14.23", True, None, float("inf"), float("nan")])
def test_rejeita_valor_invalido(cliente, amostra, valor):
    amostra["alcohol"] = valor
    resposta = cliente.post("/api/predicao", json=amostra)
    assert resposta.status_code == 400
    assert "erro" in resposta.get_json()


def test_rejeita_json_malformado(cliente):
    resposta = cliente.post(
        "/api/predicao", data="{", content_type="application/json"
    )
    assert resposta.status_code == 400
    assert "erro" in resposta.get_json()


def test_modelo_exportado_no_conjunto_de_teste():
    from sklearn.datasets import load_wine
    from sklearn.metrics import f1_score
    from sklearn.model_selection import train_test_split

    from app import modelo

    dados = load_wine(as_frame=True)
    classes = dados.target + 1
    _, x_teste, _, y_teste = train_test_split(
        dados.data, classes, test_size=0.20, stratify=classes, random_state=42
    )

    previsoes = modelo.predict(x_teste)
    assert len(previsoes) == 36
    assert f1_score(y_teste, previsoes, average="macro") == pytest.approx(1.0)


@pytest.mark.parametrize("rota, titulo", [
    ("/", "Classificação de vinhos"),
    ("/classificar", "Classificar amostra"),
    ("/modelo", "Resultados do modelo"),
])
def test_paginas_compartilham_navegacao(cliente, rota, titulo):
    resposta = cliente.get(rota)
    assert resposta.status_code == 200
    html = resposta.get_data(as_text=True)
    assert f"<h1>{titulo}</h1>" in html
    assert f'href="{rota}" aria-current="page"' in html
    for destino in ("/", "/classificar", "/modelo"):
        assert f'href="{destino}"' in html


def test_exemplo_documentado_executa_uma_previsao(cliente):
    assert cliente.get("/docs").status_code == 200
    assert cliente.get("/static/swagger/swagger-ui-bundle.js").status_code == 200
    especificacao = cliente.get("/openapi.json").get_json()
    operacao = especificacao["paths"]["/api/predicao"]["post"]
    requisicao = operacao["requestBody"]["content"]["application/json"]
    assert set(requisicao["schema"]["required"]) == set(requisicao["example"])
    resposta = cliente.post("/api/predicao", json=requisicao["example"])
    assert resposta.status_code == 200
    assert resposta.get_json() == operacao["responses"]["200"]["content"]["application/json"]["example"]


def test_rejeita_corpo_acima_do_limite(cliente):
    resposta = cliente.post(
        "/api/predicao", data=" " * (16 * 1024 + 1), content_type="application/json"
    )
    assert resposta.status_code == 413
    assert "erro" in resposta.get_json()
