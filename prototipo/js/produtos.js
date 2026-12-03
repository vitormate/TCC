// Catálogo inicial de demonstração. Os dados permanecem em memória.
const produtosIniciais = [
  { nome: "Americano", alpha: 0.2 },
  { nome: "Americano com Leite", alpha: 0.4 },
  { nome: "Cappuccino", alpha: 0.3 },
  { nome: "Cocoa", alpha: 0.1 },
  { nome: "Cortado", alpha: 0.6 },
  { nome: "Espresso", alpha: 0.2 },
  { nome: "Hot Chocolate", alpha: 0.2 },
  { nome: "Latte", alpha: 0.4 }
];
const produtos = produtosIniciais.map((p, i) => ({id:i+1,nome:p.nome,alpha:p.alpha,historico:[]}));
let proximoIdProduto = produtos.length + 1;
