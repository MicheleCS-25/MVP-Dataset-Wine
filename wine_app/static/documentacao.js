const documentacao = document.querySelector("#swagger-ui");
window.SwaggerUIBundle({
  url: documentacao.dataset.especificacao,
  domNode: documentacao,
  validatorUrl: null,
});
