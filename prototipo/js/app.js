const $ = id => document.getElementById(id);
let toastTimer;
const iconFor = name => ({Americano:"☕","Americano com Leite":"🥛",Cappuccino:"☕",Cocoa:"🍫",Cortado:"☕",Espresso:"◉","Hot Chocolate":"🍫",Latte:"🥛"})[name] || "☕";
const fmt = n => n == null ? "—" : formatarNumero(n);
const allRecords = () => produtos.flatMap(p => p.historico.map(h => ({...h,produto:p.nome,produtoId:p.id,alpha:p.alpha})));
const evaluableRecords = records => records.filter(r => r.erro !== null && r.erro !== undefined);
const todayISO = () => { const d=new Date(); return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`; };
function toast(message){const t=$("toast");t.textContent=message;t.classList.remove("hidden");clearTimeout(toastTimer);toastTimer=setTimeout(()=>t.classList.add("hidden"),2600)}
function openModal(id){$(id).classList.remove("hidden")}
function closeModal(id){$(id).classList.add("hidden")}
function go(page){
  document.querySelectorAll(".page").forEach(p=>p.classList.toggle("active",p.id===`page-${page}`));
  document.querySelectorAll(".nav-link").forEach(b=>b.classList.toggle("active",b.dataset.page===page));
  $("crumb").textContent={forecast:"Visão geral",history:"Histórico",reports:"Relatórios"}[page];
  if(page==="history") renderHistory();
  if(page==="reports") renderReports();
  window.scrollTo({top:0,behavior:"smooth"});
}
document.querySelectorAll(".nav-link").forEach(b=>b.addEventListener("click",()=>go(b.dataset.page)));
document.querySelectorAll("[data-goto]").forEach(b=>b.addEventListener("click",()=>go(b.dataset.goto)));
document.querySelectorAll("[data-close]").forEach(b=>b.addEventListener("click",()=>closeModal(b.dataset.close)));
document.querySelectorAll(".modal-backdrop").forEach(back=>back.addEventListener("click",e=>{if(e.target===back)back.classList.add("hidden")}));
$("open-register").addEventListener("click",()=>openRegister());
$("history-register").addEventListener("click",()=>openRegister());
function openRegister(){fillProductSelect();$("demand-product").value=String(produtos[0]?.id||"");$("weekly-demand").value="";$("demand-date").value=todayISO();$("demand-date").max=todayISO();openModal("register-modal")}
$("open-product").addEventListener("click",()=>openModal("product-modal"));
$("print-report").addEventListener("click",()=>window.print());
function fillProductSelect(){
  const selectedHistory=$("history-filter").value||"all", selectedForecast=$("forecast-product-filter").value||"all", selectedReport=$("report-product-filter").value||"all";
  const options=produtos.map(p=>`<option value="${p.id}">${escapeHtml(p.nome)}</option>`).join("");
  $("demand-product").innerHTML=options;
  $("history-filter").innerHTML='<option value="all">Todos os produtos</option>'+options;
  $("forecast-product-filter").innerHTML='<option value="all">Todos os produtos</option>'+options;
  $("report-product-filter").innerHTML='<option value="all">Todos os produtos</option>'+options;
  $("history-filter").value=produtos.some(p=>String(p.id)===selectedHistory)?selectedHistory:"all";
  $("forecast-product-filter").value=produtos.some(p=>String(p.id)===selectedForecast)?selectedForecast:"all";
  $("report-product-filter").value=produtos.some(p=>String(p.id)===selectedReport)?selectedReport:"all";
}
function renderAll(){fillProductSelect();renderForecast();renderCatalog();renderHistory();renderReports()}
function renderForecast(){
  const records=allRecords(), forecasted=produtos.filter(p=>previsaoProximaSemana(p)!==null);
  const selected=$("forecast-product-filter").value||"all", visible=selected==="all"?forecasted:forecasted.filter(p=>String(p.id)===selected);
  const total=visible.reduce((s,p)=>s+previsaoProximaSemana(p),0), selectedProduct=selected==="all"?null:produtos.find(p=>String(p.id)===selected);
  $("total-products").textContent=produtos.length;$("products-with-history").textContent=forecasted.length;$("total-records").textContent=records.length;$("pending-products").textContent=produtos.length-forecasted.length;
  $("total-forecast").textContent=visible.length?fmt(total):"—";
  $("hero-description").textContent=selectedProduct?`Com base no histórico de vendas de ${selectedProduct.nome}.`:"Com base no histórico de vendas registrado para todos os produtos.";
  $("forecast-caption").textContent=selectedProduct?(visible.length?`Previsão calculada para ${selectedProduct.nome}.`:`${selectedProduct.nome} ainda não possui vendas registradas.`):(forecasted.length?`${forecasted.length} produto(s) com previsão calculada.`:"As previsões aparecerão conforme você registrar vendas.");
  const max=Math.max(1,...visible.map(p=>previsaoProximaSemana(p)));
  $("forecast-bars").innerHTML=visible.length?visible.slice().sort((a,b)=>previsaoProximaSemana(b)-previsaoProximaSemana(a)).map(p=>`<div class="bar-row"><span>${escapeHtml(p.nome)}</span><div class="bar-track"><div class="bar-fill" style="width:${Math.max(2,previsaoProximaSemana(p)/max*100)}%"></div></div><b class="bar-value">${fmt(previsaoProximaSemana(p))}</b></div>`).join(""):'<div class="chart-empty">'+(selectedProduct?`Registre vendas de ${escapeHtml(selectedProduct.nome)} para visualizar a previsão.`:'Registre as primeiras vendas para visualizar a previsão.')+'</div>';
  $("forecast-table").innerHTML=produtos.map(p=>{const last=p.historico.at(-1),forecast=previsaoProximaSemana(p);return `<tr><td><div class="product-cell"><span class="product-icon">${iconFor(p.nome)}</span><span>${escapeHtml(p.nome)}<small class="subcell">${p.historico.length} registro(s)</small></span></div></td><td>${last?formatarData(last.data):"<span class='subcell'>Sem registros</span>"}</td><td class="value-strong">${forecast===null?"Aguardando dados":fmt(forecast)+" un."}</td><td><button class="table-action" data-register="${p.id}">Registrar venda →</button></td></tr>`}).join("");
  document.querySelectorAll("[data-register]").forEach(b=>b.addEventListener("click",()=>{openRegister();$("demand-product").value=b.dataset.register}));
}
function renderCatalog(){$("catalog-list").innerHTML=produtos.map(p=>`<span class="catalog-item"><span>${iconFor(p.nome)}</span>${escapeHtml(p.nome)}</span>`).join("")}
function renderHistory(){
  const selected=$("history-filter").value||"all";
  const rows=allRecords().filter(r=>selected==="all"||String(r.produtoId)===selected).sort((a,b)=>a.produto.localeCompare(b.produto)||a.data.localeCompare(b.data));
  $("history-table").innerHTML=rows.length?rows.map(r=>`<tr><td>${escapeHtml(r.produto)}</td><td>${formatarData(r.data)}</td><td>${fmt(r.demandaReal)} un.</td><td>${fmt(r.previsaoSemana)} ${r.previsaoSemana===null?"":"un."}</td><td style="color:${r.erro>0?"#b47732":r.erro<0?"#28745b":"#68766e"};font-weight:700">${r.erro===null?"—":(r.erro>0?"+":"")+fmt(r.erro)+" un."}</td></tr>`).join(""):'<tr><td colspan="5" style="text-align:center;padding:28px;color:#98a39c">Nenhum registro encontrado para este filtro.</td></tr>';
}
$("history-filter").addEventListener("change",renderHistory);
$("forecast-product-filter").addEventListener("change",renderForecast);
$("report-product-filter").addEventListener("change",renderReports);
function dateNumber(iso){const [y,m,d]=iso.split("-").map(Number);return new Date(y,m-1,d).getTime()}
function renderLineChart(targetId, series, emptyText, zeroLine=false){
  const target=$(targetId), points=series.flatMap(s=>s.points);
  if(!points.length){target.innerHTML=`<div class="chart-empty">${emptyText}</div>`;return}
  const W=900,H=285,L=58,R=22,T=18,B=48,plotW=W-L-R,plotH=H-T-B;
  const dates=points.map(p=>dateNumber(p.data)), minDate=Math.min(...dates),maxDate=Math.max(...dates),x=d=>L+(maxDate===minDate?plotW/2:(dateNumber(d)-minDate)/(maxDate-minDate)*plotW);
  let minY=Math.min(0,...points.map(p=>p.valor)),maxY=Math.max(1,...points.map(p=>p.valor));if(zeroLine){const pad=(maxY-minY||1)*.12;minY-=pad;maxY+=pad}else{minY=Math.min(0,minY);maxY*=1.12}
  const y=v=>T+(maxY-v)/(maxY-minY||1)*plotH;
  const ticks=5, grid=Array.from({length:ticks},(_,i)=>{const v=minY+(maxY-minY)*i/(ticks-1), yy=y(v);return `<line x1="${L}" y1="${yy}" x2="${W-R}" y2="${yy}" stroke="#edf1ee"/><text x="${L-10}" y="${yy+4}" text-anchor="end" fill="#89968f" font-size="11">${fmt(v)}</text>`}).join("");
  const sortedDates=[...new Set(points.map(p=>p.data))].sort();const labels=sortedDates.filter((d,i)=>i===0||i===sortedDates.length-1||i%Math.ceil(sortedDates.length/6)===0);
  const xlabels=labels.map(d=>`<text x="${x(d)}" y="${H-18}" text-anchor="middle" fill="#89968f" font-size="11">${formatarData(d).slice(0,5)}</text>`).join("");
  const zero=zeroLine?`<line x1="${L}" y1="${y(0)}" x2="${W-R}" y2="${y(0)}" stroke="#9aa79f" stroke-width="1.5" stroke-dasharray="5 4"/>`:"";
  const paths=series.map((s,i)=>{const pts=s.points.slice().sort((a,b)=>a.data.localeCompare(b.data));const coords=pts.map(p=>`${x(p.data)},${y(p.valor)}`).join(" ");const dots=pts.map(p=>`<circle cx="${x(p.data)}" cy="${y(p.valor)}" r="3.5" fill="${s.color}" stroke="#fff" stroke-width="1.5"><title>${escapeHtml(s.nome)} · ${formatarData(p.data)}: ${fmt(p.valor)}</title></circle>`).join("");return `${pts.length>1?`<polyline points="${coords}" fill="none" stroke="${s.color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>`:""}${dots}`}).join("");
  target.innerHTML=`<svg class="chart-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Gráfico de evolução ao longo das datas">${grid}${zero}<line x1="${L}" y1="${T}" x2="${L}" y2="${H-B}" stroke="#dfe7e1"/>${paths}${xlabels}</svg>`;
}
function renderReports(){
  const selected=$("report-product-filter").value||"all", chosen=selected==="all"?produtos:produtos.filter(p=>String(p.id)===selected);
  const demandMap=new Map();
  chosen.forEach(p=>p.historico.forEach(r=>{if(!demandMap.has(r.data))demandMap.set(r.data,{data:r.data,real:0,forecast:0,hasForecast:false});const d=demandMap.get(r.data);d.real+=r.demandaReal;if(r.previsaoSemana!==null){d.forecast+=r.previsaoSemana;d.hasForecast=true}}));
  const demandPoints=[...demandMap.values()].sort((a,b)=>a.data.localeCompare(b.data));
  renderLineChart("report-demand-chart",[
    {nome:"Demanda real",color:"#28745b",points:demandPoints.map(d=>({data:d.data,valor:d.real}))},
    {nome:"Previsão",color:"#d9b77b",points:demandPoints.filter(d=>d.hasForecast).map(d=>({data:d.data,valor:d.forecast}))}
  ],"Registre vendas em mais de uma data para visualizar a evolução.");
  const palette=["#28745b","#d09a4e","#6485a3","#9a78a8","#bf6e5b","#6e9b8b","#8d8b59","#7d8797"];
  const errorSeries=chosen.map((p,i)=>({nome:p.nome,color:palette[i%palette.length],points:evaluableRecords(p.historico).map(r=>({data:r.data,valor:r.erro}))})).filter(s=>s.points.length);
  renderLineChart("report-error-chart",errorSeries,"O gráfico aparecerá quando houver previsões comparáveis com vendas reais.",true);
  const errorLegend=$("report-error-legend");
  errorLegend.innerHTML=errorSeries.length?errorSeries.map(s=>`<span><i style="background:${s.color}"></i>${escapeHtml(s.nome)}</span>`).join(""):'<span>Sem erros calculados até o momento.</span>';
}
function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[c]))}
$("demand-form").addEventListener("submit",e=>{
  e.preventDefault();const p=produtos.find(x=>x.id===Number($("demand-product").value)),raw=$("weekly-demand").value,demand=Number(raw),data=$("demand-date").value;
  if(!p||raw===""||!Number.isFinite(demand)||demand<0||!data)return;
  if(data>todayISO()){alert("A data das vendas não pode estar no futuro.");return}
  if(!registrarDemanda(p,demand,data)){alert("Já existe um registro para esse produto nessa data. Escolha outra data.");return}
  closeModal("register-modal");renderAll();toast("Vendas registradas e previsão atualizada.");
});
$("add-product-form").addEventListener("submit",e=>{
  e.preventDefault();const nome=$("product-name").value.trim(),raw=$("initial-demand").value,demand=Number(raw);
  if(!nome||raw===""||!Number.isFinite(demand)||demand<0)return;
  if(produtos.some(p=>p.nome.toLocaleLowerCase("pt-BR")===nome.toLocaleLowerCase("pt-BR"))){alert("Já existe um produto com esse nome.");return}
  const p={id:proximoIdProduto++,nome,alpha:0.4,historico:[]};registrarDemanda(p,demand,todayISO());produtos.push(p);
  $("add-product-form").reset();closeModal("product-modal");renderAll();toast("Produto cadastrado com sucesso.");
});
renderAll();
