const formulario = document.querySelector("#amostra");
const resultado = document.querySelector("#resultado");

const campos = Array.from(formulario.querySelectorAll("input"));
const exemplo = document.querySelector("#exemplo");

function limparResultado() {
  resultado.textContent = "";
}

formulario.addEventListener("input", limparResultado);
formulario.addEventListener("reset", limparResultado);
exemplo.addEventListener("click", () => {
  for (const campo of campos) {
    campo.value = campo.dataset.exemplo;
  }
  limparResultado();
});

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();

  const atributos = Object.fromEntries(
    campos.map((campo) => [
      campo.name,
      campo.valueAsNumber,
    ])
  );

  for (const controle of formulario.elements) controle.disabled = true;
  resultado.textContent = "Classificando amostra…";

  try {
    const resposta = await fetch(formulario.dataset.endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(atributos),
    });
    const dados = await resposta.json();
    resultado.textContent = resposta.ok
      ? `Classe prevista: ${dados.classe}`
      : dados.erro || "Não foi possível classificar a amostra.";
  } catch {
    resultado.textContent = "Não foi possível obter uma resposta do servidor.";
  } finally {
    for (const controle of formulario.elements) controle.disabled = false;
  }
});
