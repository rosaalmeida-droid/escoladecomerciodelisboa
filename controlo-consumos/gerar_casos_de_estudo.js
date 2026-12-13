// Gera os casos de estudo: cada página mostra uma ficha preenchida, com números e legenda.
// Uso: node gerar_casos_de_estudo.js <caminho absoluto de fichas-em-papel.html> <pasta>/saida.pdf
const { chromium } = require('playwright');
const path = require('path');
const SRC = process.argv[2], OUT = process.argv[3];

const FRENTE = 0, VERSO = 1, RECECAO = 2;
const sg = (k, n, a, d) => ({ [k + 'n']: n, [k + 'a']: '§' + a, [k + 'd']: d });
const row = (i, vals, cons) => Object.fromEntries([...vals.slice(0, 3), cons || null, ...vals.slice(3)].map((v, j) => [`p${i}c${j}`, v]).filter(([, v]) => v !== null));
const ap = (i, nome, q, un, custo) => ({ [`a${i}c0`]: nome, [`a${i}c1`]: q, [`a${i}c2`]: un, [`a${i}c4`]: custo });
const rc = (i, f, vals) => Object.fromEntries([vals[0], f, ...vals.slice(1)].map((v, j) => [`r${i}c${j}`, v]).filter(([, v]) => v !== null && v !== ''));

const COZ_STORY = 'No dia <b>4 de dezembro de 2026</b>, o <b>3.º ACP</b>, com a formadora <b>Rosa Almeida</b>, serviu o <b>almoço pedagógico de cozido à portuguesa</b> a <b>23 pessoas</b> (havia 25 reservas, mas 2 não vieram): 3 alunos (8 €), 14 internos, convidados ou familiares (12 €) e 6 em takeaway (8 € mais 0,20 € por caixa). À data, ainda <b>faltavam pagar 7 pessoas (80,40 €)</b>: ficam registadas no bloco 8, mas nas contas finais considera-se tudo pago.';

const PAGES = [
{ // ---------- COZIDO 1: receção ----------
  page: RECECAO,
  kicker: 'Caso 1 · Cozido à portuguesa · passo 1 de 4',
  title: 'Receção da mercadoria: conferir as faturas com a requisição',
  story: COZ_STORY + ' A requisição R-118 é a ficha técnica do buffet de cozido: <b>25 pessoas, 36 matérias-primas, 147,87 €</b>. As carnes, o grão e o feijão chegaram na quarta-feira, 2/12, para salgar e demolhar; o resto na quinta. Vieram <b>três faturas</b> (talho, frutaria e mercearia). Na mercearia há produtos que só se vendem em pacote ou garrafa.',
  who: 'Raquel Ratado (receção das matérias-primas) preenche e assina · compras verificam · Florinda arquiva as faturas',
  fill: {
    enc: 'E-105', r_data: '02/12/2026', f1f: 'Talho', f1n: 'A/1203', f2f: 'Frutaria', f2n: '456', f3f: 'Mercearia', f3n: 'FT 789', r_atv: 'Almoço Pedagógico · Cozido à Portuguesa', r_req: 'R-118', r_guia: 'G-031',
    ...rc(0, 'F1', ['Aba da costela de vaca', '2 kg', '2 kg', '17,00', '17,80', '+0,80', '', 'preço: 8,90 €/kg']),
    ...rc(1, 'F1', ['Chouriço de carne', '0,6 kg', '0,6 kg', '7,61', '7,74', '+0,13', '', 'preço subiu']),
    ...rc(2, 'F2', ['Couve portuguesa', '2 kg', '2 kg', '4,98', '5,50', '+0,52', '', 'preço subiu']),
    ...rc(3, 'F2', ['Nabo', '1 kg', '1 kg', '2,99', '2,49', '−0,50', '', 'preço desceu']),
    ...rc(4, 'F2', ['Batata Kennebec', '2 kg', '2 kg', '3,32', '3,18', '−0,14', '', 'preço desceu']),
    ...rc(5, 'F3', ['Grão-de-bico seco', '0,5 kg', '1 kg (1 pct)', '0,90', '1,79', '+0,89', '0,5 kg · 0,90', 'pacote de 1 kg']),
    ...rc(6, 'F3', ['Feijão catarino seco', '0,5 kg', '1 kg (1 pct)', '1,15', '2,30', '+1,15', '0,5 kg · 1,15', 'pacote de 1 kg']),
    ...rc(7, 'F3', ['Arroz carolino', '1,25 kg', '2 kg (2 pct)', '1,44', '2,30', '+0,86', '0,75 kg · 0,86', 'pacotes de 1 kg']),
    ...rc(8, 'F3', ['Azeite', '0,3 L', '1 L (1 gf)', '1,88', '6,25', '+4,37', '0,7 L · 4,38', 'garrafa de 1 L']),
    ...rc(9, 'F3', ['Leite gordo', '0,5 L', '1 L', '0,54', '1,08', '+0,54', '0,5 L · 0,54', 'pacote de 1 L']),
    ...rc(10, 'F3', ['Ovos', '17 un', '18 un', '4,59', '4,86', '+0,27', '1 un · 0,27', 'caixas de 6']),
    ...rc(11, 'F3', ['Açúcar branco', '0,6 kg', '1 kg', '0,53', '0,89', '+0,36', '0,4 kg · 0,36', 'pacote de 1 kg']),
    ...rc(12, 'F3', ['Farinha T55', '0,12 kg', '1 kg', '0,12', '0,99', '+0,87', '0,88 kg · 0,87', 'pacote de 1 kg']),
    rt_H: '147,87', rt_fat: '158,01', rt_dif: '+10,14', rt_eco: '9,32', rt_A: '148,69',
    ...sg('sgr1', 'Raquel Ratado', 'RRatado', '02/12'), ...sg('sgr2', 'Compras', 'Compras', '02/12'), ...sg('sgr3', 'Florinda', 'Florinda', '03/12'),
  },
  ticks: ['r_anexa', ...[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map(i => `r${i}ok`)],
  legend: [
    ['enc', 'Ligação à atividade', 'N.º de encomenda, atividade, n.º da requisição e n.º da guia de transferência. Este registo vai <b>agrafado à guia</b>.'],
    ['f2f', 'Várias faturas', 'Cada fornecedor tem a sua fatura: <b>F1</b> talho, <b>F2</b> frutaria, <b>F3</b> mercearia. Na tabela, cada linha indica de que fatura vem.'],
    ['r_how', 'As faturas servem de lista', 'Com as faturas anexadas, basta assinalar ✓ na própria fatura o que bate com a requisição. Aqui só se copiam as <b>13 linhas com diferenças</b>; as outras 23 estão conformes.'],
    ['r0c5', 'Preço diferente', 'A aba da costela foi faturada a 8,90 €/kg em vez de 8,50 €: <b>+0,80 €</b>. O nabo e a batata ficaram mais baratos.'],
    ['r8c7', 'O que fica no economato', 'Pediram-se 0,3 L de azeite, mas vem em garrafa de 1 L. Os <b>0,7 L</b> remanescentes (4,38 €) ficam no economato e <b>não são imputados ao almoço</b>. O mesmo com o grão, o feijão, o arroz, o leite, os ovos, o açúcar e a farinha.'],
    ['rt_H', 'H · o que se previa', 'Total da requisição: <b>147,87 €</b>.'],
    ['rt_A', 'A · o que custou de facto', 'Total das três faturas 158,01 € − 9,32 € que ficam no economato = <b>148,69 €</b>. Passa para a linha A das contas, no verso da guia.'],
    ['sgr1', 'Assinaturas', 'A <b>Raquel Ratado</b> recebe e confere as matérias-primas; as compras verificam; a <b>Florinda</b> arquiva as faturas.'],
  ],
},
{ // ---------- COZIDO 2: frente ----------
  page: FRENTE,
  kicker: 'Caso 1 · Cozido à portuguesa · passo 2 de 4',
  title: 'Aproveitamento: os excedentes do cozido dão origem a uma sopa para o bar',
  story: 'Com as 23 refeições servidas, ficaram excedentes de produção (caldo, legumes, carnes e enchidos) que <b>nunca saíram da cozinha</b>. No mesmo dia, o 3.º ACP confecionou <b>9 kg de sopa de cozido</b>, que foi <b>congelada</b> a 4/12. Para a finalizar foram adquiridos batata, cebola e alho: <b>4,32 €</b>. A 10/12 a sopa foi <b>regenerada</b> e transferida para o bar, que a vendeu a <b>1,40 €</b> (sopa forte) em vez de 1,20 € (preço de tabela).',
  who: 'Rosa Almeida (formadora): cabeçalho, partes 1 a 4, assinatura 5 · Cecília (bar): assinatura 6 e, no fecho, colunas laranja e assinatura 7',
  fill: {
    num: 'G-031', data: '10/12/2026', hora: '11:00', atv: 'Almoço Pedagógico · Cozido à Portuguesa', turma: '3.º ACP', prof: 'Rosa Almeida',
    ...row(0, ['Sopa de cozido', 'Taça (regenerada)', null, null, '9', '300', '30', '1,20 €', '36,00 €', '11/12 17h', '30', '24', '1,40 €', '3', '3 prazo', '33,60 €'], '04/12'),
    ...ap(0, 'Batata', '2', 'kg', '1,98'), ...ap(1, 'Cebola', '1', 'kg', '1,29'), ...ap(2, 'Alho', '0,25', 'kg', '1,05'),
    t_doses: '30', t_prev: '36,00 €', t_B: '4,32 €', t_real: '33,60 €',
    ...sg('sg3', 'R. Almeida', 'RAlmeida', '10/12'), ...sg('sg4', 'Cecília', 'Cecília', '10/12'), ...sg('sg5', 'Cecília', 'Cecília', '11/12'),
  },
  ticks: ['d_bar', 's1', 'p0e1', 'p0k1', 'p0q2', 'a0o3', 'a1o3', 'a2o3'],
  legend: [
    ['num', 'Cabeçalho', 'A atividade de origem é o <b>almoço do cozido</b>: é daí que vêm os excedentes. A formadora é a <b>Rosa Almeida</b>.'],
    ['dest', 'Destino', '<b>Bar</b>. Se fosse oferta, assinalava-se Oferta (ver caso 2).'],
    ['serv', 'Serviço de origem', 'Almoço pedagógico: o bloco 8, no verso, também se preenche.'],
    ['p0c0', 'O produto', 'Sopa de cozido, <b>confecionado</b>, equivalência <b>Sopa</b>.'],
    ['p0c3', 'Método de conservação', '<b>Congelado</b> desde 04/12. É obrigatório: só se aproveita o que esteve sempre controlado; nada que tenha estado exposto em buffet ou em serviço de sala.'],
    ['p0c7', 'Doses e valor previsto', '9 kg ÷ 300 g = <b>30 taças</b>. 30 × 1,20 € = <b>36,00 €</b>.'],
    ['t_doses', '3 e 4 · Totais', 'Não esquecer: <b>total de doses previstas</b> (30) e <b>valor previsto total</b> (36,00 €).'],
    ['ap', 'Parte 2: matérias-primas complementares', 'Batata, cebola e alho <b>não estavam na requisição</b> e foram usados na finalização da sopa: origem <b>Compra</b>, com o custo. Total <b>B = 4,32 €</b>. Se não houvesse, assinalava-se “Não aplicável”.'],
    ['sg3', '5 · Cozinha assina', 'A <b>Rosa Almeida</b> confirma que os excedentes nunca saíram da cozinha e que a sopa foi conservada e regenerada corretamente.'],
    ['sg4', '6 · Bar recebe', 'A Cecília confere a sopa e as etiquetas.'],
    ['p0c11', 'Fecho', 'Recebidas 30 = vendidas 24 + pessoal 3 + rejeitadas 3. <b>Não falta nenhuma.</b>'],
    ['p0c13', 'Preço praticado', 'Sopa forte: <b>1,40 €</b>. 24 × 1,40 € = <b>33,60 €</b>, menos 2,40 € do que o previsto porque 6 taças não foram vendidas.'],
    ['sg5', '7 · Bar fecha', 'A Cecília assina o fecho. Segue para o verso.'],
  ],
},
{ // ---------- COZIDO 3: verso ----------
  page: VERSO,
  kicker: 'Caso 1 · Cozido à portuguesa · passo 3 de 4',
  title: 'Verso: receitas, pagamentos e contas finais',
  story: 'No verso fecham-se as contas do almoço <b>e</b> do aproveitamento: cada linha tem uma letra e a conta está escrita ao lado. No Excel as letras são as mesmas e a conta faz-se sozinha.',
  who: 'Rosário recebe o dinheiro e Rosa Bule (serviço de restaurante) confirma os valores: bloco 8 · Florinda: bloco 9 · coordenação de cozinha e Catarina: bloco 10',
  fill: {
    num2: 'G-031',
    al_a_i: '3', al_a_p: '3', al_a_f: '0', al_a_v: '24,00', al_a_c: '21,00', al_p_i: '14', al_p_p: '8', al_p_f: '6', al_p_v: '96,00', al_p_c: '42,00', al_e_i: '0', al_e_p: '0', al_e_f: '0', al_e_v: '0,00', al_e_c: '0,00', al_k_i: '6', al_k_p: '5', al_k_f: '1', al_k_v: '40,00', al_k_c: '18,00', al_ext: '5,60', al_D: '245,60',
    al_t_i: '23', al_t_p: '16', al_t_f: '7', al_t_v: '165,20', al_t_c: '81,00', al_est: '23', al_rec: '80,40', cb_fat: '–',
    sb_real: '33,60', sb_ent: '33,60', sb_dif: '0,00', sb_mot: '–',
    cH: '147,87', cA: '148,69', cAH: '+0,82', cB: '4,32', cC: '153,01', cD: '245,60', cR: '80,40', cE: '33,60', cF: '0,00', cG: '126,19', cG2: '126,19', cME: '45,2%', cP: '81,00', cGP: '207,19', cMR: '57,5%', cM: '42,5%', cO: '–', cPP: '6,65',
    cobs: 'excedentes aproveitados e vendidos; pagamentos todos recebidos',
    ...sg('sg6', 'Rosário', 'Rosário', '04/12'), ...sg('sg6c', 'Rosa Bule', 'RBule', '05/12'), ...sg('sg7', 'Florinda', 'Florinda', '11/12'),
    ...sg('sg8', 'R. Almeida', 'RAlmeida', '14/12'), ...sg('sg9', 'Catarina', 'Catarina', '14/12'),
  },
  ticks: ['cc1'],
  legend: [
    ['b6', '8 · Almoços pedagógicos', 'A <b>Rosário</b> recebe o dinheiro e a <b>Rosa Bule</b> confirma os valores. Já recebido: <b>165,20 €</b>; faltam pagar <b>7 pessoas</b> (<b>80,40 €</b>). Com os pagamentos todos efetuados: <b>D = 245,60 €</b>. Quem reservou e não veio não conta. Margem da escola (referência − preço pago): 3 × 7 + 14 × 3 + 6 × 3 (takeaway, referência 11 €) = <b>P = 81,00 €</b>.'],
    ['b7', '9 · Receita do bar', 'Só a receita dos produtos desta guia. A Florinda confirma os 33,60 €: diferença 0.'],
    ['cA', 'A, H e A − H', 'Da receção (três faturas): 148,69 € para 147,87 € previstos, desvio de <b>+0,82 €</b>.'],
    ['cC', 'C = A + B', '148,69 + 4,32 = <b>153,01 €</b>: custo total de produção do almoço e da sopa.'],
    ['cE', 'D, E e F', 'Serviço 245,60 € (dos quais <b>R = 80,40 €</b> por receber), bar 33,60 €, nada transferido.'],
    ['cG', 'G · Resultado real', 'Com os pagamentos todos efetuados: 245,60 + 33,60 + 0 − 153,01 = <b>126,19 €</b>.'],
    ['cGP', 'G + P · Excedente ao preço de referência (15 €)', 'O que sobraria depois dos custos, se tudo fosse cobrado a 15 €: 126,19 + 81,00 = <b>207,19 €</b> de excedente. A diferença para G é a margem que a escola oferece.'],
    ['cME', 'ME e MR · Margem de excedente', 'Que parte das receitas sobra depois dos custos: 126,19 ÷ (245,60 + 33,60 + 0) = <b>45,2%</b>. Ao preço de referência (15 €): 207,19 ÷ (279,20 + 81,00) = <b>57,5%</b>.'],
    ['cPP', 'Custo por refeição servida', '153,01 ÷ 23 refeições = <b>6,65 €</b>.'],
    ['cM', 'FC · Food cost', '153,01 ÷ (245,60 + 33,60 + 81,00) = <b>42,5%</b>, acima dos 35% de referência da restauração.'],
    ['b8', 'Avaliação e verificação', 'Com food cost de 42,5%, entre 35% e 50%, assinala-se <b>Positivo</b>. O Excel faz esta avaliação sozinho. A coordenação de cozinha assina e a Catarina confirma.'],
  ],
},
{ // ---------- COZIDO 4: cenários ----------
  special: 'cenarios',
  kicker: 'Caso 1 · Cozido à portuguesa · passo 4 de 4',
  title: 'Antes de decidir: qual o melhor aproveitamento dos excedentes?',
  story: 'Com os mesmos excedentes havia outras hipóteses. A folha <b>Cenários</b> do Excel faz esta comparação: basta mudar as células amarelas. Os preços do bar estão <b>por confirmar</b> (sopa 1,20 € ou 1,40 € por ser forte, prato 4,20 €, menu 5,50 €).',
  who: 'Para a coordenação decidir antes de cozinhar',
},
{ // ---------- OFERTA ----------
  page: FRENTE,
  kicker: 'Caso 2 · Oferta',
  title: 'E se a sopa fosse oferecida ao Festival das Sopas?',
  story: 'Mesma sopa, mesmas compras de 4,32 €, mas em vez de ir para o bar é <b>oferecida ao Festival das Sopas</b>. Não entra dinheiro, mas a guia mostra <b>quanto vale a oferta</b>: o que se teria recebido se fosse vendida ao preço da tabela.',
  who: 'Rosa Almeida (formadora): cabeçalho, partes 1 a 4, assinatura 5 · organização do festival: assinaturas 6 e 7',
  fill: {
    num: 'G-032', data: '10/12/2026', hora: '11:00', atv: 'Almoço Pedagógico · Cozido à Portuguesa', turma: '3.º ACP', prof: 'Rosa Almeida',
    of_quem: 'Festival das Sopas', of_val: '36,00',
    ...row(0, ['Sopa de cozido', 'Taça (regenerada)', null, null, '9', '300', '30', '1,20 €', '36,00 €', '11/12 17h', '30', '30', '–', '0', '0', '–'], '04/12'),
    ...ap(0, 'Batata', '2', 'kg', '1,98'), ...ap(1, 'Cebola', '1', 'kg', '1,29'), ...ap(2, 'Alho', '0,25', 'kg', '1,05'),
    t_doses: '30', t_prev: '36,00 €', t_B: '4,32 €', t_real: '–',
    ...sg('sg3', 'R. Almeida', 'RAlmeida', '10/12'), ...sg('sg4', 'Festival', 'Organização', '10/12'), ...sg('sg5', 'Festival', 'Organização', '11/12'),
  },
  ticks: ['d_of', 's1', 'p0e1', 'p0k1', 'p0q2', 'a0o3', 'a1o3', 'a2o3'],
  legend: [
    ['dest', 'Destino: Oferta', 'Assinalar <b>Oferta</b>, para quem, e o <b>valor da oferta</b>: 30 doses × 1,20 € = <b>36,00 €</b>.'],
    ['p0c9', 'Valor previsto', 'Calcula-se na mesma: é a base do valor da oferta.'],
    ['p0c12', 'Fecho', 'Quem recebe confirma as 30 taças. Não há preço praticado nem valor realizado.'],
    ['ap', 'Parte 2', 'As matérias-primas complementares contam como custo (B = 4,32 €), seja venda ou oferta.'],
    ['sg4', 'Quem recebe assina', 'Aqui é a organização do festival.'],
    ['t_real', 'Nas contas finais', 'E = 0, por isso G = 245,60 − 153,01 = <b>92,59 €</b> (menos 33,60 € do que vendendo). A linha <b>O = 36,00 €</b> mostra o valor de oferta, sem entrar no resultado.'],
  ],
},
{ // ---------- AULA PARA O BAR ----------
  page: FRENTE,
  kicker: 'Caso 3 · Aula prática que produz para o bar',
  title: 'Bolo e queques: matérias-primas do economato, da arca e do bar',
  story: 'Na aula de Pastelaria de 9 de dezembro, o 2.º ACP fez um <b>bolo de chocolate</b> e <b>queques de laranja</b> para vender no bar. Os ovos e o açúcar vieram do economato, a manteiga da arca, o leite <b>do bar</b> e as laranjas foram <b>compradas</b>. Nada disto estava na requisição da aula.',
  who: 'Professor: cabeçalho, partes 1 a 4, assinatura 5 · Cecília (bar): assinaturas 6 e 7 · verso: Florinda (bloco 9)',
  fill: {
    num: 'G-014', data: '09/12/2026', hora: '12:30', atv: 'Aula prática de Pastelaria', turma: '2.º ACP', prof: 'Mateus Freire',
    ...row(0, ['Bolo de chocolate', 'Fatia', null, null, '2,4', '120', '20', '1,20 €', '24,00 €', '11/12 17h', '20', '17', '1,20 €', '2', '1 aspeto', '20,40 €'], '09/12'),
    ...row(1, ['Queques de laranja', 'Unidade', null, null, '1,5', '60', '25', '1,20 €', '30,00 €', '11/12 17h', '25', '25', '1,00 €', '0', '0', '25,00 €'], '09/12'),
    ...ap(0, 'Ovos M', '24', 'un', '4,32'), ...ap(1, 'Manteiga', '1', 'kg', '9,80'), ...ap(2, 'Açúcar', '1,5', 'kg', '1,58'),
    ...ap(3, 'Leite', '1', 'L', '0,85'), ...ap(4, 'Laranjas', '1', 'kg', '1,50'),
    t_doses: '45', t_prev: '54,00 €', t_B: '18,05 €', t_real: '45,40 €',
    ...sg('sg3', 'M. Freire', 'MFreire', '09/12'), ...sg('sg4', 'Cecília', 'Cecília', '09/12'), ...sg('sg5', 'Cecília', 'Cecília', '11/12'),
  },
  ticks: ['d_bar', 's0', 'p0e1', 'p0k2', 'p0q5', 'p1e1', 'p1k2', 'p1q5', 'a0o0', 'a1o1', 'a2o0', 'a3o2', 'a4o3'],
  legend: [
    ['serv', 'Serviço de origem', '<b>Aula</b>. Não há almoço, por isso o bloco 8 do verso fica em branco.'],
    ['p0c7', 'Doses', '2,4 kg ÷ 120 g = 20 fatias; 1,5 kg ÷ 60 g = 25 queques.'],
    ['ap', 'Parte 2: cada origem', 'Matérias-primas complementares, fora da requisição da aula: economato e arca são da <b>cozinha</b>; o leite veio do <b>bar</b>; as laranjas foram <b>compra específica</b>. Total B = <b>18,05 €</b>.'],
    ['p1c13', 'Preço praticado', 'Os queques foram vendidos a <b>1,00 €</b> para escoar a produção: 25 × 1,00 € = 25,00 €.'],
    ['t_real', 'Total realizado', '20,40 + 25,00 = <b>45,40 €</b>. No verso, a Florinda confirma este valor no bloco 9.'],
    ['sg5', 'Fecho', 'A Cecília fecha a guia. Contas: G = 45,40 − (43,08 da requisição + 18,05) = <b>−15,73 €</b>: é o custo da aula. Food cost de 135% (entre 100% e 140%): avaliação <b>Negativo próximo do custo</b>.'],
  ],
},
{ // ---------- OUTRO EVENTO ----------
  page: FRENTE,
  kicker: 'Caso 4 · Aproveitamento noutro evento',
  title: 'Mini quiches do coffee break usadas no Jantar de Gala',
  story: 'No <b>coffee break</b> de 15 de dezembro ficaram 1,5 kg de <b>mini quiches</b> excedentes, que nunca saíram da cozinha. Foram congeladas (ficam na folha Congelados como <b>reserva para evento</b>) e usadas no welcome drink do <b>Jantar de Gala</b> de 20 de dezembro. Quatro partiram-se ao descongelar.',
  who: 'Professor: cabeçalho, partes 1, 3 e 4, assinatura 5 · responsável do Jantar de Gala: assinaturas 6 e 7 · Catarina: fatura do coffee break no bloco 8',
  fill: {
    num: 'G-018', data: '15/12/2026', hora: '17:00', atv: 'Coffee Break', turma: '2.º ACP', prof: 'Mateus Freire', d_evn: 'Jantar de Gala (20/12)',
    ...row(0, ['Mini quiches de legumes', 'Canapé no welcome drink', null, null, '1,5', '30', '50', '–', '–', '20/12 19h', '50', '46', '–', '0', '4 partidas', '–'], '15/12'),
    t_doses: '50', t_prev: '–', t_B: '0', t_real: '–',
    ...sg('sg3', 'M. Freire', 'MFreire', '15/12'), ...sg('sg4', 'R. Almeida', 'RAlmeida', '20/12'), ...sg('sg5', 'R. Almeida', 'RAlmeida', '20/12'),
  },
  ticks: ['d_ev', 's3', 'p0e1', 'p0k1', 'p0q6', 'a_nao'],
  legend: [
    ['dest', 'Destino', '<b>Outro evento</b> e o nome do evento.'],
    ['serv', 'Serviço de origem', '<b>Coffee break</b>: não se contam pessoas; no verso a Catarina escreve a fatura.'],
    ['p0c3', 'O produto', 'Confecionado e <b>congelado</b> desde 15/12, equivalência Snack, 1,5 kg ÷ 30 g = 50 doses.'],
    ['p0c8', 'Sem preço', 'Não vai ser vendido: preço e valores ficam com um traço.'],
    ['ap', 'Não houve', 'Não houve matérias-primas complementares: assinala-se <b>Não aplicável</b> e passa-se ao 3.'],
    ['p0c11', 'Fecho', 'Recebidas 50 = usadas 46 + rejeitadas 4.'],
    ['sg5', 'Nas contas', 'O custo das 46 quiches sai do coffee break (linha F) e entra no Jantar de Gala (linha B, transferências recebidas).'],
  ],
}];

const CEN = `
<table class="cen">
  <tr><th></th><th>A · Só sopa</th><th class="best">B · Só feijoada com arroz</th><th>A + B · As duas, em menor quantidade</th><th>C · Sopa oferecida</th></tr>
  <tr><td>Aproveitamento</td><td>caldo, legumes e carnes → sopa</td><td class="best">carnes → feijoada + arroz branco</td><td>os mesmos excedentes, repartidos</td><td>caldo, legumes e carnes → sopa</td></tr>
  <tr><td>Matérias-primas complementares</td><td>batata, cebola, alho (compra)</td><td class="best">feijão, arroz (compra) · cebola, alho (economato)</td><td>as mesmas, em proporção</td><td>batata, cebola, alho (compra)</td></tr>
  <tr><td>Custo extra</td><td>4,32 €</td><td class="best">7,00 €</td><td>6,11 €</td><td>4,32 €</td></tr>
  <tr><td>Doses</td><td>30 taças</td><td class="best">12 pratos</td><td>10 taças + 8 pratos</td><td>30 taças</td></tr>
  <tr><td>Preço no bar</td><td>1,40 € (sopa forte)</td><td class="best">4,20 € (prato)</td><td>1,40 € e 4,20 €</td><td>valor de tabela 1,20 €</td></tr>
  <tr><td>Vendidas (80 %)</td><td>24</td><td class="best">10</td><td>8 taças + 6 pratos</td><td>–</td></tr>
  <tr><td>Receita no bar</td><td>33,60 €</td><td class="best">42,00 €</td><td>36,40 €</td><td>0 € (oferta vale 36,00 €)</td></tr>
  <tr class="g"><td>Ganho líquido</td><td>29,28 €</td><td class="best">35,00 €</td><td>30,29 €</td><td>− 4,32 €</td></tr>
  <tr><td>Ganho por dose</td><td>0,98 €</td><td class="best">2,92 €</td><td>1,68 €</td><td>–</td></tr>
</table>
<div class="concl">
  <div><b>Atenção:</b> os excedentes são os mesmos. Se se fizerem as duas, cada uma fica mais pequena: em vez de 30 sopas e 12 feijoadas, por exemplo <b>10 sopas e 8 feijoadas</b>. Não se somam.</div>
  <div><b>Neste exemplo, o melhor</b> é a <b>feijoada</b> (35,00 €), porque o prato se vende a 4,20 €. Fazer as duas dá 30,29 €, pouco mais do que só a sopa.</div>
  <div><b>A oferta</b> não traz dinheiro e custa 4,32 €, mas fica registado que a escola ofereceu <b>36,00 €</b> em sopa. É uma decisão de imagem, tomada com os números à frente.</div>
  <div class="small">Em menu (prato, sopa, sobremesa e sumo, 5,50 €) a sopa e a feijoada entram no mesmo menu: conta-se cada uma pelo seu preço. Valores para exemplo: as doses, os preços do bar e a percentagem vendida mudam-se no Excel, na folha Cenários.</div>
</div>`;

(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  const pdfs = [];
  for (let k = 0; k < PAGES.length; k++) {
    await p.goto('file://' + SRC);
    await p.evaluate(([C, CEN]) => {
      const all = [...document.querySelectorAll('.page')];
      const page = C.special ? null : all[C.page];
      all.forEach(x => { if (x !== page) x.remove(); });
      const pen = t => t.startsWith('§') ? `<span class="pen sig">${t.slice(1)}</span>` : `<span class="pen">${t}</span>`;
      const q = key => page.querySelector(`[data-k="${key}"]`);
      if (page) {
        const eur = v => v.startsWith('§') ? v : v.replace(/^([+−-]?\d{1,3}(\.\d{3})*,\d{2})$/, '$1\u00a0€').replace(/· (\d+,\d{2})$/, '· $1\u00a0€').replace(/^(\d+,\d{2}) \(/, '$1\u00a0€ (');
        Object.entries(C.fill).forEach(([key, v0]) => { const v = eur(v0);
          const el = q(key); if (!el) throw new Error('campo ' + key);
          const slot = el.querySelector(':scope > span:empty');
          if (slot) slot.innerHTML = pen(v); else el.insertAdjacentHTML('beforeend', (el.tagName === 'DIV' && !el.classList.contains('f') ? ' ' : '') + pen(v));
        });
        C.ticks.forEach(key => { const el = q(key); if (!el) throw new Error('caixa ' + key); el.classList.add('tick'); });
        C.legend.forEach(([key], i) => {
          const el = q(key); if (!el) throw new Error('legenda ' + key);
          if (getComputedStyle(el).position === 'static') el.style.position = 'relative';
          el.insertAdjacentHTML('beforeend', `<i class="badge${/^(sg|b\d|t_real|cG|cE|cC|cA|cPP|cM|cME|rt_A)/.test(key) ? ' br' : ''}">${i + 1}</i>`);
        });
        page.querySelector('.foot').remove();
      }
      const wrap = document.createElement('div'); wrap.className = 'case';
      wrap.innerHTML = `<div class="ch"><div class="kicker">${C.kicker}</div><h2>${C.title}</h2>
        <p class="story">${C.story}</p><p class="who">${C.who}</p></div>` +
        (page ? `<div class="body"><div class="form"></div><ol class="legend">${C.legend.map(([, h, t]) => `<li><b>${h}.</b> ${t}</li>`).join('')}</ol></div>` : `<div class="cenw">${CEN}</div>`);
      document.body.prepend(wrap); if (page) wrap.querySelector('.form').appendChild(page);
      const st = document.createElement('style'); st.textContent = `
        .case { height: 190mm; display: flex; flex-direction: column; }
        .ch { border-left: 5px solid #b5651d; background: #fbf3ea; padding: 6px 12px; margin-bottom: 6px; border-radius: 4px; }
        .kicker { font-size: 8pt; color: #b5651d; text-transform: uppercase; letter-spacing: .6px; font-weight: bold; }
        .ch h2 { margin: 1px 0 3px; color: #1F4E5F; font-size: 15pt; }
        .story { margin: 0 0 3px; font-size: 9.3pt; line-height: 1.35; }
        .who { margin: 0; font-size: 8pt; color: #6b4a2a; }
        .body { display: flex; gap: 10px; flex: 1; }
        .form { zoom: .74; width: 277mm; flex: none; padding: 12px 6px 0 14px; }
        .form .page { height: auto; page-break-after: auto; }
        .legend { margin: 6px 0 0; padding: 0; list-style: none; counter-reset: n; font-size: 7.8pt; line-height: 1.3; flex: 1; }
        .legend li { counter-increment: n; position: relative; padding: 0 0 4px 24px; }
        .legend li::before { content: counter(n); position: absolute; left: 0; top: -1px; width: 17px; height: 17px; border-radius: 50%; background: #d7263d; color: #fff; font-weight: bold; font-size: 8pt; display: flex; align-items: center; justify-content: center; }
        .badge { position: absolute; top: -9px; left: -9px; z-index: 5; width: 22px; height: 22px; border-radius: 50%; background: #d7263d; color: #fff; font: bold 11pt Arial; font-style: normal; display: flex; align-items: center; justify-content: center; box-shadow: 0 0 0 2px #fff; }
        .badge.br { left: auto; right: -9px; }
        .pen { color: #1546c8; font-style: italic; font-size: 9.5pt; font-family: "Liberation Sans", Arial; }
        .f .pen { display: block; margin-top: 1px; }
        .num .pen { font-size: 12pt; font-weight: bold; }
        .sig { font-family: "Liberation Serif", serif; font-size: 10.5pt; }
        .box.tick { background: #1546c8; border-color: #1546c8; }
        td .pen { font-size: 8.4pt; }
        .payl i .pen, .t .pen { font-size: 9pt; }
        .line .pen { font-size: 8.4pt; }
        .cenw { flex: 1; display: flex; flex-direction: column; gap: 10px; }
        table.cen td, table.cen th { border: 1px solid #b9c9ce; padding: 6px 8px; font-size: 9.5pt; height: auto; text-align: center; }
        table.cen th { background: #1F4E5F; color: #fff; font-size: 10pt; }
        table.cen td:first-child { text-align: left; font-weight: bold; color: #1F4E5F; background: #f3f6f7; }
        table.cen th.best { background: #2e7d32; }
        table.cen td.best { background: #eef7ee; font-weight: bold; }
        table.cen tr.g td { font-size: 11pt; font-weight: bold; background: #e6eef0; }
        table.cen tr.g td.best { background: #c9e6c9; }
        .concl { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; font-size: 9.3pt; line-height: 1.4; }
        .concl > div { background: #f3f6f7; border-left: 4px solid #1F4E5F; padding: 7px 10px; border-radius: 4px; }
        .concl > div:nth-child(2) { border-color: #2e7d32; background: #eef7ee; }
        .concl .small { grid-column: 1 / -1; font-size: 8pt; color: #6b7b80; background: none; border: none; padding: 0; }`;
      document.head.appendChild(st);
    }, [PAGES[k], CEN]);
    const f = path.join(path.dirname(OUT), `caso${k + 1}.pdf`);
    await p.pdf({ path: f, format: 'A4', landscape: true, printBackground: true, preferCSSPageSize: true });
    pdfs.push(f);
  }
  await b.close();
  console.log(pdfs.join('\n'));
})();
