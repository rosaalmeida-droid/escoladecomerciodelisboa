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

ESTADOS = ["Fresco", "Confecionado", "Congelado"]
EQUIV = ["Menu", "Prato", "Sopa", "Sandes/Salg.", "Sobremesa", "Bolo/Fatia", "Snack", "Bebida"]

def prod_row(i):
    c = lambda j, cls="": f'<td class="{cls}" data-k="p{i}c{j}"></td>'
    est = "<br>".join(box(f"p{i}e{k}", e) for k, e in enumerate(ESTADOS))
    eq = "".join(f'<span>{box(f"p{i}q{k}", e)}</span>' for k, e in enumerate(EQUIV))
    return ("<tr>" + c(0) + c(1) + f'<td class="eq" data-k="p{i}c2">{est}</td><td class="eqg" data-k="p{i}c3">{eq}</td>'
            + c(4) + c(5) + c(6, "calc") + c(7, "calc") + c(8, "calc") + c(9)
            + "".join(c(j, "bar") for j in range(10, 16)) + "</tr>")

def ap_row(i):
    orig = (f'<span class="grp">Cozinha:</span> {box(f"a{i}o0", "Econ.")} {box(f"a{i}o1", "Arca")} <span class="sep">|</span> '
            f'{box(f"a{i}o2", "Bar")} <span class="sep">|</span> {box(f"a{i}o3", "Compra")}')
    return (f'<tr><td data-k="a{i}c0"></td><td data-k="a{i}c1"></td><td data-k="a{i}c2"></td>'
            f'<td class="eq3" data-k="a{i}c3">{orig}</td><td data-k="a{i}c4"></td></tr>')

AP_HEAD = ('<tr><th style="width:33%">Matéria-prima</th><th style="width:10%">Quantidade</th><th style="width:7%">Unid.</th>'
           '<th style="width:36%">Origem<small>de onde veio</small></th><th style="width:14%">Custo previsto<small>€</small></th></tr>')

CSS = open(__file__.replace("gerar_fichas_html.py", "fichas.css"), encoding="utf-8").read()

frente = f'''<div class="page">
  {head("Guia de Transferência Interna", "Sobras e produções que saem da cozinha (ou do bar) para o bar, outro evento ou oferta · FRENTE", "N.º da guia", "num")}
  <div class="order"><b>Preencher por ordem:</b> <span>1 Produtos</span>→<span>2 À parte da requisição <em>(só se aconteceu)</em></span>→<span>3 Cozinha assina</span>→<span>4 Destino recebe</span>→<span>5 Fecho</span>→<span class="v">verso: 6 Almoços · 7 Dinheiro das sobras · 8 Contas</span></div>
  <div class="meta">
    {fld("data", "Data")}{fld("hora", "Hora")}
    <div class="f w4" data-k="atv"><b>Atividade de origem</b><small class="hint">aula, evento ou almoço de onde vêm as sobras</small></div>
    {fld("turma", "Turma")}{fld("prof", "Professor / responsável", "w2")}
  </div>
  <div class="dest" data-k="dest"><b>DESTINO</b>{box("d_bar", "Bar")}{box("d_ev", "Outro evento")}<span class="ln" data-k="d_evn">Nome do evento:</span>
    <span class="sep2"></span>{box("d_of", "Oferta")}<span class="ln" data-k="of_quem">Para quem:</span><span class="ln sm" data-k="of_val">Valor da oferta (doses × preço tabela): €</span></div>
  <div class="serv" data-k="serv"><b>SERVIÇO DE ORIGEM</b>
    {box("s0", "Aula")}{box("s1", "Almoço pedagógico")}{box("s2", "Jantar")}{box("s3", "Coffee break")}{box("s4", "Bar")}{box("s5", "Outro")}
    <small>Almoços, jantares e coffee breaks: preencher também o bloco 6 no verso.</small></div>

  <div class="step"><i>1</i><strong>Produtos que saem</strong><small>a cozinha preenche ao entregar; quem recebe completa as colunas laranja no fecho</small></div>
  <table class="prod">
    <tr><th colspan="10" class="grp1">COZINHA · preenche ao entregar</th><th colspan="6" class="bar grp2">DESTINO (bar ou evento) · preenche no fecho (5)</th></tr>
    <tr>
      <th style="width:11%">Produto / preparação</th><th style="width:8.5%">Forma de consumo<small>como vai ser servido</small></th>
      <th style="width:8%">Estado<small>assinalar um</small></th><th style="width:13%">Equivalência<small>assinalar uma</small></th>
      <th style="width:4.5%">Peso total<small>kg</small></th><th style="width:4.5%">Capitação<small>g/dose</small></th>
      <th class="calc" style="width:4.5%">Doses previstas<small>peso ÷ capitação</small></th><th class="calc" style="width:5%">Preço tabela<small>€/dose</small></th>
      <th class="calc" style="width:5.5%">Valor previsto<small>doses × preço</small></th><th style="width:6%">Consumir até<small>dia e hora</small></th>
      <th class="bar" style="width:4.5%">Doses recebidas</th><th class="bar" style="width:4.5%">Vendidas / usadas</th>
      <th class="bar" style="width:5%">Preço praticado<small>€/dose · só bar</small></th><th class="bar" style="width:4%">Pessoal<small>doses</small></th>
      <th class="bar" style="width:6%">Rejeitadas<small>doses e motivo</small></th><th class="bar" style="width:5.5%">Valor realizado<small>vendidas × preço</small></th>
    </tr>
    {"".join(prod_row(i) for i in range(3))}
  </table>

  <div class="step two" data-k="ap"><i>2</i><strong>Matérias-primas usadas À PARTE DA REQUISIÇÃO</strong><small><b>Só se aconteceu.</b> Tudo o que se juntou e não estava na requisição: tirado do economato ou da arca da cozinha, trazido do bar, ou comprado de propósito.</small>
    <span class="nao">{box("a_nao", "Não houve: passar ao 3")}</span></div>
  <div class="aprow"><table class="ap">{AP_HEAD}{ap_row(0)}{ap_row(1)}{ap_row(2)}</table><table class="ap">{AP_HEAD}{ap_row(3)}{ap_row(4)}{ap_row(5)}</table></div>

  <div class="totals">
    <div class="t" data-k="t_doses">Total de doses previstas <span></span></div>
    <div class="t" data-k="t_prev">Valor previsto <span></span></div>
    <div class="t lt" data-k="t_B"><em>B</em> Total à parte da requisição <span></span></div>
    <div class="t bar" data-k="t_real">Total realizado no bar <span></span></div>
  </div>

  <div class="sign">
    <div class="s" data-k="sg3"><h3>3 · Cozinha: autoriza a saída</h3>
      <p>Produtos sempre sob controlo na cozinha e aptos até à data indicada.</p>{signl("sg3")}</div>
    <div class="s bar" data-k="sg4"><h3>4 · Destino: confirma a receção</h3>
      <p>Recebi os produtos, etiquetados com a data de consumo.</p>{signl("sg4")}</div>
    <div class="s bar" data-k="sg5"><h3>5 · Destino: fecho</h3>
      <p>Recebidas = vendidas + pessoal + rejeitadas.</p>{signl("sg5")}</div>
  </div>
  <div class="foot"><span>Só sobras que nunca saíram da cozinha; o que foi servido em mesa ou buffet não se aproveita. O bar usa esta mesma guia quando produz ou aproveita.</span><span>Continua no verso →</span></div>
</div>'''

def row(label, k, extra=""):
    return f'<div class="payl">{label} <i data-k="{k}" class="{extra}"></i></div>'

verso = f'''<div class="page">
  {head("Guia de Transferência Interna", "Pagamentos, dinheiro das sobras e contas finais · VERSO", "N.º da guia", "num2")}
  <div class="vcols">
    <div class="vleft">
      <div class="s alm" data-k="b6"><h3>6 · Almoços pedagógicos <small>e jantares · confirma a Catarina</small></h3>
        <div class="grid2">
          {row("Pessoas inscritas", "al_insc")}{row("Pessoas que estiveram", "al_est")}
          {row("Pessoas que pagaram", "al_pag")}{row("Pessoas que faltam pagar <small>(inscritas − pagaram)</small>", "al_falt")}
          {row("Preço por pessoa €", "al_preco")}{row("<b>D</b> Valor recebido € <small>(pagaram × preço)</small>", "al_val", "w")}
          {row("Valor por receber € <small>(faltam × preço)</small>", "al_rec", "w")}{row("Coffee break: fatura n.º / valor €", "cb_fat", "w")}
        </div>
        {signl("sg6")}</div>
      <div class="s bar dn" data-k="b7"><h3>7 · Dinheiro das sobras vendidas no bar <small>só destas sobras · assina a Florinda</small></h3>
        <p>Refere-se <b>apenas às sobras desta guia</b>, não às outras vendas do bar. A Florinda é responsável por gerir este dinheiro.</p>
        <div class="grid2">
          {row("<b>E</b> Valor realizado € <small>(total da frente)</small>", "sb_real", "w")}{row("Valor entregue pelo bar €", "sb_ent", "w")}
          {row("Diferença € <small>(entregue − realizado)</small>", "sb_dif", "w")}{row("Motivo, se houver diferença", "sb_mot", "w2")}
        </div>
        {signl("sg7")}</div>
    </div>
    <div class="vright">
      <div class="s ct" data-k="b8"><h3>8 · Contas finais <small>como no Excel, mas à mão · confirma a coordenação</small></h3>
        <table class="contas">
          <tr><th style="width:7%">Linha</th><th style="width:40%">O quê</th><th style="width:33%">De onde vem</th><th style="width:20%">Valor €</th></tr>
          <tr><td class="L">H</td><td>Requisição prevista</td><td class="src">requisição (custo estimado)</td><td data-k="cH"></td></tr>
          <tr><td class="L">A</td><td>Requisição real / fatura</td><td class="src">Registo de Receção, total A</td><td data-k="cA"></td></tr>
          <tr class="sub2"><td class="L">A − H</td><td>Diferença real − prevista</td><td class="src">se positiva, gastou-se mais do que o previsto</td><td data-k="cAH"></td></tr>
          <tr><td class="L">B</td><td>À parte da requisição</td><td class="src">frente, total B (+ o recebido de outros eventos)</td><td data-k="cB"></td></tr>
          <tr class="tot"><td class="L">C</td><td><b>Custo total = A + B</b></td><td class="src"></td><td data-k="cC"></td></tr>
          <tr><td class="L">D</td><td>Receita do almoço ou serviço</td><td class="src">bloco 6 (valor recebido ou fatura)</td><td data-k="cD"></td></tr>
          <tr><td class="L">E</td><td>Sobras vendidas no bar</td><td class="src">bloco 7</td><td data-k="cE"></td></tr>
          <tr><td class="L">F</td><td>Passado a outro evento</td><td class="src">doses usadas × custo por dose</td><td data-k="cF"></td></tr>
          <tr class="tot g"><td class="L">G</td><td><b>Resultado = D + E + F − C</b></td><td class="src">positivo: ganhou-se · negativo: custo da formação</td><td data-k="cG"></td></tr>
          <tr class="sub2"><td class="L">O</td><td>Oferta (só informativo, não entra no G)</td><td class="src">frente, valor da oferta</td><td data-k="cO"></td></tr>
          <tr class="sub2"><td class="L">C ÷ p.</td><td>Custo por pessoa que esteve</td><td class="src">C ÷ pessoas que estiveram</td><td data-k="cPP"></td></tr>
        </table>
        <div class="two-sign"><div><span class="lbl">Coordenação de cozinha</span>{signl("sg8")}</div><div><span class="lbl">Catarina: verificado</span>{signl("sg9")}</div></div>
      </div>
    </div>
  </div>
  <div class="foot"><span>Juntar a esta guia o Registo de Receção (e a fatura) da mesma atividade: as sobras vêm sempre dessa compra.</span><span>No Excel as letras são as mesmas (folha "Resumo por Atividade"): a conta faz-se sozinha.</span></div>
</div>'''

rec_rows = "".join(f'<tr><td data-k="r{i}c0"></td>' + "".join(f'<td data-k="r{i}c{j}" class="{"calc" if j in (5,) else ""}"></td>' for j in range(1, 8))
                   + f'<td class="ckc">{box(f"r{i}ok")}</td></tr>' for i in range(13))
recepcao = f'''<div class="page">
  {head("Registo de Receção de Mercadorias", "Vai agrafado à guia da mesma atividade · confere a fatura com a requisição", "N.º encomenda", "enc")}
  <div class="meta">
    {fld("r_data", "Data")}{fld("r_forn", "Fornecedor", "w2")}{fld("r_fat", "N.º fatura", "w2")}
    {fld("r_atv", "Atividade", "w4")}{fld("r_req", "N.º requisição")}{fld("r_guia", "N.º guia (sobras)")}
  </div>
  <div class="how" data-k="r_how"><span class="ck big">{box("r_anexa")}</span><b>Fatura anexada.</b> A própria fatura pode servir de lista: em vez de copiar os produtos, basta assinalar ✓ em cada linha da fatura que bate com a requisição e escrever aqui <b>só as diferenças</b> (falta, troca, preço diferente, o que fica no economato).</div>
  <table class="rec">
    <tr><th style="width:20%">Produto<small>ou "ver fatura"</small></th><th style="width:9%">Qtd requisitada</th><th style="width:9%">Qtd recebida</th>
      <th style="width:10%">Valor previsto<small>€ · requisição</small></th><th style="width:10%">Valor faturado<small>€ sem IVA</small></th>
      <th class="calc" style="width:9%">Diferença<small>faturado − previsto</small></th><th style="width:12%">Fica no economato<small>qtd e €</small></th>
      <th style="width:15%">Observações</th><th style="width:6%">Bate com a requisição ✓</th></tr>
    {rec_rows}
    <tr class="totr"><td>Totais</td><td></td><td></td><td data-k="rt_H"><em>H</em></td><td data-k="rt_fat"></td><td data-k="rt_dif" class="calc"></td><td data-k="rt_eco"></td><td colspan="2" data-k="rt_A"><em>A</em> = faturado − economato: </td></tr>
  </table>
  <div class="sign">
    <div class="s" data-k="sgr1"><h3>Quem recebeu</h3><p>Contei as quantidades e conferi com a requisição e a fatura.</p>{signl("sgr1")}</div>
    <div class="s" data-k="sgr2"><h3>Responsável pelas compras</h3><p>Verificado contra a nota de encomenda.</p>{signl("sgr2")}</div>
  </div>
  <div class="foot"><span>O total A passa para a linha A das Contas finais da guia. Não substitui o registo HACCP de receção.</span><span>Registar na folha "Receção" com o mesmo n.º de encomenda.</span></div>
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
