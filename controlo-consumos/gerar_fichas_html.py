"""Gera fichas-em-papel.html (Guia frente/verso, Receção, Saídas do Economato, Inventário, Congelados).
Cada campo preenchível tem data-k="..." para os casos de estudo o poderem preencher."""
import sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "fichas-em-papel.html"

def box(k, label=""):
    return f'<span class="ck"><span class="box" data-k="{k}"></span>{label}</span>'

def fld(k, label, cls=""):
    return f'<div class="f {cls}" data-k="{k}"><b>{label}</b></div>'

def head(title, sub, numlabel, numk, verso=False):
    return f'''<div class="top">
    <div class="brand"><img class="logo" src="logo-ecl.png" alt="" onerror="this.remove()"><div><div class="school">Escola de Comércio de Lisboa · Restaurante Pedagógico</div>
      <h1>{title}</h1><div class="sub">{sub}</div></div></div>
    <div class="num" data-k="{numk}"><b>{numlabel}</b><span></span></div>
  </div>'''

def signl(k):
    return f'<div class="line"><div data-k="{k}n">Nome</div><div data-k="{k}a">Assinatura</div><div class="sm" data-k="{k}d">Data</div></div>'

ESTADOS = ["Fresco", "Confecionado"]
CONSERV = ["Refrigerado 0–5 °C", "Congelado ≤ −18 °C", "Temp. ambiente"]
EQUIV = ["Menu", "Prato", "Sopa", "Sandes/Salg.", "Sobremesa", "Bolo/Fatia", "Snack", "Bebida"]

def prod_row(i):
    c = lambda j, cls="": f'<td class="{cls}" data-k="p{i}c{j}"></td>'
    est = "<br>".join(box(f"p{i}e{k}", e) for k, e in enumerate(ESTADOS))
    eq = "".join(f'<span>{box(f"p{i}q{k}", e)}</span>' for k, e in enumerate(EQUIV))
    cons = "<br>".join(box(f"p{i}k{k}", e) for k, e in enumerate(CONSERV)) + '<br><span class="desde">desde:</span>'
    return ("<tr>" + c(0) + c(1) + f'<td class="eq" data-k="p{i}c2">{est}</td><td class="eq cons" data-k="p{i}c3">{cons}</td><td class="eqg" data-k="p{i}c4">{eq}</td>'
            + c(5) + c(6) + c(7, "calc") + c(8, "calc") + c(9, "calc") + c(10)
            + "".join(c(j, "bar") for j in range(11, 17)) + "</tr>")

def ap_row(i):
    orig = (f'<span class="grp">Cozinha:</span> {box(f"a{i}o0", "Econ.")} {box(f"a{i}o1", "Arca")} <span class="sep">|</span> '
            f'{box(f"a{i}o2", "Bar")} <span class="sep">|</span> {box(f"a{i}o3", "Compra")}')
    return (f'<tr><td data-k="a{i}c0"></td><td data-k="a{i}c1"></td><td data-k="a{i}c2"></td>'
            f'<td class="eq3" data-k="a{i}c3">{orig}</td><td data-k="a{i}c4"></td></tr>')

AP_HEAD = ('<tr><th style="width:33%">Matéria-prima</th><th style="width:10%">Quantidade</th><th style="width:7%">Unid.</th>'
           '<th style="width:36%">Origem<small>de onde veio</small></th><th style="width:14%">Custo previsto<small>€</small></th></tr>')

CSS = open(__file__.replace("gerar_fichas_html.py", "fichas.css"), encoding="utf-8").read()

frente = f'''<div class="page">
  {head("Guia de Transferência Interna", "Produção para o bar e aproveitamento de excedentes de produção · cozinha → bar, outro evento ou oferta · FRENTE", "N.º da guia", "num")}
  <div class="order"><b>Preencher por ordem:</b> <span>1 Produtos</span>→<span>2 Complementares <em>(se aplicável)</em></span>→<span>3 Doses</span>→<span>4 Valor previsto</span>→<span>5 Cozinha assina</span>→<span>6 Destino recebe</span>→<span>7 Fecho</span>→<span class="v">verso: 8 Almoços · 9 Bar · 10 Contas</span></div>
  <div class="meta">
    {fld("data", "Data")}{fld("hora", "Hora")}
    <div class="f w4" data-k="atv"><b>Atividade de origem</b><small class="hint">aula, evento ou almoço de origem</small></div>
    {fld("turma", "Turma")}{fld("prof", "Professor / responsável", "w2")}
  </div>
  <div class="dest" data-k="dest"><b>DESTINO</b>{box("d_bar", "Bar")}{box("d_ev", "Outro evento")}<span class="ln" data-k="d_evn">Nome do evento:</span>
    <span class="sep2"></span>{box("d_of", "Oferta")}<span class="ln" data-k="of_quem">Para quem:</span><span class="ln sm" data-k="of_val">Valor da oferta (doses × preço tabela): €</span></div>
  <div class="serv" data-k="serv"><b>SERVIÇO DE ORIGEM</b>
    {box("s0", "Aula")}{box("s1", "Almoço pedagógico")}{box("s2", "Jantar")}{box("s3", "Coffee break")}{box("s4", "Bar")}{box("s5", "Outro")}
    <small>Almoços, jantares e coffee breaks: preencher também o bloco 8 no verso.</small></div>

  <div class="step"><i>1</i><strong>Produtos transferidos</strong><small>a cozinha preenche ao entregar; quem recebe completa as colunas laranja no fecho</small></div>
  <table class="prod">
    <tr><th colspan="11" class="grp1">COZINHA · preenche ao entregar</th><th colspan="6" class="bar grp2">DESTINO (bar ou evento) · preenche no fecho (7)</th></tr>
    <tr>
      <th style="width:10%">Produto / preparação</th><th style="width:7%">Forma de consumo<small>como vai ser servido</small></th>
      <th style="width:6.5%">Estado<small>assinalar um</small></th><th style="width:8.5%">Método de conservação<small>assinalar e datar</small></th><th style="width:12%">Equivalência<small>assinalar uma</small></th>
      <th style="width:4.5%">Peso total<small>kg</small></th><th style="width:4.5%">Capitação<small>g/dose</small></th>
      <th class="calc" style="width:4.5%">Doses previstas<small>peso ÷ capitação</small></th><th class="calc" style="width:5%">Preço tabela<small>€/dose</small></th>
      <th class="calc" style="width:5%">Valor previsto<small>doses × preço</small></th><th style="width:5%">Consumir até<small>dia e hora</small></th>
      <th class="bar" style="width:4.5%">Doses recebidas</th><th class="bar" style="width:4.5%">Vendidas / usadas</th>
      <th class="bar" style="width:5%">Preço praticado<small>€/dose · só bar</small></th><th class="bar" style="width:4%">Pessoal<small>doses</small></th>
      <th class="bar" style="width:5%">Rejeitadas<small>doses e motivo</small></th><th class="bar" style="width:5.5%">Valor realizado<small>vendidas × preço</small></th>
    </tr>
    {"".join(prod_row(i) for i in range(3))}
  </table>

  <div class="step two" data-k="ap"><i>2</i><strong>Matérias-primas complementares (não incluídas na requisição)</strong><small><b>Só se aplicável.</b> Matérias-primas utilizadas na regeneração, transformação ou finalização das preparações aproveitadas: do economato ou da arca da cozinha, do bar, ou de compra específica.</small>
    <span class="nao">{box("a_nao", "Não aplicável: passar ao 3")}</span></div>
  <div class="aprow"><table class="ap">{AP_HEAD}{ap_row(0)}{ap_row(1)}{ap_row(2)}</table><table class="ap">{AP_HEAD}{ap_row(3)}{ap_row(4)}{ap_row(5)}</table></div>

  <div class="totals">
    <div class="t" data-k="t_doses"><i class="n">3</i> Total de doses previstas <span></span></div>
    <div class="t" data-k="t_prev"><i class="n">4</i> Valor previsto total <span></span></div>
    <div class="t lt" data-k="t_B"><em>B</em> Total de matérias-primas complementares <span></span></div>
    <div class="t bar" data-k="t_real">Total realizado no bar <small>(fecho 7)</small> <span></span></div>
  </div>

  <div class="sign">
    <div class="s" data-k="sg3"><h3>5 · Cozinha: autoriza a saída</h3>
      <p>Produtos mantidos sob controlo na cozinha, no método de conservação indicado, aptos até à data indicada.</p>{signl("sg3")}</div>
    <div class="s bar" data-k="sg4"><h3>6 · Destino: confirma a receção</h3>
      <p>Recebi os produtos, etiquetados com a data de consumo.</p>{signl("sg4")}</div>
    <div class="s bar" data-k="sg5"><h3>7 · Destino: fecho</h3>
      <p>Recebidas = vendidas + pessoal + rejeitadas.</p>{signl("sg5")}</div>
  </div>
  <div class="foot"><span>Só se aproveitam excedentes de produção que nunca saíram da cozinha; produtos expostos em buffet ou em serviço de sala não são aproveitados. O bar usa esta mesma guia.</span><span>Continua no verso →</span></div>
</div>'''

def row(label, k, extra=""):
    return f'<div class="payl">{label} <i data-k="{k}" class="{extra}"></i></div>'

verso = f'''<div class="page">
  {head("Guia de Transferência Interna", "Receitas, pagamentos e contas finais · VERSO", "N.º da guia", "num2")}
  <div class="vcols">
    <div class="vleft">
      <div class="s alm" data-k="b6"><h3>8 · Almoços pedagógicos <small>e jantares · a Rosário recebe o dinheiro · a Rosa Bule (serviço de restaurante) confirma os valores</small></h3>
        <table class="alt">
          <tr><th style="width:24%">Tipo de pessoa</th><th style="width:9%">Preço pago</th><th class="cph" style="width:11%">Margem oferecida pela escola<small>referência − preço pago</small></th><th style="width:9%">Inscritos</th><th style="width:9%">Pagaram</th><th style="width:9%">Faltam pagar</th><th style="width:14%">Valor recebido €<small>pagaram × preço</small></th><th class="cph" style="width:15%">Margem da escola €<small>inscritos × margem</small></th></tr>
          <tr><td class="tl">Alunos</td><td class="pr">8,00 €</td><td class="cp">7,00 €</td><td data-k="al_a_i"></td><td data-k="al_a_p"></td><td data-k="al_a_f"></td><td data-k="al_a_v"></td><td class="cpv" data-k="al_a_c"></td></tr><tr><td class="tl">Internos, convidados e familiares <small>professores, colaboradores, familiares</small></td><td class="pr">12,00 €</td><td class="cp">3,00 €</td><td data-k="al_p_i"></td><td data-k="al_p_p"></td><td data-k="al_p_f"></td><td data-k="al_p_v"></td><td class="cpv" data-k="al_p_c"></td></tr><tr><td class="tl">Externos à escola</td><td class="pr">15,00 €</td><td class="cp">0,00 €</td><td data-k="al_e_i"></td><td data-k="al_e_p"></td><td data-k="al_e_f"></td><td data-k="al_e_v"></td><td class="cpv" data-k="al_e_c"></td></tr><tr><td class="tl">Takeaway <small>+ 0,20 € por caixa</small></td><td class="pr">8,00 €</td><td class="cp">3,00 €</td><td data-k="al_k_i"></td><td data-k="al_k_p"></td><td data-k="al_k_f"></td><td data-k="al_k_v"></td><td class="cpv" data-k="al_k_c"></td></tr>
          <tr class="tt"><td class="tl">Total</td><td></td><td></td><td data-k="al_t_i"></td><td data-k="al_t_p"></td><td data-k="al_t_f"></td><td data-k="al_t_v"></td><td class="cpv" data-k="al_t_c"><b class="p">P</b> </td></tr>
        </table>
        <div class="refp">Preço de referência: 15 € por refeição. A diferença para o preço pago é a margem que a escola oferece: 7 € por aluno, 3 € por interno, convidado ou familiar, e 3 € por takeaway (referência 11 €, sem bebidas). Quem reservou e não veio não conta.</div>
        <div class="grid2">
          {row("Refeições servidas", "al_est")}{row("Valor por receber € <small>(faltam × preço)</small>", "al_rec", "w")}
          {row("Caixas de takeaway e extras €", "al_ext")}{row("Coffee break: fatura n.º / valor €", "cb_fat", "w")}
          {row("<b class=\"dl\">D</b> Total com os pagamentos todos efetuados € <small>(recebido + por receber)</small>", "al_D", "w")}
        </div>
        <div class="two-sign"><div><span class="lbl g">Dinheiro recebido (Rosário)</span>{signl("sg6")}</div><div><span class="lbl g">Valores confirmados (Rosa Bule)</span>{signl("sg6c")}</div></div></div>
      <div class="s bar dn" data-k="b7"><h3>9 · Receita do bar <small>produção e aproveitamentos desta guia · confirma a Florinda</small></h3>
        <p>Refere-se <b>apenas aos produtos desta guia</b> (produção para o bar e aproveitamento de excedentes), e não às restantes vendas do bar. A Florinda é responsável pela gestão desta receita.</p>
        <div class="grid2">
          {row("<b>E</b> Valor realizado € <small>(total da frente)</small>", "sb_real", "w")}{row("Valor entregue pelo bar €", "sb_ent", "w")}
          {row("Diferença € <small>(entregue − realizado)</small>", "sb_dif", "w")}{row("Motivo, se houver diferença", "sb_mot", "w2")}
        </div>
        {signl("sg7")}</div>
    </div>
    <div class="vright">
      <div class="s ct" data-k="b8"><h3>10 · Contas finais <small>preço de referência: 15 € por refeição · como no Excel, mas à mão · confirma a coordenação</small></h3>
        <table class="contas">
          <tr><th style="width:8%">Linha</th><th style="width:38%">Descrição</th><th style="width:36%">Origem do valor</th><th style="width:18%">Valor €</th></tr>
          <tr><td class="L">H</td><td>Requisição prevista</td><td class="src">requisição (custo estimado)</td><td data-k="cH"></td></tr>
          <tr><td class="L">A</td><td>Custo real das matérias-primas requisitadas</td><td class="src">Registo de Receção, total A (sem registo: A = H)</td><td data-k="cA"></td></tr>
          <tr class="sub2"><td class="L">A − H</td><td>Desvio orçamental</td><td class="src">positivo: acima do previsto</td><td data-k="cAH"></td></tr>
          <tr><td class="L">B</td><td>Matérias-primas complementares</td><td class="src">frente, total B (+ transferências recebidas de outros eventos)</td><td data-k="cB"></td></tr>
          <tr class="tot"><td class="L">C</td><td><b>Custo total de produção = A + B</b></td><td class="src"></td><td data-k="cC"></td></tr>
          <tr><td class="L">D</td><td>Receita do serviço, com os pagamentos todos efetuados</td><td class="src">bloco 8: recebido + por receber, ou fatura</td><td data-k="cD"></td></tr>
          <tr class="sub2"><td class="L">R</td><td>Dos quais por receber (informativo, já incluído em D)</td><td class="src">bloco 8: quem ainda não pagou</td><td data-k="cR"></td></tr>
          <tr><td class="L">E</td><td>Receita do bar</td><td class="src">bloco 9: valor realizado</td><td data-k="cE"></td></tr>
          <tr><td class="L">F</td><td>Valor transferido para outro evento</td><td class="src">doses utilizadas × custo por dose</td><td data-k="cF"></td></tr>
          <tr class="tot g"><td class="L">G</td><td><b>Resultado real = D + E + F − C</b></td><td class="src">o que a escola recebe, com os pagamentos todos efetuados</td><td data-k="cG"></td></tr>
          <tr class="tot g"><td class="L">ME</td><td><b>Margem de excedente real = G ÷ (D + E + F)</b></td><td class="src">% que sobra das receitas, depois dos custos</td><td data-k="cME"></td></tr>
          <tr class="sub2"><td class="L">O</td><td>Valor de oferta (informativo, não entra no resultado)</td><td class="src">frente: doses × preço de tabela</td><td data-k="cO"></td></tr>
          <tr class="sub2"><td class="L">C ÷ N</td><td>Custo por refeição servida</td><td class="src">C ÷ N.º de refeições servidas (bloco 8)</td><td data-k="cPP"></td></tr>
          <tr class="refh"><td colspan="4">Ao preço de referência (15 €): o valor do nosso trabalho</td></tr>
          <tr class="ref"><td class="L">P</td><td>Margem oferecida pela escola</td><td class="src">bloco 8: referência − preço pago, por pessoa</td><td data-k="cP"></td></tr>
          <tr class="ref tot"><td class="L">G + P</td><td><b>Excedente ao preço de referência = G + P</b></td><td class="src">o que sobraria depois dos custos, a 15 € por refeição</td><td data-k="cGP"></td></tr>
          <tr class="ref tot"><td class="L">MR</td><td><b>Margem de excedente = (G + P) ÷ (D + E + F + P)</b></td><td class="src">% que sobraria a 15 € por refeição</td><td data-k="cMR"></td></tr>
          <tr class="ref"><td class="L">FC</td><td>Food cost = C ÷ (D + E + F + P)</td><td class="src">custo das matérias-primas ÷ receitas</td><td data-k="cM"></td></tr>
        </table>
        <div class="realbox"><span class="rl">Resultado real <b>G</b> · o que fica para a escola, com os pagamentos todos efetuados</span><span class="rv" data-k="cG2"><span></span> €</span></div>
        <div class="conc" data-k="concl"><b>Avaliação ao preço de referência (pelo food cost):</b> {box("cc0", "Positivo forte")} {box("cc1", "Positivo")} {box("cc2", "Positivo fraco")} {box("cc3", "Negativo próximo do custo")} {box("cc4", "Muito negativo")}
          <div class="rule">Pelo food cost (FC): <b>positivo forte</b> até 35% (o normal na restauração) · <b>positivo</b> de 35% a 50% · <b>positivo fraco</b> de 50% a 100% · <b>negativo próximo do custo</b> de 100% a 140% · <b>muito negativo</b> acima de 140%.</div>
          <div class="obs" data-k="cobs">Observações:</div></div>
        <div class="two-sign"><div><span class="lbl">Coordenação de cozinha</span>{signl("sg8")}</div><div><span class="lbl">Catarina: verificado</span>{signl("sg9")}</div></div>
      </div>
    </div>
  </div>
  <div class="foot"><span>Juntar a esta guia o Registo de Receção e as faturas da mesma atividade: é a origem das matérias-primas aproveitadas.</span><span>No Excel as letras são as mesmas (folha "Resumo por Atividade"): a conta faz-se sozinha.</span></div>
</div>'''

rec_rows = "".join(f'<tr><td data-k="r{i}c0"></td>' + "".join(f'<td data-k="r{i}c{j}" class="{"calc" if j in (6,) else ""}"></td>' for j in range(1, 9))
                   + f'<td class="ckc">{box(f"r{i}ok")}</td></tr>' for i in range(13))
recepcao = f'''<div class="page">
  {head("Registo de Receção de Mercadorias", "Vai agrafado à guia da mesma atividade · confere a fatura com a requisição", "N.º encomenda", "enc")}
  <div class="meta">
    {fld("r_data", "Data")}{fld("r_atv", "Atividade", "w4")}{fld("r_req", "N.º requisição")}{fld("r_guia", "N.º guia de transferência", "w2")}
  </div>
  <div class="fats"><b>FATURAS</b>{"".join(f'<span class="fx"><em>F{n}</em> Fornecedor <i data-k="f{n}f"></i> N.º <i data-k="f{n}n" class="nn"></i></span>' for n in (1, 2, 3))}</div>
  <div class="how" data-k="r_how"><span class="ck big">{box("r_anexa")}</span><b>Faturas anexadas</b> (uma por fornecedor, identificadas F1, F2, F3). Cada fatura pode servir de lista: em vez de copiar os produtos, basta assinalar ✓ em cada linha que bate com a requisição e escrever aqui <b>só as diferenças</b> (falta, troca, preço diferente, o que fica no economato).</div>
  <table class="rec">
    <tr><th style="width:17%">Produto<small>ou "ver fatura"</small></th><th style="width:5%">Fatura<small>F1, F2…</small></th><th style="width:8%">Qtd requisitada</th><th style="width:9%">Qtd recebida</th>
      <th style="width:10%">Valor previsto<small>€ · requisição</small></th><th style="width:10%">Valor faturado<small>€ sem IVA</small></th>
      <th class="calc" style="width:9%">Diferença<small>faturado − previsto</small></th><th style="width:12%">Fica no economato<small>qtd e €</small></th>
      <th style="width:13%">Observações</th><th style="width:6%">Bate com a requisição ✓</th></tr>
    {rec_rows}
    <tr class="totr"><td>Totais</td><td></td><td></td><td></td><td data-k="rt_H"><em>H</em></td><td data-k="rt_fat"></td><td data-k="rt_dif" class="calc"></td><td data-k="rt_eco"></td><td colspan="2" data-k="rt_A"><em>A</em> = faturado − economato: </td></tr>
  </table>
  <div class="sign">
    <div class="s" data-k="sgr1"><h3>Receção das matérias-primas <small>Raquel Ratado</small></h3><p>Contei as quantidades e conferi com a requisição e as faturas.</p>{signl("sgr1")}</div>
    <div class="s" data-k="sgr2"><h3>Responsável pelas compras</h3><p>Verificado contra a nota de encomenda.</p>{signl("sgr2")}</div>
    <div class="s" data-k="sgr3"><h3>Arquivo das faturas <small>Florinda</small></h3><p>Faturas recebidas e arquivadas com este registo.</p>{signl("sgr3")}</div>
  </div>
  <div class="foot"><span>O total A passa para a linha A das Contas finais da guia. Se este registo não for preenchido, considera-se que chegou tudo exatamente como na requisição (A = H). Não substitui o registo HACCP de receção.</span><span>Registar na folha "Receção" com o mesmo n.º de encomenda.</span></div>
</div>'''

def simple_table(cols, n, cls=""):
    h = "".join(f'<th style="width:{w}%">{t}</th>' for t, w, *_ in cols)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" if isinstance(c, str) else "<td></td>" for c in [x[2] if len(x) > 2 else None for x in cols]) + "</tr>" for _ in range(n))
    return f'<table class="{cls}"><tr>{h}</tr>{body}</table>'

SERV = f'{box("x", "Cozinha")} {box("x", "Bar")}'.replace('data-k="x"', '')
saidas = f'''<div class="page">
  {head("Registo de Saídas do Economato", "Tudo o que sai do economato sem requisição · cozinha e bar", "Mês", "se_mes")}
  <div class="how">O <b>bar também regista</b> aqui o que leva do economato, mesmo quando é para um pedido da cozinha. Se a saída já está na parte 2 de uma guia, não repetir.</div>
  {simple_table([("Data", 7), ("Quem levou", 13), ("Serviço", 11, SERV), ("Para quê / atividade", 22), ("Produto", 19), ("Qtd", 6), ("Unid.", 5), ("N.º guia ou pedido", 8), ("Assinatura", 9)], 20, "sd")}
  <div class="foot"><span>Fica no economato. A pessoa do apoio à cozinha passa para a folha "Saídas Economato" no fim de cada semana.</span><span></span></div>
</div>'''

inv_cols = [("Produto", 40), ("Unid.", 10), ("Qtd contada", 15), ("Validade mais próxima", 18), ("Obs.", 17)]
inventario = f'''<div class="page">
  {head("Inventário Mensal do Economato", "Contagem de todos os produtos e quantidades, uma vez por mês", "Mês", "iv_mes")}
  <div class="meta">{fld("iv_data", "Data da contagem")}{fld("iv_local", "Local (economato, arca, câmara, bar)", "w2")}{fld("iv_quem", "Contado por (apoio à cozinha / aula técnica)", "w2")}</div>
  <div class="aprow">{simple_table(inv_cols, 21, "iv")}{simple_table(inv_cols, 21, "iv")}</div>
  <div class="foot"><span>Assinalar com * o que acaba o prazo este mês: entra na lista do que usar primeiro.</span><span>Passar para a folha "Inventário Economato".</span></div>
</div>'''

DEC = " ".join(f'{box("x", t)}' for t in ["Consumir já", "Escoar no bar até", "Reserva p/ evento", "Aulas", "Rejeitar"]).replace('data-k="x"', '')
congelados = f'''<div class="page">
  {head("Levantamento de Congelados", "O que há na arca e o que se decide fazer com cada produto", "Data", "cg_data")}
  <div class="how"><b>Prioridades:</b> 1. o que tem de ser consumido rapidamente (consumir já ou escoar no bar até à data) · 2. o que fica reservado para eventos (<b>produção antecipada</b>) · 3. aulas e manutenção. O que já não serve, rejeitar e registar o motivo.</div>
  {simple_table([("Produto / preparação", 18), ("Atividade de origem", 15), ("Qtd kg", 6), ("Doses", 5), ("Congelado em", 8), ("Consumir até", 8), ("Decisão", 28, DEC), ("Para que evento ou aula", 12)], 17, "cg")}
  <div class="foot"><span>Responsável: ____________________ · Revisto em: ____/____</span><span>Passar para a folha "Congelados".</span></div>
</div>'''

html = f'''<!DOCTYPE html>
<html lang="pt-PT"><head><meta charset="utf-8"><title>Fichas em papel</title><style>{CSS}</style></head><body>
{frente}
{verso}
{recepcao}
{saidas}
{inventario}
{congelados}
</body></html>'''
open(OUT, "w", encoding="utf-8").write(html)
print("ok", OUT)
