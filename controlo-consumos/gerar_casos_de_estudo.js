const { chromium } = require('playwright');
const path = require('path');
const SRC = process.argv[2], OUT = process.argv[3];

const CASES = [
{
  title: 'Caso 1 · Produção de uma aula prática que vai para o bar',
  story: 'Na aula de Pastelaria de 9 de dezembro, o 2.º ACP do professor Mateus Freire fez um <b>bolo de chocolate</b> e <b>queques de laranja</b> para vender no bar. Da cozinha vieram os ovos, o açúcar e as laranjas (economato) e a manteiga (arca). Do bar veio o leite. Tudo <b>fora da requisição da aula</b>. No fim do dia seguinte, o bar vendeu os queques mais baratos para não sobrarem.',
  who: 'Cozinha: cabeçalho, partes 1 e 2, assinatura 3 · Bar: assinatura 4 e, no fecho, colunas laranja e assinatura 5',
  fill: {
    num: 'G-014', meta: ['09/12/2026', '12:30', 'Aula prática de Pastelaria', '2.º ACP', 'Mateus Freire'],
    dest: 0, destTxt: '',
    rows: [
      { c: ['Bolo de chocolate', 'Fatia', null, null, '2,4', '120', '20', '1,20 €', '24,00 €', '11/12 17h', '20', '17', '1,20 €', '2', '1 aspeto', '20,40 €'], estado: 1, eq: 5 },
      { c: ['Queques de laranja', 'Unidade embalada', null, null, '1,5', '60', '25', '1,20 €', '30,00 €', '11/12 17h', '25', '25', '1,00 €', '0', '0', '25,00 €'], estado: 1, eq: 5 },
    ],
    apoio: [['Ovos M', '24', 'un', 0], ['Manteiga sem sal', '1', 'kg', 1], ['Açúcar branco', '1,5', 'kg', 0], ['Laranjas', '1', 'kg', 0], ['Leite meio-gordo', '1', 'L', 2]],
    totals: ['45', '54,00 €', '', '45,40 €'],
    sign: [['Mateus Freire', 'MFreire', '09/12'], ['Cecília', 'Cecília', '09/12'], ['Cecília', 'Cecília', '11/12']],
  },
  badges: [
    ['num', 1], ['dest', 2], ['row0c0', 3], ['row0c4', 4], ['row0c7', 5], ['row0c9', 6], ['apoio', 7], ['sign0', 8], ['sign1', 9], ['row0c10', 10], ['row1c12', 11], ['sign2', 12],
  ],
  legend: [
    ['Cabeçalho', 'N.º da guia, data, hora e a <b>atividade</b> de onde sai o produto: aqui, a aula de Pastelaria do 2.º ACP.'],
    ['Destino', 'Assinalar <b>Bar</b>.'],
    ['O produto', 'Nome, como vai ser servido, estado (fresco, confecionado ou congelado) e equivalência.'],
    ['Peso e capitação', 'Pesar tudo e dizer quanto pesa uma dose. Doses = peso ÷ capitação: 2,4 kg ÷ 120 g = <b>20 fatias</b>.'],
    ['Preço e valor previsto', 'O preço vem da tabela de equivalências (Bolo/Fatia = 1,20 €). Valor previsto = 20 × 1,20 € = <b>24,00 €</b>.'],
    ['Consumir até', 'Dia e hora limite. É o mesmo que vai na etiqueta.'],
    ['Matérias-primas de apoio', 'Só o que saiu <b>sem estar na requisição</b>. Na origem assinala-se se veio da cozinha (economato ou arca) ou do <b>bar</b>, como o leite. Não se escreve o preço: o Excel calcula.'],
    ['Cozinha assina', 'O professor Mateus Freire autoriza a saída e confirma que o produto está apto.'],
    ['Bar assina a receção', 'A Cecília confere os produtos e as etiquetas.'],
    ['Fecho: o que aconteceu', 'A Cecília conta as doses que recebeu, as vendidas, as do pessoal e as rejeitadas, com o motivo. 20 = 17 + 2 + 1: <b>não falta nenhuma</b>.'],
    ['Preço praticado', 'Os queques foram vendidos a <b>1,00 €</b> e não a 1,20 €. Escreve-se o preço real: 25 × 1,00 € = 25,00 €.'],
    ['Bar fecha a guia', 'A Cecília assina. A guia vai para quem lança no Excel (folhas "Guia Transferência" e "Guia - Apoio").'],
  ],
},
{
  title: 'Caso 2 · Sobras de um evento aproveitadas noutro evento',
  story: 'No <b>Almoço de Natal</b> de 18 de dezembro sobraram 1,5 kg de <b>mini quiches</b> que nunca saíram da cozinha. Foram congeladas e usadas no welcome drink do <b>Jantar de Gala</b> de 20 de dezembro. Quatro partiram-se ao descongelar.',
  who: 'Cozinha: cabeçalho, parte 1 e assinatura 3 · Responsável do Jantar de Gala: assinatura 4 e, no fim do jantar, colunas laranja e assinatura 5',
  fill: {
    num: 'G-021', meta: ['18/12/2026', '16:00', 'Almoço de Natal', '2.º ACP', 'Mateus Freire'],
    dest: 1, destTxt: 'Jantar de Gala (20/12)',
    rows: [
      { c: ['Mini quiches de legumes', 'Canapé no welcome drink', null, null, '1,5', '30', '50', '–', '–', '20/12 19h', '50', '46', '–', '0', '4 partidas', '–'], estado: 2, eq: 6 },
    ],
    apoio: [],
    totals: ['50', '–', '', '–'],
    sign: [['Mateus Freire', 'MFreire', '18/12'], ['Rosa Almeida', 'RAlmeida', '20/12'], ['Rosa Almeida', 'RAlmeida', '20/12']],
  },
  badges: [['dest', 1], ['row0c0', 2], ['row0c7', 3], ['apoio', 4], ['sign1', 5], ['row0c10', 6], ['sign2', 7]],
  legend: [
    ['Destino', 'Assinalar <b>Outro evento</b> e escrever o nome do evento que vai usar o produto. No cabeçalho, a atividade é a de onde o produto <b>sai</b>: o Almoço de Natal.'],
    ['O produto', 'Igual ao Caso 1: estado <b>Congelado</b>, equivalência Snack, 1,5 kg ÷ 30 g = 50 doses.'],
    ['Sem preço', 'Não vai ser vendido, por isso o preço, o valor previsto e o valor realizado ficam com um traço.'],
    ['Sem apoio', 'A parte 2 fica em branco: o custo das quiches já está na requisição do Almoço de Natal.'],
    ['Quem recebe assina', 'Aqui é a responsável do Jantar de Gala, não o bar.'],
    ['Fecho', 'Recebidas 50, usadas 46, rejeitadas 4 (partidas). 50 = 46 + 4.'],
    ['Fecho assinado', 'No Excel, a cozinha junta o <b>custo da preparação</b> (da ficha técnica). O custo das 46 quiches sai do Almoço de Natal e passa para o Jantar de Gala.'],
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
      C.badges.forEach(([key, n]) => { const el = named[key]; el.style.position = 'relative'; el.insertAdjacentHTML('beforeend', `<i class="badge${key.startsWith('sign') ? ' br' : ''}">${n}</i>`); });
      page.querySelector('.foot').remove();
      // montar a página do caso
      const wrap = document.createElement('div'); wrap.className = 'case';
      wrap.innerHTML = `<div class="ch"><div class="kicker">Como preencher a Guia de Transferência Interna</div><h2>${C.title}</h2>
        <p class="story">${C.story}</p><p class="who">${C.who}</p></div>
        <div class="body"><div class="form"></div><ol class="legend">${C.legend.map(([h, t]) => `<li><b>${h}.</b> ${t}</li>`).join('')}</ol></div>`;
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
        td .pen { font-size: 8.6pt; }`;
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
