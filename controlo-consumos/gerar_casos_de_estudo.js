const { chromium } = require('playwright');
const path = require('path');
const SRC = process.argv[2], OUT = process.argv[3];

const CASES = [
{
  title: 'Caso 1 · Produção de uma aula prática que vai para o bar',
  story: 'Na aula de Pastelaria de 9 de dezembro, o 2.º ACP do professor Mateus Freire fez um <b>bolo de chocolate</b> e <b>queques de laranja</b> para vender no bar. Da cozinha vieram os ovos, o açúcar e as laranjas (economato) e a manteiga (arca). Do bar veio o leite. Tudo <b>fora da requisição da aula</b>. No fim do dia seguinte, o bar vendeu os queques mais baratos para não sobrarem.',
  who: 'Professor: cabeçalho, partes 1 e 2, assinatura 3 · Cecília (bar): assinatura 4 e, no fecho, colunas laranja e assinatura 5 · Catarina: bloco 6',
  fill: {
    num: 'G-014', meta: ['09/12/2026', '12:30', 'Aula prática de Pastelaria', '2.º ACP', 'Mateus Freire'],
    dest: 0, destTxt: '', serv: 0, servP: ['', ''],
    rows: [
      { c: ['Bolo de chocolate', 'Fatia', null, null, '2,4', '120', '20', '1,20 €', '24,00 €', '11/12 17h', '20', '17', '1,20 €', '2', '1 aspeto', '20,40 €'], estado: 1, eq: 5 },
      { c: ['Queques de laranja', 'Unidade embalada', null, null, '1,5', '60', '25', '1,20 €', '30,00 €', '11/12 17h', '25', '25', '1,00 €', '0', '0', '25,00 €'], estado: 1, eq: 5 },
    ],
    apoio: [['Ovos M', '24', 'un', 0], ['Manteiga sem sal', '1', 'kg', 1], ['Açúcar branco', '1,5', 'kg', 0], ['Laranjas', '1', 'kg', 0], ['Leite meio-gordo', '1', 'L', 2]],
    totals: ['45', '54,00 €', '', '45,40 €'],
    pay: ['–', '–', '–', '–', '45,40'],
    sign: [['M. Freire', 'MFreire', '09/12'], ['Cecília', 'Cecília', '09/12'], ['Cecília', 'Cecília', '11/12'], ['Catarina', 'Catarina', '12/12']],
  },
  legend: [
    ['num', 'Cabeçalho', 'N.º da guia, data, hora e a <b>atividade</b> de onde sai o produto: aqui, a aula de Pastelaria do 2.º ACP.'],
    ['dest', 'Destino', 'Assinalar <b>Bar</b>.'],
    ['serv', 'Serviço de origem', 'Assinalar <b>Aula</b>. Numa aula não há pessoas a contar.'],
    ['row0c0', 'O produto', 'Nome, como vai ser servido, estado (fresco, confecionado ou congelado) e equivalência.'],
    ['row0c4', 'Peso e capitação', 'Doses = peso ÷ capitação: 2,4 kg ÷ 120 g = <b>20 fatias</b>.'],
    ['row0c7', 'Preço e valor previsto', 'Preço da tabela (Bolo/Fatia = 1,20 €). Valor previsto = 20 × 1,20 € = <b>24,00 €</b>.'],
    ['apoio', 'Matérias-primas de apoio', 'Só o que saiu <b>sem estar na requisição</b>, com a origem: cozinha (economato ou arca) ou <b>bar</b>, como o leite.'],
    ['sign0', 'Cozinha assina', 'O professor Mateus Freire autoriza a saída e confirma que o produto está apto.'],
    ['sign1', 'Bar assina a receção', 'A Cecília confere os produtos e as etiquetas.'],
    ['row0c10', 'Fecho: o que aconteceu', 'A Cecília conta as doses recebidas, vendidas, do pessoal e rejeitadas. 20 = 17 + 2 + 1: <b>não falta nenhuma</b>.'],
    ['row1c12', 'Preço praticado', 'Os queques foram vendidos a <b>1,00 €</b> e não a 1,20 €: 25 × 1,00 € = 25,00 €.'],
    ['sign2', 'Bar fecha a guia', 'A Cecília assina e entrega o dinheiro das vendas.'],
    ['sign3', 'Pagamentos', 'A <b>Catarina</b> confirma que recebeu do bar <b>45,40 €</b>, o mesmo que o total realizado. A guia segue para o Excel.'],
  ],
},
{
  title: 'Caso 2 · Almoço com menos pessoas: as sobras do cozido viram sopa para o bar',
  story: 'O <b>almoço pedagógico de cozido à portuguesa</b> de 18 de dezembro estava previsto para <b>20 pessoas</b>, mas só vieram <b>10</b>, a 12,00 € cada. Sobraram carnes, enchidos, couve, cenoura e batata que <b>nunca saíram da cozinha</b>. No dia seguinte, o 2.º ACP fez com elas uma <b>sopa para vender no bar</b>. Para a sopa usou ainda feijão e cebola do economato.',
  who: 'Professor: cabeçalho, partes 1 e 2, assinatura 3 · Cecília (bar): assinatura 4 e, no fecho, colunas laranja e assinatura 5 · Catarina: bloco 6',
  fill: {
    num: 'G-021', meta: ['19/12/2026', '11:30', 'Almoço Pedagógico · Cozido à Portuguesa', '2.º ACP', 'Mateus Freire'],
    dest: 0, destTxt: '', serv: 1, servP: ['20', '10'],
    rows: [
      { c: ['Sopa de cozido', 'Taça de sopa', null, null, '6', '300', '20', '1,00 €', '20,00 €', '20/12 17h', '20', '16', '1,00 €', '2', '2 prazo', '16,00 €'], estado: 1, eq: 2 },
    ],
    apoio: [['Feijão encarnado cozido', '1', 'kg', 0], ['Cebola', '0,5', 'kg', 0]],
    totals: ['20', '20,00 €', '', '16,00 €'],
    pay: ['10', '12,00', '120,00', '–', '16,00'],
    sign: [['M. Freire', 'MFreire', '19/12'], ['Cecília', 'Cecília', '19/12'], ['Cecília', 'Cecília', '20/12'], ['Catarina', 'Catarina', '21/12']],
  },
  legend: [
    ['num', 'Cabeçalho', 'A atividade de origem é o <b>almoço do cozido</b>, porque é de lá que vêm as sobras, mesmo que a sopa seja feita no dia seguinte.'],
    ['dest', 'Destino', 'Assinalar <b>Bar</b>.'],
    ['serv', 'Serviço de origem', 'Almoço pedagógico: <b>20 previstas, 10 estiveram</b>. É isto que explica as sobras.'],
    ['row0c0', 'O produto', 'A sopa feita com as carnes, enchidos e legumes que sobraram. Estado <b>Confecionado</b>, equivalência <b>Sopa</b>.'],
    ['row0c4', 'Peso e capitação', '6 kg de sopa ÷ 300 g por taça = <b>20 doses</b>. Valor previsto = 20 × 1,00 € = 20,00 €.'],
    ['apoio', 'Matérias-primas de apoio', 'O que se juntou às sobras e não estava na requisição: feijão e cebola, do economato da cozinha.'],
    ['sign0', 'Cozinha assina', 'O professor Mateus Freire confirma que as sobras nunca saíram da cozinha e que a sopa está apta.'],
    ['sign1', 'Bar assina a receção', 'A Cecília confere a sopa e as etiquetas.'],
    ['row0c10', 'Fecho', 'Recebidas 20, vendidas 16, pessoal 2, rejeitadas 2 (fim do prazo). 20 = 16 + 2 + 2.'],
    ['sign2', 'Bar fecha a guia', 'A Cecília assina e entrega os 16,00 € das vendas.'],
    ['sign3', 'Pagamentos', 'A <b>Catarina</b> confirma o almoço (10 pessoas × 12,00 € = 120,00 €) e os 16,00 € entregues pelo bar.'],
  ],
},
{
  title: 'Caso 3 · Sobras de um coffee break aproveitadas noutro evento',
  story: 'No <b>coffee break</b> de 15 de dezembro sobraram 1,5 kg de <b>mini quiches</b> que nunca saíram da cozinha. Foram congeladas e usadas no welcome drink do <b>Jantar de Gala</b> de 20 de dezembro. Quatro partiram-se ao descongelar.',
  who: 'Professor: cabeçalho, parte 1 e assinatura 3 · Responsável do Jantar de Gala: assinatura 4 e, no fim do jantar, colunas laranja e assinatura 5 · Catarina: bloco 6',
  fill: {
    num: 'G-018', meta: ['15/12/2026', '17:00', 'Coffee Break', '2.º ACP', 'Mateus Freire'],
    dest: 1, destTxt: 'Jantar de Gala (20/12)', serv: 3, servP: ['', ''],
    rows: [
      { c: ['Mini quiches de legumes', 'Canapé no welcome drink', null, null, '1,5', '30', '50', '–', '–', '20/12 19h', '50', '46', '–', '0', '4 partidas', '–'], estado: 2, eq: 6 },
    ],
    apoio: [],
    totals: ['50', '–', '', '–'],
    pay: ['–', '–', '–', 'FT 2026/315', '–'],
    sign: [['M. Freire', 'MFreire', '15/12'], ['R. Almeida', 'RAlmeida', '20/12'], ['R. Almeida', 'RAlmeida', '20/12'], ['Catarina', 'Catarina', '16/12']],
  },
  legend: [
    ['dest', 'Destino', 'Assinalar <b>Outro evento</b> e escrever o nome do evento que vai usar o produto.'],
    ['serv', 'Serviço de origem', 'Assinalar <b>Coffee break</b>. Não se contam pessoas.'],
    ['row0c0', 'O produto', 'Estado <b>Congelado</b>, equivalência Snack, 1,5 kg ÷ 30 g = 50 doses.'],
    ['row0c7', 'Sem preço', 'Não vai ser vendido: o preço, o valor previsto e o valor realizado ficam com um traço.'],
    ['apoio', 'Sem apoio', 'A parte 2 fica em branco: o custo das quiches já está na requisição do coffee break.'],
    ['sign1', 'Quem recebe assina', 'Aqui é a responsável do Jantar de Gala, não o bar.'],
    ['row0c10', 'Fecho', 'Recebidas 50, usadas 46, rejeitadas 4 (partidas). 50 = 46 + 4.'],
    ['sign2', 'Fecho assinado', 'No Excel junta-se o <b>custo da preparação</b>: o custo das 46 quiches passa do coffee break para o Jantar de Gala.'],
    ['sign3', 'Pagamentos', 'Num coffee break, a <b>Catarina</b> escreve só o <b>n.º da fatura</b>.'],
  ],
}];

(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  const pdfs = [];
  for (let k = 0; k < CASES.length; k++) {
    await p.goto('file://' + SRC);
    await p.evaluate((C) => {
      const page = document.querySelector('.page');
      document.querySelectorAll('.page').forEach((x, i) => { if (i > 0) x.remove(); });
      const ap0 = page.querySelector('table.ap'); if (ap0 && ap0.querySelector('tr.ex')) ap0.appendChild(ap0.querySelector('tr:last-child').cloneNode(true));
      page.querySelectorAll('tr.ex').forEach(r => r.remove());
      const pen = t => `<span class="pen">${t}</span>`;
      const tick = box => { box.classList.add('tick'); };
      const F = C.fill;
      page.querySelector('.num span').innerHTML = pen(F.num);
      page.querySelectorAll('.meta .f').forEach((f, i) => f.insertAdjacentHTML('beforeend', pen(F.meta[i])));
      const dest = page.querySelector('.dest'); tick(dest.querySelectorAll(':scope > span > .box')[F.dest]);
      if (F.destTxt) dest.querySelector('.ln').insertAdjacentHTML('beforeend', ' ' + pen(F.destTxt));
      const rows = [...page.querySelector('table').querySelectorAll('tr')].slice(2);
      const named = {};
      F.rows.forEach((R, i) => {
        const tds = rows[i].querySelectorAll('td');
        R.c.forEach((v, j) => { if (v !== null) tds[j].insertAdjacentHTML('beforeend', pen(v)); named[`row${i}c${j}`] = tds[j]; });
        tick(tds[2].querySelectorAll('.box')[R.estado]);
        tick(tds[3].querySelectorAll('.box')[R.eq]);
      });
      const apRows = [...page.querySelectorAll('table.ap')].flatMap(t => [...t.querySelectorAll('tr')].slice(1));
      F.apoio.forEach((A, i) => { const tds = apRows[i].querySelectorAll('td'); [0, 1, 2].forEach(j => tds[j].insertAdjacentHTML('beforeend', pen(A[j]))); tick(tds[3].querySelectorAll('.box')[A[3]]); });
      named.apoio = page.querySelector('.aprow');
      page.querySelectorAll('.totals .t span').forEach((s, i) => { if (F.totals[i]) s.innerHTML = pen(F.totals[i]); });
      page.querySelectorAll('.sign .s').forEach((s, i) => {
        const d = s.querySelectorAll('.line div');
        d[0].insertAdjacentHTML('beforeend', ' ' + pen(F.sign[i][0])); d[1].insertAdjacentHTML('beforeend', ' <span class="pen sig">' + F.sign[i][1] + '</span>'); d[2].insertAdjacentHTML('beforeend', ' ' + pen(F.sign[i][2]));
        named['sign' + i] = s;
      });
      named.num = page.querySelector('.num'); named.dest = dest;
      const serv = page.querySelector('.serv'); named.serv = serv;
      tick(serv.querySelectorAll(':scope > span > .box')[F.serv]);
      serv.querySelectorAll('.fld i').forEach((i, k) => { if (F.servP[k]) i.innerHTML = pen(F.servP[k]); });
      page.querySelectorAll('.s.pay .payl i').forEach((i, k) => { if (F.pay[k]) i.innerHTML = pen(F.pay[k]); });
      C.legend.map((l, i) => [l[0], i + 1]).forEach(([key, n]) => { const el = named[key]; el.style.position = 'relative'; el.insertAdjacentHTML('beforeend', `<i class="badge${key.startsWith('sign') ? ' br' : ''}">${n}</i>`); });
      page.querySelector('.foot').remove();
      // montar a página do caso
      const wrap = document.createElement('div'); wrap.className = 'case';
      wrap.innerHTML = `<div class="ch"><div class="kicker">Como preencher a Guia de Transferência Interna</div><h2>${C.title}</h2>
        <p class="story">${C.story}</p><p class="who">${C.who}</p></div>
        <div class="body"><div class="form"></div><ol class="legend">${C.legend.map(([k, h, t]) => `<li><b>${h}.</b> ${t}</li>`).join('')}</ol></div>`;
      document.body.prepend(wrap); wrap.querySelector('.form').appendChild(page);
      const st = document.createElement('style'); st.textContent = `
        .case { height: 190mm; display: flex; flex-direction: column; }
        .ch { border-left: 5px solid #b5651d; background: #fbf3ea; padding: 6px 12px; margin-bottom: 6px; border-radius: 4px; }
        .kicker { font-size: 8pt; color: #b5651d; text-transform: uppercase; letter-spacing: .6px; font-weight: bold; }
        .ch h2 { margin: 1px 0 3px; color: #1F4E5F; font-size: 15pt; }
        .story { margin: 0 0 3px; font-size: 9.5pt; line-height: 1.35; }
        .who { margin: 0; font-size: 8pt; color: #6b4a2a; }
        .body { display: flex; gap: 10px; flex: 1; }
        .form { zoom: .76; width: 277mm; flex: none; padding: 12px 4px 0 14px; }
        .form .page { height: auto; page-break-after: auto; }
        .legend { margin: 6px 0 0; padding: 0; list-style: none; counter-reset: n; font-size: 7.9pt; line-height: 1.3; flex: 1; }
        .legend li { counter-increment: n; position: relative; padding: 0 0 4px 24px; }
        .legend li::before { content: counter(n); position: absolute; left: 0; top: -1px; width: 17px; height: 17px; border-radius: 50%; background: #d7263d; color: #fff; font-weight: bold; font-size: 8pt; display: flex; align-items: center; justify-content: center; }
        .badge.br { left: auto; right: -9px; }
        .badge { position: absolute; top: -9px; left: -9px; z-index: 5; width: 22px; height: 22px; border-radius: 50%; background: #d7263d; color: #fff; font: bold 11pt Arial; font-style: normal; display: flex; align-items: center; justify-content: center; box-shadow: 0 0 0 2px #fff; }
        .pen { color: #1546c8; font-style: italic; font-size: 9.5pt; font-family: "Liberation Sans", Arial; }
        .f .pen { display: block; margin-top: 1px; }
        .num .pen { font-size: 12pt; font-weight: bold; }
        .sig { font-family: "Liberation Serif", serif; font-size: 11pt; }
        .box.tick { background: #1546c8; border-color: #1546c8; }
        td .pen { font-size: 8.6pt; }
        .payl .pen { font-size: 8pt; }
        .payl i { width: auto !important; min-width: 22px; padding: 0 2px; }
        .line .pen { font-size: 8.4pt; }
        .line .sig { font-size: 10pt; }`;
      document.head.appendChild(st);
    }, CASES[k]);
    const f = path.join(path.dirname(OUT), `caso${k + 1}.pdf`);
    await p.pdf({ path: f, format: 'A4', landscape: true, printBackground: true, preferCSSPageSize: true });
    await p.setViewportSize({ width: 1123, height: 794 });
    await p.screenshot({ path: path.join(path.dirname(OUT), `caso${k + 1}.png`) });
    pdfs.push(f);
  }
  await b.close();
  console.log(pdfs.join('\n'));
})();
