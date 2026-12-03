// Suavização Exponencial Simples (SES): F(t+1) = αA(t) + (1-α)F(t).
function formatarNumero(valor) {
  return Number.isInteger(valor) ? String(valor) : valor.toFixed(2).replace(".", ",");
}
function formatarData(data) {
  if (!data) return "—";
  const [ano, mes, dia] = data.split("-");
  return `${dia}/${mes}/${ano}`;
}
function previsaoProximaSemana(produto) {
  if (!produto.historico.length) return null;
  return produto.historico[produto.historico.length - 1].previsaoProxima;
}
function recalcularHistorico(produto) {
  produto.historico.sort((a, b) => a.data.localeCompare(b.data));
  produto.historico.forEach((registro, indice) => {
    const previsaoDaData = indice === 0 ? null : produto.historico[indice - 1].previsaoProxima;
    registro.previsaoSemana = previsaoDaData;
    registro.erro = previsaoDaData === null ? null : registro.demandaReal - previsaoDaData;
    registro.previsaoProxima = indice === 0
      ? registro.demandaReal
      : produto.alpha * registro.demandaReal + (1 - produto.alpha) * previsaoDaData;
    registro.sequencia = indice + 1;
  });
}
function registrarDemanda(produto, demandaReal, data) {
  if (produto.historico.some(r => r.data === data)) return false;
  produto.historico.push({ data, demandaReal, previsaoSemana: null, erro: null, previsaoProxima: null });
  recalcularHistorico(produto);
  return true;
}
