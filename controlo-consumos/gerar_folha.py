import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule, CellIsRule
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as L

OUT = sys.argv[1]
N = 500  # linhas preparadas em cada registo
F = "Arial"
TEAL = "1F4E5F"; TEAL2 = "D6E6EA"; INPUT = "FFF2CC"; CALC = "F2F2F2"; WHITE = "FFFFFF"
thin = Side(style="thin", color="BFBFBF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
EUR = '#,##0.00 €;-#,##0.00 €;"-"'
EUR4 = '#,##0.0000 €;-#,##0.0000 €;"-"'
QTY = '#,##0.00;-#,##0.00;"-"'
INT = '#,##0;-#,##0;"-"'
PCT = '0.0%;-0.0%;"-"'
DATE = 'dd/mm/yyyy'

wb = Workbook()

def fmt_cell(c, bold=False, color="000000", fill=None, size=10, align=None, wrap=False, num=None):
    c.font = Font(name=F, bold=bold, color=color, size=size)
    if fill: c.fill = PatternFill("solid", fgColor=fill)
    c.alignment = Alignment(horizontal=align, vertical="center", wrap_text=wrap)
    if num: c.number_format = num

def sheet(title, cols, tab=TEAL):
    """cols: list of (header, width, kind, numfmt, formula_or_None, note)
       kind: 'in' (preencher) or 'calc' (automático)"""
    ws = wb.create_sheet(title)
    ws.sheet_properties.tabColor = tab
    for j, (h, w, kind, num, formula, note) in enumerate(cols, start=1):
        c = ws.cell(row=1, column=j, value=h)
        fmt_cell(c, bold=True, color=WHITE, fill=TEAL if kind == "in" else "5B7F8A", align="center", wrap=True)
        c.border = BOX
        if note: c.comment = Comment(note, "ECL")
        ws.column_dimensions[L(j)].width = w
        for r in range(2, N + 2):
            cc = ws.cell(row=r, column=j)
            if formula:
                cc.value = formula.format(r=r)
            fmt_cell(cc, fill=INPUT if kind == "in" else None, num=num, wrap=False)
            cc.border = BOX
    ws.row_dimensions[1].height = 42
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{L(len(cols))}{N+1}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "1:1"
    return ws

def dv_list(ws, formula, col, allow_blank=True):
    dv = DataValidation(type="list", formula1=formula, allow_blank=allow_blank, showDropDown=False)
    dv.error = "Escolha um valor da lista."; dv.errorTitle = "Valor inválido"
    ws.add_data_validation(dv); dv.add(f"{col}2:{col}{N+1}")

def put(ws, row, values):
    for j, v in enumerate(values, start=1):
        if v is not None:
            ws.cell(row=row, column=j, value=v)

# ---------------- Como usar ----------------
ws0 = wb.active; ws0.title = "Como usar"
ws0.sheet_properties.tabColor = "C00000"
ws0.column_dimensions["A"].width = 4; ws0.column_dimensions["B"].width = 30; ws0.column_dimensions["C"].width = 95
rows = [
    ("Controlo de Consumos e Aproveitamento | Restaurante Pedagógico", None),
    ("Escola de Comércio de Lisboa · Curso de Cozinha/Pastelaria", None),
    (None, None),
    ("Objetivo", "Saber, para cada atividade (aula, evento, almoço pedagógico), o que foi pedido, o que chegou, quanto custou, o que passou para o bar e quanto se vendeu. Não é um registo HACCP: é controlo interno de custos."),
    (None, None),
    ("Legenda", None),
    ("Célula amarela", "Preencher à mão."),
    ("Célula branca", "Calculada automaticamente. Não escrever por cima."),
    ("Cabeçalho escuro", "Coluna a preencher. Cabeçalho cinzento-azulado: coluna automática."),
    (None, None),
    ("Circuito", None),
    ("1. Atividades", "Registar a atividade antes de tudo, com um nome que não se repita (ex.: Almoço Cozido 04/12). Almoços pedagógicos: inscritos e pagamentos por tipo de pessoa, com quatro preços: alunos 8 €, internos (professores e colaboradores), convidados e familiares 12 €, externos à escola 15 €, takeaway 8 € (mais 0,20 € por caixa, registado em «Outros valores recebidos»). O preço de referência é 15 €: a diferença é a margem que a escola oferece (7 € por aluno, 3 € por interno, convidado ou familiar, 3 € por takeaway, cuja referência é 11 € porque não inclui bebidas; alterável na folha Equivalências Bar). Quem reservou e não veio não entra nos inscritos: fica nas notas. Quem ainda não pagou fica registado aqui (pessoas e valor por receber), mas nas contas finais considera-se que os pagamentos são todos efetuados: G é o resultado com os pagamentos todos efetuados, P é a margem oferecida pela escola e G + P é o excedente se tudo fosse cobrado ao preço de referência. A margem de excedente (ME = G ÷ receitas D + E + F) diz que parte das receitas sobra depois dos custos; MR é a mesma conta ao preço de referência. A folha calcula quem falta pagar, o valor recebido e o valor por receber. Coffee breaks: valor e n.º da fatura. O dinheiro é recebido pela Rosário e os valores são confirmados pela Rosa Bule, responsável pelo serviço de restaurante."),
    ("2. Produtos", "Catálogo com embalagem, conteúdo e preço. O custo por kg, L ou unidade é calculado. Atualizar o preço sempre que chega uma fatura nova."),
    ("3. Requisições", "O professor pede em kg, L ou un. A folha mostra as embalagens necessárias e o custo previsto (H). As compras indicam o N.º de encomenda."),
    ("4. Receção", "Quem recebe confere cada fatura com a requisição (pode haver várias faturas: talho, frutaria, mercearia…). Situação: Conforme, Falta, Excesso para economato, Não requisitado. O custo real (A) volta sozinho para a atividade. O remanescente das embalagens fica no economato e não é imputado à atividade."),
    ("5. Guia Transferência", "Parte 1 da guia: produção para o bar e aproveitamento de excedentes de produção, com estado, método de conservação e data. Destino: Bar, Outro evento ou Oferta (ex.: Festival das Sopas: a folha calcula o valor da oferta). No fecho, o bar regista doses recebidas, vendidas, preço praticado, pessoal e rejeitadas. A Florinda confirma a receita entregue pelo bar."),
    ("6. Guia - Complementares", "Parte 2 da mesma guia, só se aplicável: matérias-primas complementares, não incluídas na requisição, utilizadas na regeneração, transformação ou finalização das preparações aproveitadas (economato, arca, bar ou compra específica). Em compras, escrever o preço pago."),
    ("7. Saídas Economato", "Tudo o que sai do economato sem requisição e sem guia, pela cozinha ou pelo bar (o bar também regista, mesmo quando leva para um pedido da cozinha). Se a saída já está na parte 2 de uma guia, não repetir."),
    ("Avaliação", "No fim, o Resumo calcula o food cost (custo das matérias-primas C ÷ receitas D + E + F + P, incluindo a margem oferecida pela escola) e avalia o resultado: Positivo forte (food cost até 35%, o normal na restauração), Positivo (entre 35% e 50%), Positivo fraco (entre 50% e 100%), Negativo próximo do custo (entre 100% e 140%) e Muito negativo (acima de 140%). Os limites mudam-se na folha Equivalências Bar."),
    ("8. Resumo por Atividade", "Contas finais com as mesmas letras da guia em papel: H requisição prevista · A custo real das matérias-primas requisitadas (todas as faturas) · B matérias-primas complementares · C = A + B custo total de produção · D receita do serviço · E receita do bar · F transferido para outros eventos · G = D + E + F - C resultado · O valor de oferta (informativo) · custo por refeição servida."),
    ("9. Cenários", "Antes de decidir o aproveitamento dos excedentes: compara sopa, feijoada, as duas, ou oferta. Basta mudar as células amarelas."),
    ("10. Inventário Economato", "Contagem mensal de todos os produtos e quantidades, feita pela pessoa do apoio à cozinha (pode ser em aula técnica). Assinala o que está a acabar o prazo."),
    ("11. Congelados", "Levantamento da arca: o que consumir já, o que escoar no bar até à data, o que fica reservado para eventos (produção antecipada) e o que vai para aulas."),
    ("12. Equivalências Bar", "Preços por dose no bar. Sopa 1,20 € (sopa forte pode ser vendida a 1,40 €), prato 4,20 €, menu 5,50 €. A confirmar pela direção."),
    (None, None),
    ("Linhas de exemplo", "As linhas marcadas com (exemplo) e os números começados por EX- são exemplos para mostrar o funcionamento. Apagar antes de começar a usar. Os preços do catálogo são ilustrativos: substituir pelos da última fatura."),
]
for i, (a, b) in enumerate(rows, start=1):
    ca = ws0.cell(row=i, column=2, value=a); cb = ws0.cell(row=i, column=3, value=b)
    fmt_cell(ca, bold=True, color=TEAL); fmt_cell(cb, wrap=True)
    if b and len(b) > 95: ws0.row_dimensions[i].height = 15 * (len(b) // 95 + 1)
fmt_cell(ws0["B1"], bold=True, color=TEAL, size=16); fmt_cell(ws0["B2"], color="595959", size=11)
fmt_cell(ws0["B6"], bold=True, color=TEAL, size=12); fmt_cell(ws0["B11"], bold=True, color=TEAL, size=12)
ws0["C7"].fill = PatternFill("solid", fgColor=INPUT)
ws0["C9"].fill = PatternFill("solid", fgColor=TEAL); ws0["C9"].font = Font(name=F, color=WHITE)
ws0.sheet_view.showGridLines = False
import os
_logo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo-ecl.png")
if os.path.exists(_logo):  # logótipo da ECL, se estiver na pasta
    from openpyxl.drawing.image import Image as XLImage
    _img = XLImage(_logo); _w, _h = _img.width, _img.height
    _img.height = 58; _img.width = round(_w * 58 / _h)
    ws0.add_image(_img, "C1")

# ---------------- Equivalências Bar ----------------
eq = wb.create_sheet("Equivalências Bar"); eq.sheet_properties.tabColor = "7F6000"
hdr = ["Equivalência", "Preço de venda por dose (€)", "Descrição"]
for j, h in enumerate(hdr, 1):
    c = eq.cell(row=1, column=j, value=h); fmt_cell(c, bold=True, color=WHITE, fill=TEAL, align="center", wrap=True); c.border = BOX
eqs = [("Menu", 5.50, "Prato principal, sopa, sobremesa e sumo (a confirmar)"),
       ("Prato", 4.20, "Prato principal vendido no bar (a confirmar)"),
       ("Sopa", 1.20, "Taça de sopa. Sopa forte (ex.: sopa de cozido) pode ser vendida a 1,40 € como preço praticado"),
       ("Sandes / Salgado", 1.50, "Sandes, salgado, quiche à fatia"),
       ("Sobremesa", 1.50, "Sobremesa individual"),
       ("Bolo / Fatia", 1.20, "Fatia de bolo ou pastelaria individual"),
       ("Snack", 1.00, "Bolachas, pequenos salgados, porção pequena"),
       ("Bebida", 1.00, "Sumo, bebida preparada")]
for i, (a, b, d) in enumerate(eqs, start=2):
    for j, v in enumerate((a, b, d), 1):
        c = eq.cell(row=i, column=j, value=v); fmt_cell(c, fill=INPUT, num=EUR if j == 2 else None); c.border = BOX
for i in range(len(eqs) + 2, 22):
    for j in range(1, 4):
        c = eq.cell(row=i, column=j); fmt_cell(c, fill=INPUT, num=EUR if j == 2 else None); c.border = BOX
eq["B1"].comment = Comment("Preços propostos, a aprovar pela direção. Alterar aqui: a Guia de Transferência usa estes valores.", "ECL")
eq.column_dimensions["A"].width = 22; eq.column_dimensions["B"].width = 16; eq.column_dimensions["C"].width = 48
eq.row_dimensions[1].height = 32; eq.freeze_panes = "A2"
eq["E1"] = "Preços propostos, a aprovar pela direção."; fmt_cell(eq["E1"], color="C00000", bold=True)
eq["E3"] = "Almoços pedagógicos"; eq["F3"] = "Preço pago por pessoa (€)"; eq["G3"] = "Margem oferecida pela escola (€) = referência − preço pago"; eq["H3"] = "Preço de referência (€)"
for c in (eq["E3"], eq["F3"], eq["G3"], eq["H3"]):
    fmt_cell(c, bold=True, color=WHITE, fill="2E7D32", align="center", wrap=True); c.border = BOX
for i, (t, v) in enumerate((("Alunos", 8.0), ("Internos (professores e colaboradores), convidados e familiares", 12.0), ("Externos à escola", 15.0), ("Takeaway (+ 0,20 € por caixa)", 8.0)), start=4):
    a_, b_, c_ = eq.cell(row=i, column=5, value=t), eq.cell(row=i, column=6, value=v), eq.cell(row=i, column=7, value=f"=MAX(0,H{i}-F{i})")
    d_ = eq.cell(row=i, column=8, value=11.0 if t.startswith("Takeaway") else 15.0)
    fmt_cell(a_, wrap=True); fmt_cell(b_, fill=INPUT, num=EUR); fmt_cell(c_, num=EUR); fmt_cell(d_, fill=INPUT, num=EUR)
    for x in (a_, b_, c_, d_): x.border = BOX
eq.column_dimensions["E"].width = 34; eq.column_dimensions["F"].width = 14; eq.column_dimensions["G"].width = 15; eq.column_dimensions["H"].width = 13; eq.row_dimensions[3].height = 30;
eq["E9"] = "Avaliação do resultado final (G + P)"; eq["F9"] = "Valor"
for c in (eq["E9"], eq["F9"]):
    fmt_cell(c, bold=True, color=WHITE, fill=TEAL, align="center", wrap=True); c.border = BOX
for i, (t, v, n) in enumerate((("Food cost de referência da restauração: até aqui é Positivo forte", 0.35, "Food cost = custo das matérias-primas (C) ÷ receitas (D + E + F + P). Na restauração, o food cost normal ronda 28 a 35%."),
                               ("Food cost acima do anterior e até aqui é Positivo", 0.50, "Entre 35% e este valor: Positivo. Entre este valor e 100%: Positivo fraco."),
                               ("Food cost limite: acima de 100% e até aqui é Negativo próximo do custo", 1.40, "Entre 50% e 100%: Positivo fraco. Entre 100% e este valor: Negativo próximo do custo. Acima: Muito negativo.")), start=10):
    a_, b_ = eq.cell(row=i, column=5, value=t), eq.cell(row=i, column=6, value=v)
    fmt_cell(a_, wrap=True); fmt_cell(b_, fill=INPUT, num='0%'); a_.border = BOX; b_.border = BOX; b_.comment = Comment(n, "ECL")
    eq.row_dimensions[i].height = 28
eq.row_dimensions[5].height = 28

# ---------------- Atividades ----------------
AC = ["atv", "notas", "tipo", "turma", "prof", "resp_serv", "data", "i_al", "i_pf", "i_ex", "i_tk", "p_prev", "p_pres", "pag_al", "pag_pf", "pag_ex", "pag_tk", "extras", "extras_rec", "p_pag", "faltam",
      "v_prev", "recebido", "por_receber", "compart", "faturado", "fatura", "receita", "dif_p", "pag_ok"]
A_ = {k: L(i + 1) for i, k in enumerate(AC)}
def ag(expr): return expr.replace("{r}", "\x00").format(**A_).replace("\x00", "{r}")
PA, PP, PE = "'Equivalências Bar'!$F$4", "'Equivalências Bar'!$F$5", "'Equivalências Bar'!$F$6"  # preços dos almoços
CA, CP, CE = "'Equivalências Bar'!$G$4", "'Equivalências Bar'!$G$5", "'Equivalências Bar'!$G$6"  # comparticipação da escola
PK, CK = "'Equivalências Bar'!$F$7", "'Equivalências Bar'!$G$7"  # takeaway
def soma4(a, b, c, d): return "N({" + a + "}{r})*" + PA + "+N({" + b + "}{r})*" + PP + "+N({" + c + "}{r})*" + PE + "+N({" + d + "}{r})*" + PK
at = sheet("Atividades", [
    ("Atividade", 32, "in", "@", None, "Nome da aula, evento ou almoço. Não pode repetir-se: juntar a data se for preciso (ex.: Almoço Cozido 18/12)."),
    ("Notas", 30, "in", None, None, None),
    ("Tipo", 20, "in", None, None, None),
    ("Turma", 10, "in", None, None, None),
    ("Professor / Responsável (produção)", 20, "in", None, None, None),
    ("Responsável pelo serviço de restaurante", 20, "in", None, None, "Rosa Bule: confirma os valores do bloco 8 da guia (inscritos, pagamentos e refeições servidas, por tipo de pessoa). O dinheiro é recebido pela Rosário."),
    ("Data", 12, "in", DATE, None, None),
    ("Inscritos: alunos (8 €)", 9, "in", INT, None, "Preços na folha Equivalências Bar."),
    ("Inscritos: internos, convidados e familiares (12 €)", 11, "in", INT, None, "Professores, colaboradores, convidados e familiares de alunos ou de professores."),
    ("Inscritos: externos (15 €)", 9, "in", INT, None, "Pessoas externas à escola."),
    ("Inscritos: takeaway (8 €)", 9, "in", INT, None, "Refeições para levar. As caixas (0,20 € cada) vão em Outros valores recebidos."),
    ("Pessoas inscritas (total)", 9, "calc", INT, ag('=IF(COUNT({i_al}{r}:{i_tk}{r})=0,"",SUM({i_al}{r}:{i_tk}{r}))'), None),
    ("Refeições servidas", 10, "in", INT, None, "Número de refeições efetivamente servidas (bloco 8 da guia)."),
    ("Pagaram: alunos", 9, "in", INT, None, "Recebido pela Rosário, confirmado pela Rosa Bule."),
    ("Pagaram: internos, convidados e familiares", 11, "in", INT, None, "Recebido pela Rosário, confirmado pela Rosa Bule."),
    ("Pagaram: externos", 9, "in", INT, None, "Recebido pela Rosário, confirmado pela Rosa Bule."),
    ("Pagaram: takeaway", 9, "in", INT, None, "Recebido pela Rosário, confirmado pela Rosa Bule."),
    ("Outros valores: total (€)", 11, "in", EUR, None, "Caixas de takeaway (0,20 € cada), sobremesas extra, etc. Total, incluindo o que ainda não foi pago."),
    ("Outros valores: já recebidos (€)", 11, "in", EUR, None, "Parte dos outros valores que já foi paga."),
    ("Pessoas que pagaram (total)", 9, "calc", INT, ag('=IF(COUNT({pag_al}{r}:{pag_tk}{r})=0,"",SUM({pag_al}{r}:{pag_tk}{r}))'), None),
    ("Pessoas que faltam pagar", 9, "calc", INT, ag('=IF(OR({atv}{r}="",{p_prev}{r}=""),"",MAX(0,{p_prev}{r}-N({p_pag}{r})))'), "Inscritas - pagaram."),
    ("Valor previsto (inscritos) (€)", 11, "calc", EUR, ag('=IF({p_prev}{r}="","",' + soma4("i_al", "i_pf", "i_ex", "i_tk") + '+N({extras}{r}))'), "Inscritos de cada tipo × preço, mais outros valores. É o valor com os pagamentos todos efetuados."),
    ("Valor recebido (€)", 11, "calc", EUR, ag('=IF({p_pag}{r}="","",' + soma4("pag_al", "pag_pf", "pag_ex", "pag_tk") + '+N({extras_rec}{r}))'), "Pagaram de cada tipo × preço, mais outros valores já recebidos."),
    ("Valor por receber (€)", 11, "calc", EUR, ag('=IF({v_prev}{r}="","",MAX(0,{v_prev}{r}-N({recebido}{r})))'), "Valor previsto - valor recebido."),
    ("Margem oferecida pela escola (€)", 12, "calc", EUR, ag('=IF({p_prev}{r}="","",N({i_al}{r})*' + CA + '+N({i_pf}{r})*' + CP + '+N({i_ex}{r})*' + CE + '+N({i_tk}{r})*' + CK + ')'), "Margem que a escola oferece: diferença entre o preço de referência (15 €) e o preço pago. Alunos 7 €, professores e familiares 3 €, takeaway 3 € (referência 11 €, sem bebidas). Folha Equivalências Bar."),
    ("Valor faturado (€)", 11, "in", EUR, None, "Coffee breaks e serviços por orçamento: valor da fatura. Nestes casos não se contam pessoas."),
    ("N.º fatura / orçamento", 13, "in", "@", None, None),
    ("Receita do serviço, com os pagamentos todos efetuados (€)", 12, "calc", EUR, ag('=IF({atv}{r}="","",IF({faturado}{r}<>"",{faturado}{r},N({v_prev}{r})))'), "Valor faturado, ou valor dos almoços considerando que todos pagam (recebido + por receber)."),
    ("Diferença (servidas - inscritas)", 12, "calc", INT, ag('=IF(OR({p_prev}{r}="",{p_pres}{r}=""),"",{p_pres}{r}-{p_prev}{r})'), "Quando se servem menos refeições do que as previstas, há mais excedentes de produção para aproveitar."),
    ("Valores confirmados (Rosa Bule)", 13, "in", None, None, None),
])
dv_list(at, '"Aula prática,Aula prática para o bar,Almoço pedagógico,Jantar,Coffee break,Evento,Outro"', A_["tipo"])
dv_list(at, '"Sim,Não"', A_["pag_ok"])
import datetime
ex_at = [
    dict(atv="Almoço Cozido à Portuguesa (exemplo)", notas="Almoço pedagógico: buffet de cozido à portuguesa. Reservas para 25; 2 não compareceram (Ana Chainho); 6 em takeaway", tipo="Almoço pedagógico", turma="3.º ACP", prof="Rosa Almeida", resp_serv="Rosa Bule", data=datetime.date(2026, 12, 4), i_al=3, i_pf=14, i_ex=0, i_tk=6, p_pres=23, pag_al=3, pag_pf=8, pag_ex=0, pag_tk=5, extras=5.60, extras_rec=5.20, pag_ok="Sim"),
    dict(atv="Pastelaria para o bar (exemplo)", notas="Aula prática com produção para o bar", tipo="Aula prática para o bar", turma="2.º ACP", prof="Mateus Freire", data=datetime.date(2026, 12, 9)),
    dict(atv="Jantar de Gala (exemplo)", notas="Jantar de Gala", tipo="Jantar", turma="2.º ACP", prof="Mateus Freire", data=datetime.date(2026, 12, 20), i_pf=10, i_ex=30),
    dict(atv="Coffee Break (exemplo)", notas="Coffee break para uma entidade externa", tipo="Coffee break", turma="2.º ACP", prof="Mateus Freire", data=datetime.date(2026, 12, 15), faturado=180.00, fatura="FT 2026/315", pag_ok="Não"),
]
for i, d in enumerate(ex_at, start=2):
    for k, v in d.items():
        at.cell(row=i, column=AC.index(k) + 1, value=v)

# ---------------- Produtos ----------------
pr = sheet("Produtos", [
    ("Produto", 26, "in", None, None, "Nome único: é o que aparece nas listas das outras folhas."),
    ("Família", 14, "in", None, None, None),
    ("Embalagem (unidade de compra)", 20, "in", None, None, "Ex.: Saco 25 kg, Caixa 180 un, Pacote 1 L"),
    ("Conteúdo da embalagem", 12, "in", QTY, None, "Quantidade dentro de uma embalagem, na unidade de utilização."),
    ("Unidade de utilização", 11, "in", None, None, "kg, L ou un"),
    ("Preço da embalagem (€)", 13, "in", EUR, None, "Último preço pago, sem IVA."),
    ("Custo por unidade de utilização (€)", 15, "calc", EUR4, '=IF(OR(D{r}="",F{r}="",D{r}=0),"",F{r}/D{r})', None),
    ("Fornecedor habitual", 20, "in", None, None, None),
])
dv_list(pr, '"kg,L,un"', "E")
dv_list(pr, '"Secos,Lacticínios,Ovos,Carnes,Peixes,Frutas e legumes,Congelados,Bebidas,Embalagens,Outros"', "B")
prods = [("Farinha T55", "Secos", "Saco 25 kg", 25, "kg", 21.25, "Fornecedor A"),
         ("Açúcar branco", "Secos", "Saco 1 kg", 1, "kg", 1.05, "Fornecedor A"),
         ("Ovos M", "Ovos", "Caixa 180 un", 180, "un", 32.40, "Fornecedor B"),
         ("Manteiga sem sal", "Lacticínios", "Bloco 1 kg", 1, "kg", 9.80, "Fornecedor B"),
         ("Natas 35%", "Lacticínios", "Pacote 1 L", 1, "L", 3.90, "Fornecedor B"),
         ("Leite meio-gordo", "Lacticínios", "Pacote 1 L", 1, "L", 0.85, "Fornecedor B"),
         ("Chocolate 70%", "Secos", "Saco 2,5 kg", 2.5, "kg", 37.50, "Fornecedor A"),
         ("Aba da costela de vaca c/ osso", "Carnes", "Ao kg", 1, "kg", 8.5, "Talho"),
         ("Frango do campo inteiro", "Carnes", "Ao kg", 1, "kg", 4.49, "Talho"),
         ("Cachaço de porco", "Carnes", "Ao kg", 1, "kg", 5.29, "Talho"),
         ("Entremeada / barriga", "Carnes", "Ao kg", 1, "kg", 6.99, "Talho"),
         ("Toucinho fumado", "Carnes", "Ao kg", 1, "kg", 10.95, "Talho"),
         ("Chispe", "Carnes", "Ao kg", 1, "kg", 2.99, "Talho"),
         ("Orelha de porco", "Carnes", "Ao kg", 1, "kg", 4.39, "Talho"),
         ("Rabo de porco", "Carnes", "Ao kg", 1, "kg", 4.09, "Talho"),
         ("Pernil fumado", "Carnes", "Ao kg", 1, "kg", 9.29, "Talho"),
         ("Bacon fumado (peça)", "Carnes", "Ao kg", 1, "kg", 10.95, "Talho"),
         ("Chouriço de carne", "Carnes", "Ao kg", 1, "kg", 12.68, "Talho"),
         ("Chouriço de sangue", "Carnes", "Ao kg", 1, "kg", 13.27, "Talho"),
         ("Morcela de sangue", "Carnes", "Ao kg", 1, "kg", 8.76, "Talho"),
         ("Morcela de arroz", "Carnes", "Ao kg", 1, "kg", 9.52, "Talho"),
         ("Farinheira", "Carnes", "Ao kg", 1, "kg", 10.56, "Talho"),
         ("Couve portuguesa", "Frutas e legumes", "Ao kg", 1, "kg", 2.49, "Frutaria"),
         ("Couve lombarda", "Frutas e legumes", "Ao kg", 1, "kg", 1.69, "Frutaria"),
         ("Cenoura", "Frutas e legumes", "Ao kg", 1, "kg", 1.09, "Frutaria"),
         ("Nabo", "Frutas e legumes", "Ao kg", 1, "kg", 2.99, "Frutaria"),
         ("Batata-doce", "Frutas e legumes", "Ao kg", 1, "kg", 2.49, "Frutaria"),
         ("Batata Kennebec", "Frutas e legumes", "Ao kg", 1, "kg", 1.66, "Frutaria"),
         ("Hortelã", "Frutas e legumes", "Ao kg", 1, "kg", 19.9, "Frutaria"),
         ("Coentros", "Frutas e legumes", "Ao kg", 1, "kg", 19.9, "Frutaria"),
         ("Cebola", "Frutas e legumes", "Ao kg", 1, "kg", 1.86, "Frutaria"),
         ("Alho seco", "Frutas e legumes", "Ao kg", 1, "kg", 5.98, "Frutaria"),
         ("Pera rocha pequena", "Frutas e legumes", "Ao kg", 1, "kg", 2.49, "Frutaria"),
         ("Laranja", "Frutas e legumes", "Ao kg", 1, "kg", 1.49, "Frutaria"),
         ("Grão-de-bico seco", "Secos", "Pacote 1 kg", 1, "kg", 1.79, "Mercearia"),
         ("Feijão catarino seco", "Secos", "Pacote 1 kg", 1, "kg", 2.3, "Mercearia"),
         ("Arroz carolino", "Secos", "Pacote 1 kg", 1, "kg", 1.15, "Mercearia"),
         ("Azeite", "Secos", "Garrafa 1 L", 1, "L", 6.25, "Mercearia"),
         ("Vinho tinto", "Bebidas", "Garrafa 0,75 L", 0.75, "L", 0.9, "Mercearia"),
         ("Leite gordo", "Lacticínios", "Pacote 1 L", 1, "L", 1.08, "Mercearia"),
         ("Ovos", "Ovos", "Embalagem 6 un", 6, "un", 1.62, "Mercearia"),
         ("Açúcar branco (pacote)", "Secos", "Pacote 1 kg", 1, "kg", 0.89, "Mercearia"),
         ("Farinha T55 (pacote)", "Secos", "Pacote 1 kg", 1, "kg", 0.99, "Mercearia"),
         ("Batata", "Frutas e legumes", "Saco 25 kg", 25, "kg", 15.00, "Frutaria"),
         ("Alho", "Frutas e legumes", "Ao kg", 1, "kg", 4.20, "Frutaria"),
         ("Feijão encarnado cozido", "Secos", "Frasco 2,5 kg", 2.5, "kg", 4.50, "Fornecedor A")]
for i, p in enumerate(prods, start=2):
    put(pr, i, [p[0], p[1], p[2], p[3], p[4], p[5], None, p[6]])
pr["F1"].comment = Comment("Último preço pago, sem IVA. Os valores iniciais são ilustrativos: substituir pelos da última fatura.", "ECL")

LP = "Produtos!$A$2:$A$501"
def lk(col, key):  # lookup no catálogo
    return f'IF({key}{{r}}="","",IFERROR(INDEX(Produtos!${col}$2:${col}$501,MATCH({key}{{r}},{LP},0)),""))'

# ---------------- Requisições ----------------
rq = sheet("Requisições", [
    ("N.º requisição", 11, "in", "@", None, "Número da requisição interna (papel ou digital)."),
    ("Data", 11, "in", DATE, None, None),
    ("Atividade", 26, "in", None, None, "Escolher da lista (folha Atividades)."),
    ("Professor", 20, "calc", None, '=IF(C{r}="","",IFERROR(INDEX(Atividades!$E$2:$E$501,MATCH(C{r},Atividades!$A$2:$A$501,0)),""))', None),
    ("Produto", 24, "in", None, None, "Escolher da lista (folha Produtos)."),
    ("Unidade", 8, "calc", None, "=" + lk("E", "E"), None),
    ("Qtd pedida", 10, "in", QTY, None, "Na unidade de utilização (kg, L, un)."),
    ("Embalagem", 16, "calc", None, "=" + lk("C", "E"), None),
    ("Embalagens necessárias", 11, "calc", INT, '=IF(OR(G{r}="",E{r}=""),"",IFERROR(ROUNDUP(G{r}/INDEX(Produtos!$D$2:$D$501,MATCH(E{r},' + LP + ',0)),0),""))', "Arredondado para cima. O remanescente da última embalagem fica no economato."),
    ("Custo unitário previsto (€)", 12, "calc", EUR4, "=" + lk("G", "E"), "Pelo último preço do catálogo."),
    ("Custo estimado (€)", 12, "calc", EUR, '=IF(OR(G{r}="",J{r}=""),"",G{r}*J{r})', None),
    ("N.º encomenda", 11, "in", "@", None, "Preenchido pelas compras: em que encomenda ao fornecedor entrou esta linha."),
    ("Qtd recebida na encomenda", 11, "calc", QTY, '=IF(OR(L{r}="",E{r}=""),"",SUMIFS(Receção!$I:$I,Receção!$D:$D,L{r},Receção!$E:$E,E{r}))', "Total recebido deste produto nesta encomenda (folha Receção)."),
    ("Total pedido na encomenda", 11, "calc", QTY, '=IF(OR(L{r}="",E{r}=""),"",SUMIFS($G:$G,$L:$L,L{r},$E:$E,E{r}))', "Soma de todas as requisições deste produto nesta encomenda."),
    ("Estado da receção", 17, "calc", None, '=IF(E{r}="","",IF(L{r}="","Por encomendar",IF(M{r}=0,"Não recebido",IF(M{r}<N{r},"Recebido parcial",IF(M{r}>N{r},"Recebido com excesso","Recebido")))))', None),
    ("Qtd atribuída", 10, "calc", QTY, '=IF(OR(M{r}="",N{r}="",N{r}=0),"",G{r}*MIN(1,M{r}/N{r}))', "Se a entrega foi parcial, o recebido é repartido pelas requisições na proporção do pedido."),
    ("Custo unitário real (€)", 12, "calc", EUR4, '=IF(OR(M{r}="",M{r}=0),"",SUMIFS(Receção!$J:$J,Receção!$D:$D,L{r},Receção!$E:$E,E{r})/M{r})', "Valor faturado ÷ quantidade recebida."),
    ("Custo real (€)", 12, "calc", EUR, '=IF(OR(P{r}="",Q{r}=""),K{r},P{r}*Q{r})', "Sem registo de receção, considera-se que chegou exatamente o que foi requisitado: custo real = custo estimado."),
    ("Diferença real - estimado (€)", 12, "calc", EUR, '=IF(OR(R{r}="",K{r}=""),"",R{r}-K{r})', None),
])
dv_list(rq, "Atividades!$A$2:$A$501", "C"); dv_list(rq, LP, "E")
COZ = "Almoço Cozido à Portuguesa (exemplo)"; DRQ = datetime.date(2026, 11, 27)
ex_rq = [("EX-R001", DRQ, COZ, p, q, "EX-E05") for p, q in (
            ("Aba da costela de vaca c/ osso", 2),
            ("Frango do campo inteiro", 2.4),
            ("Cachaço de porco", 1.2),
            ("Entremeada / barriga", 1.2),
            ("Toucinho fumado", 0.4),
            ("Chispe", 1.6),
            ("Orelha de porco", 1),
            ("Rabo de porco", 1),
            ("Pernil fumado", 1.2),
            ("Bacon fumado (peça)", 0.6),
            ("Chouriço de carne", 0.6),
            ("Chouriço de sangue", 0.5),
            ("Morcela de sangue", 0.5),
            ("Morcela de arroz", 0.5),
            ("Farinheira", 1),
            ("Couve portuguesa", 2),
            ("Couve lombarda", 2),
            ("Cenoura", 1),
            ("Nabo", 1),
            ("Batata-doce", 1),
            ("Batata Kennebec", 2),
            ("Hortelã", 0.02),
            ("Coentros", 0.02),
            ("Cebola", 0.5),
            ("Alho seco", 0.1),
            ("Pera rocha pequena", 1.2),
            ("Laranja", 0.3),
            ("Grão-de-bico seco", 0.5),
            ("Feijão catarino seco", 0.5),
            ("Arroz carolino", 1.25),
            ("Azeite", 0.3),
            ("Vinho tinto", 0.75),
            ("Leite gordo", 0.5),
            ("Ovos", 17),
            ("Açúcar branco (pacote)", 0.6),
            ("Farinha T55 (pacote)", 0.12))] + [
         ("EX-R002", datetime.date(2026, 12, 4), "Pastelaria para o bar (exemplo)", "Farinha T55", 6, "EX-E01"),
         ("EX-R002", datetime.date(2026, 12, 4), "Pastelaria para o bar (exemplo)", "Chocolate 70%", 2, "EX-E01"),
         ("EX-R002", datetime.date(2026, 12, 4), "Pastelaria para o bar (exemplo)", "Natas 35%", 2, "EX-E01")]
for i, (n, d, a, p, q, e) in enumerate(ex_rq, start=2):
    rq.cell(row=i, column=1, value=n); rq.cell(row=i, column=2, value=d); rq.cell(row=i, column=3, value=a)
    rq.cell(row=i, column=5, value=p); rq.cell(row=i, column=7, value=q); rq.cell(row=i, column=12, value=e)

# ---------------- Receção ----------------
rc = sheet("Receção", [
    ("Data", 11, "in", DATE, None, None),
    ("Fornecedor", 16, "in", None, None, None),
    ("N.º guia / fatura", 13, "in", "@", None, None),
    ("N.º encomenda", 11, "in", "@", None, "O mesmo número usado nas Requisições."),
    ("Produto", 24, "in", None, None, "Escolher da lista (folha Produtos)."),
    ("Embalagens recebidas", 11, "in", QTY, None, None),
    ("Conteúdo da embalagem", 10, "calc", QTY, "=" + lk("D", "E"), None),
    ("Unidade", 8, "calc", None, "=" + lk("E", "E"), None),
    ("Qtd recebida", 10, "calc", QTY, '=IF(OR(F{r}="",G{r}=""),"",F{r}*G{r})', "Embalagens × conteúdo."),
    ("Valor faturado s/ IVA (€)", 12, "in", EUR, None, "Valor da linha na fatura."),
    ("Preço real por embalagem (€)", 12, "calc", EUR, '=IF(OR(J{r}="",F{r}="",F{r}=0),"",J{r}/F{r})', None),
    ("Preço de catálogo por embalagem (€)", 12, "calc", EUR, "=" + lk("F", "E"), None),
    ("Variação de preço", 10, "calc", PCT, '=IF(OR(K{r}="",L{r}="",L{r}=0),"",K{r}/L{r}-1)', "A laranja quando o preço sobe mais de 5% face ao catálogo."),
    ("Qtd requisitada", 10, "calc", QTY, '=IF(OR(D{r}="",E{r}=""),"",SUMIFS(Requisições!$G:$G,Requisições!$L:$L,D{r},Requisições!$E:$E,E{r}))', "Soma das requisições deste produto nesta encomenda."),
    ("Diferença recebido - requisitado", 11, "calc", QTY, '=IF(OR(I{r}="",N{r}=""),"",I{r}-N{r})', None),
    ("Situação", 19, "calc", None, '=IF(OR(I{r}="",N{r}=""),"",IF(N{r}=0,"Não requisitado",IF(O{r}=0,"Conforme",IF(O{r}<0,"Falta","Excesso p/ economato"))))', None),
    ("Valor do excesso p/ economato (€)", 12, "calc", EUR, '=IF(OR(O{r}="",I{r}="",I{r}=0),"",IF(O{r}>0,O{r}*J{r}/I{r},0))', "Fica em stock e não é imputado à atividade."),
    ("Estado da mercadoria", 13, "in", None, None, None),
    ("Recebido por", 16, "in", None, None, "Receção das matérias-primas: Raquel Ratado. As faturas são arquivadas pela Florinda."),
    ("Observações", 28, "in", None, None, None),
])
dv_list(rc, LP, "E"); dv_list(rc, '"Conforme,Não conforme"', "R")
DRC = datetime.date(2026, 12, 2)
ex_rc = [(DRC, "Talho", "FT A/1203", "EX-E05", "Aba da costela de vaca c/ osso", 2, 17.80),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Frango do campo inteiro", 2.4, 10.78),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Cachaço de porco", 1.2, 6.35),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Entremeada / barriga", 1.2, 8.39),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Toucinho fumado", 0.4, 4.38),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Chispe", 1.6, 4.78),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Orelha de porco", 1, 4.39),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Rabo de porco", 1, 4.09),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Pernil fumado", 1.2, 11.15),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Bacon fumado (peça)", 0.6, 6.57),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Chouriço de carne", 0.6, 7.74),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Chouriço de sangue", 0.5, 6.63),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Morcela de sangue", 0.5, 4.38),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Morcela de arroz", 0.5, 4.76),
         (DRC, "Talho", "FT A/1203", "EX-E05", "Farinheira", 1, 10.56),
         (datetime.date(2026, 12, 3), "Frutaria", "FT 456", "EX-E05", "Couve portuguesa", 2, 5.50),
         (datetime.date(2026, 12, 3), "Frutaria", "FT 456", "EX-E05", "Couve lombarda", 2, 3.38),
         (datetime.date(2026, 12, 3), "Frutaria", "FT 456", "EX-E05", "Cenoura", 1, 1.09),
         (datetime.date(2026, 12, 3), "Frutaria", "FT 456", "EX-E05", "Nabo", 1, 2.49),
         (datetime.date(2026, 12, 3), "Frutaria", "FT 456", "EX-E05", "Batata-doce", 1, 2.49),
         (datetime.date(2026, 12, 3), "Frutaria", "FT 456", "EX-E05", "Batata Kennebec", 2, 3.18),
         (datetime.date(2026, 12, 3), "Frutaria", "FT 456", "EX-E05", "Hortelã", 0.02, 0.40),
         (datetime.date(2026, 12, 3), "Frutaria", "FT 456", "EX-E05", "Coentros", 0.02, 0.40),
         (datetime.date(2026, 12, 3), "Frutaria", "FT 456", "EX-E05", "Cebola", 0.5, 0.93),
         (datetime.date(2026, 12, 3), "Frutaria", "FT 456", "EX-E05", "Alho seco", 0.1, 0.60),
         (datetime.date(2026, 12, 3), "Frutaria", "FT 456", "EX-E05", "Pera rocha pequena", 1.2, 2.99),
         (datetime.date(2026, 12, 3), "Frutaria", "FT 456", "EX-E05", "Laranja", 0.3, 0.45),
         (DRC, "Mercearia", "FT 789", "EX-E05", "Grão-de-bico seco", 1, 1.79),
         (DRC, "Mercearia", "FT 789", "EX-E05", "Feijão catarino seco", 1, 2.30),
         (DRC, "Mercearia", "FT 789", "EX-E05", "Arroz carolino", 2, 2.30),
         (DRC, "Mercearia", "FT 789", "EX-E05", "Azeite", 1, 6.25),
         (DRC, "Mercearia", "FT 789", "EX-E05", "Vinho tinto", 1, 0.90),
         (DRC, "Mercearia", "FT 789", "EX-E05", "Leite gordo", 1, 1.08),
         (DRC, "Mercearia", "FT 789", "EX-E05", "Ovos", 3, 4.86),
         (DRC, "Mercearia", "FT 789", "EX-E05", "Açúcar branco (pacote)", 1, 0.89),
         (DRC, "Mercearia", "FT 789", "EX-E05", "Farinha T55 (pacote)", 1, 0.99),
         (datetime.date(2026, 12, 5), "Fornecedor B", "FT 457", "EX-E01", "Natas 35%", 2, 7.80),
         (datetime.date(2026, 12, 5), "Fornecedor A", "FT 789", "EX-E01", "Farinha T55", 1, 22.00),
         (datetime.date(2026, 12, 5), "Fornecedor A", "FT 789", "EX-E01", "Chocolate 70%", 1, 37.50)]
for i, (d, f, g, e, p, emb, v) in enumerate(ex_rc, start=2):
    for col, val in ((1, d), (2, f), (3, g), (4, e), (5, p), (6, emb), (10, v), (18, "Conforme"), (19, "Exemplo")):
        rc.cell(row=i, column=col, value=val)

# ---------------- Guia - Complementares (matérias-primas de apoio da guia) ----------------
GA = "'Guia Transferência'!$A$2:$A$501"
ca = sheet("Guia - Complementares", [
    ("N.º guia", 10, "in", "@", None, "O mesmo número da Guia de Transferência Interna. Data, atividade e turma vêm da guia."),
    ("Data", 11, "calc", DATE, '=IF(A{r}="","",IFERROR(INDEX(\'Guia Transferência\'!$B$2:$B$501,MATCH(A{r},' + GA + ',0)),""))', None),
    ("Atividade", 26, "calc", None, '=IF(A{r}="","",IFERROR(INDEX(\'Guia Transferência\'!$C$2:$C$501,MATCH(A{r},' + GA + ',0)),""))', None),
    ("Turma", 9, "calc", None, '=IF(C{r}="","",IFERROR(INDEX(Atividades!$D$2:$D$501,MATCH(C{r},Atividades!$A$2:$A$501,0)),""))', None),
    ("Preparação", 26, "in", None, None, "Para que preparação da guia foi usada (ex.: Bolo de chocolate)."),
    ("Matéria-prima complementar", 24, "in", None, None, "Só se aplicável: matérias-primas não incluídas na requisição, utilizadas na regeneração, transformação ou finalização das preparações aproveitadas (economato, arca, bar ou compra específica)."),
    ("Unidade", 8, "calc", None, "=" + lk("E", "F"), None),
    ("Qtd utilizada", 10, "in", QTY, None, None),
    ("Preço pago (€ por unidade)", 11, "in", EUR4, None, "Só para compras feitas de propósito ou produtos fora do catálogo. Se ficar vazio, conta o preço do catálogo."),
    ("Custo unitário (€)", 11, "calc", EUR4, '=IF(I{r}<>"",I{r},' + lk("G", "F") + ')', "Preço pago ou, se vazio, último preço do catálogo."),
    ("Custo previsto (€)", 11, "calc", EUR, '=IF(OR(H{r}="",J{r}=""),"",H{r}*J{r})', None),
    ("Origem", 20, "in", None, None, "Cozinha (economato ou arca), bar ou compra."),
])
dv_list(ca, GA, "A"); dv_list(ca, LP, "F"); dv_list(ca, '"Cozinha - Economato,Cozinha - Arca,Bar,Compra"', "L")
ex_ca = [("EX-G01", "Bolo de chocolate", "Ovos M", 24, None, "Cozinha - Economato"), ("EX-G01", "Bolo de chocolate", "Manteiga sem sal", 1, None, "Cozinha - Arca"), ("EX-G01", "Bolo de chocolate", "Açúcar branco", 1.5, None, "Cozinha - Economato"), ("EX-G01", "Bolo de chocolate", "Leite meio-gordo", 1, None, "Bar"), ("EX-G01", "Queques de laranja", "Laranjas", 1, 1.50, "Compra"),
         ("EX-G02", "Sopa de cozido", "Batata", 2, 0.99, "Compra"), ("EX-G02", "Sopa de cozido", "Cebola", 1, 1.29, "Compra"), ("EX-G02", "Sopa de cozido", "Alho", 0.25, 4.20, "Compra")]
for i, (gn, prep_, p_, q, pp, orig_) in enumerate(ex_ca, start=2):
    for col, val in ((1, gn), (5, prep_), (6, p_), (8, q), (9, pp), (12, orig_)):
        ca.cell(row=i, column=col, value=val)

# ---------------- Guia Transferência ----------------
LE = "'Equivalências Bar'!$A$2:$A$21"
# colunas da guia, por nome, para as fórmulas ficarem legíveis
GC = ["num", "data", "orig", "dest", "dest_cod", "oferta_para", "prep", "forma", "estado", "conserv", "data_cons", "equiv", "peso", "cap", "doses", "custo_prep",
      "custo_dose", "preco_tab", "prev", "ate", "aut", "rec_por", "receb", "dif_rec", "vend", "preco_prat", "pessoal",
      "rejeit", "motivo", "justif", "realiz", "dif_real", "dif_preco", "aprov", "cedido", "oferta_valor", "oferta_custo", "fecho", "entregue", "dif_entregue", "pag_ok"]
G = {k: L(i + 1) for i, k in enumerate(GC)}
def g(expr):  # substitui {nome} pela letra da coluna e {r} pela linha
    return expr.replace("{r}", "\x00").format(**G).replace("\x00", "{r}")
EV = '{dest}{r}="Outro evento"'
NB = 'OR({dest}{r}="Outro evento",{dest}{r}="Oferta")'  # não é venda no bar
gt = sheet("Guia Transferência", [
    ("N.º guia", 9, "in", "@", None, "O mesmo número da guia em papel assinada."),
    ("Data", 11, "in", DATE, None, None),
    ("Atividade de origem", 26, "in", None, None, "Aula, evento ou almoço de onde sai o produto."),
    ("Destino", 13, "in", None, None, "Bar, Outro evento ou Oferta."),
    ("Evento de destino", 26, "in", None, None, "Só quando o destino é outro evento."),
    ("Oferta: para quem", 22, "in", None, None, "Só quando o destino é oferta (ex.: Festival das Sopas)."),
    ("Preparação", 24, "in", None, None, None),
    ("Forma de consumo", 20, "in", None, None, "Como vai ser servido. Ex.: prato quente reaquecido, fatia, taça individual."),
    ("Estado do produto", 13, "in", None, None, "Fresco ou confecionado."),
    ("Método de conservação", 16, "in", None, None, "Refrigerado (0 a 5 °C), congelado (-18 °C ou menos) ou temperatura ambiente. Produtos expostos em buffet ou serviço de sala não se aproveitam."),
    ("Data de confeção / congelação", 11, "in", DATE, None, "Desde quando está neste método de conservação."),
    ("Equivalência", 16, "in", None, None, "Escolher da lista (folha Equivalências Bar)."),
    ("Peso total (kg)", 9, "in", QTY, None, None),
    ("Capitação (g por dose)", 10, "in", INT, None, None),
    ("Doses previstas", 9, "calc", INT, g('=IF(OR({peso}{r}="",{cap}{r}="",{cap}{r}=0),"",ROUNDDOWN({peso}{r}*1000/{cap}{r},0))'), "Peso total ÷ capitação, arredondado para baixo."),
    ("Custo da preparação (€)", 11, "in", EUR, None, "Da ficha técnica. Necessário quando o destino é outro evento, para passar o custo."),
    ("Custo por dose (€)", 10, "calc", EUR, g('=IF(OR({custo_prep}{r}="",{doses}{r}="",{doses}{r}=0),"",{custo_prep}{r}/{doses}{r})'), None),
    ("Preço tabela (€ por dose)", 10, "calc", EUR, g("=IF({equiv}{r}=\"\",\"\",IFERROR(INDEX('Equivalências Bar'!$B$2:$B$21,MATCH({equiv}{r}," + LE + ",0)),\"\"))"), "Vem da tabela de equivalências."),
    ("Valor previsto de venda (€)", 11, "calc", EUR, g('=IF(OR({doses}{r}="",{preco_tab}{r}="",' + NB + '),"",{doses}{r}*{preco_tab}{r})'), "Só para o bar."),
    ("Consumir até", 11, "in", DATE, None, None),
    ("Autorizado por (cozinha)", 16, "in", None, None, None),
    ("Recebido por (bar ou evento)", 16, "in", None, None, None),
    ("Doses recebidas", 9, "in", INT, None, "Fecho: quem recebe conta as doses que chegaram de facto."),
    ("Diferença recebidas - previstas", 10, "calc", INT, g('=IF(OR({receb}{r}="",{doses}{r}=""),"",{receb}{r}-{doses}{r})'), "A vermelho quando chegaram doses diferentes das previstas."),
    ("Doses vendidas / usadas", 9, "in", INT, None, "Bar: doses vendidas. Outro evento: doses usadas."),
    ("Preço praticado (€ por dose)", 10, "in", EUR, None, "Só bar. Se ficar vazio, conta o preço da tabela."),
    ("Doses consumidas pelo pessoal", 10, "in", INT, None, None),
    ("Doses rejeitadas", 9, "in", INT, None, None),
    ("Motivo da rejeição", 18, "in", None, None, None),
    ("Doses por justificar", 10, "calc", INT, g('=IF(OR({vend}{r}="",{doses}{r}=""),"",IF({receb}{r}="",{doses}{r},{receb}{r})-{vend}{r}-N({pessoal}{r})-N({rejeit}{r}))'), "Doses recebidas que não aparecem como vendidas/usadas, consumidas ou rejeitadas."),
    ("Valor realizado no bar (€)", 11, "calc", EUR, g('=IF(OR({vend}{r}="",{preco_tab}{r}="",' + NB + '),"",{vend}{r}*IF({preco_prat}{r}="",{preco_tab}{r},{preco_prat}{r}))'), "Doses vendidas × preço praticado."),
    ("Diferença realizado - previsto (€)", 11, "calc", EUR, g('=IF(OR({realiz}{r}="",{prev}{r}=""),"",{realiz}{r}-{prev}{r})'), None),
    ("Diferença de preço (€ por dose)", 10, "calc", EUR, g('=IF(OR({preco_prat}{r}="",{preco_tab}{r}=""),"",{preco_prat}{r}-{preco_tab}{r})'), "Preço praticado - preço da tabela."),
    ("Aproveitamento", 10, "calc", PCT, g('=IF(OR({vend}{r}="",{doses}{r}="",{doses}{r}=0),"",({vend}{r}+N({pessoal}{r}))/IF({receb}{r}="",{doses}{r},{receb}{r}))'), "(Vendidas/usadas + pessoal) ÷ doses recebidas."),
    ("Valor passado a outro evento (€, ao custo)", 12, "calc", EUR, g('=IF(OR(NOT(' + EV + '),{vend}{r}="",{custo_dose}{r}=""),"",{vend}{r}*{custo_dose}{r})'), "Doses usadas × custo por dose. Sai do custo da origem e entra no custo do evento de destino."),
    ("Valor da oferta (€, ao preço de tabela)", 12, "calc", EUR, g('=IF(OR({dest}{r}<>"Oferta",{preco_tab}{r}=""),"",IF({vend}{r}="",{doses}{r},{vend}{r})*{preco_tab}{r})'), "Doses oferecidas × preço da tabela: quanto valeria se fosse vendido."),
    ("Custo da oferta (€)", 11, "calc", EUR, g('=IF(OR({dest}{r}<>"Oferta",{custo_dose}{r}=""),"",IF({vend}{r}="",{doses}{r},{vend}{r})*{custo_dose}{r})'), "Doses oferecidas × custo por dose. Fica a cargo da atividade de origem."),
    ("Fecho confirmado", 11, "in", None, None, "Sim quando quem recebeu assinou o fecho da guia em papel."),
    ("Receita entregue pelo bar (€)", 11, "in", EUR, None, "Só a receita dos produtos desta guia (produção para o bar e aproveitamentos). Confirmada pela Florinda, responsável pela gestão desta receita."),
    ("Diferença entregue - realizado (€)", 11, "calc", EUR, g('=IF(OR({entregue}{r}="",{realiz}{r}=""),"",{entregue}{r}-{realiz}{r})'), None),
    ("Receita confirmada (Florinda)", 12, "in", None, None, None),
])
dv_list(gt, "Atividades!$A$2:$A$501", G["orig"]); dv_list(gt, '"Bar,Outro evento,Oferta"', G["dest"])
dv_list(gt, "Atividades!$A$2:$A$501", G["dest_cod"]); dv_list(gt, '"Fresco,Confecionado"', G["estado"]); dv_list(gt, '"Refrigerado (0 a 5 °C),Congelado (-18 °C),Temperatura ambiente"', G["conserv"])
dv_list(gt, LE, G["equiv"]); dv_list(gt, '"Sim,Não"', G["fecho"]); dv_list(gt, '"Sim,Não"', G["pag_ok"])
dv_list(gt, '"Fim do prazo,Aspeto / qualidade,Quebra,Outro"', G["motivo"])
ex_gt = [
    dict(num="EX-G01", data=datetime.date(2026, 12, 9), orig="Pastelaria para o bar (exemplo)", dest="Bar", prep="Bolo de chocolate", forma="Fatia", estado="Confecionado", conserv="Temperatura ambiente", data_cons=datetime.date(2026, 12, 9), equiv="Bolo / Fatia", peso=2.4, cap=120, custo_prep=14.20, ate=datetime.date(2026, 12, 11), aut="Mateus Freire", rec_por="Cecília", receb=20, vend=17, preco_prat=1.20, pessoal=2, rejeit=1, motivo="Aspeto / qualidade", fecho="Sim", entregue=20.40, pag_ok="Sim"),
    dict(num="EX-G01", data=datetime.date(2026, 12, 9), orig="Pastelaria para o bar (exemplo)", dest="Bar", prep="Queques de laranja", forma="Unidade", estado="Confecionado", conserv="Temperatura ambiente", data_cons=datetime.date(2026, 12, 9), equiv="Bolo / Fatia", peso=1.5, cap=60, ate=datetime.date(2026, 12, 11), aut="Mateus Freire", rec_por="Cecília", receb=25, vend=25, preco_prat=1.00, pessoal=0, rejeit=0, fecho="Sim", entregue=25.00, pag_ok="Sim"),
    dict(num="EX-G02", data=datetime.date(2026, 12, 10), orig="Almoço Cozido à Portuguesa (exemplo)", dest="Bar", prep="Sopa de cozido", forma="Taça de sopa (regenerada)", estado="Confecionado", conserv="Congelado (-18 °C)", data_cons=datetime.date(2026, 12, 4), equiv="Sopa", peso=9, cap=300, ate=datetime.date(2026, 12, 11), aut="Rosa Almeida", rec_por="Cecília", receb=30, vend=24, preco_prat=1.40, pessoal=3, rejeit=3, motivo="Fim do prazo", fecho="Sim", entregue=33.60, pag_ok="Sim"),
    dict(num="EX-G03", data=datetime.date(2026, 12, 15), orig="Coffee Break (exemplo)", dest="Outro evento", dest_cod="Jantar de Gala (exemplo)", prep="Mini quiches", forma="Canapé no welcome drink", estado="Confecionado", conserv="Congelado (-18 °C)", data_cons=datetime.date(2026, 12, 15), equiv="Snack", peso=1.5, cap=30, custo_prep=9.00, ate=datetime.date(2026, 12, 20), aut="Mateus Freire", rec_por="Rosa Almeida", receb=50, vend=46, rejeit=4, motivo="Quebra", fecho="Sim"),
]
for i, d in enumerate(ex_gt, start=2):
    for k, v in d.items():
        gt.cell(row=i, column=GC.index(k) + 1, value=v)

# ---------------- Resumo por Atividade ----------------
rs = wb.create_sheet("Resumo por Atividade"); rs.sheet_properties.tabColor = "375623"
R0 = 4  # primeira linha de dados
GT = "'Guia Transferência'!$"
def gcol(k): return GT + G[k] + ":$" + G[k]
RC = ["atv", "notas", "tipo", "p_prev", "p_pres", "p_pag", "faltam", "est", "real", "dif_req", "apoio", "receb_ev", "custo", "custo_pp", "doses", "prev_bar",
      "realiz", "entregue", "ganho_ap", "cedido", "oferta", "rejeit", "receita", "por_rec", "resultado", "compart", "res_comp", "receitas", "fc", "m_exc", "margem", "aval", "guias", "pag"]
Rz = {k: L(i + 1) for i, k in enumerate(RC)}
def rg(expr): return expr.replace("{r}", "\x00").replace("{a}", "\x01").format(**Rz).replace("\x00", "{r}").replace("\x01", "{a}")
def atc(k): return "Atividades!" + A_[k] + "{a}"
SE = "'Saídas Economato'!$"
res_cols = [
    ("Atividade", 30, None, '=IF(Atividades!A{a}="","",Atividades!A{a})'),
    ("Notas", 24, None, '=IF(A{r}="","",Atividades!B{a}&"")'),
    ("Tipo", 16, None, '=IF(A{r}="","",Atividades!C{a}&"")'),
    ("Pessoas inscritas", 9, INT, '=IF(OR(A{r}="",' + atc("p_prev") + '=""),"",' + atc("p_prev") + ')'),
    ("Refeições servidas", 9, INT, '=IF(OR(A{r}="",' + atc("p_pres") + '=""),"",' + atc("p_pres") + ')'),
    ("Pessoas que pagaram", 9, INT, '=IF(OR(A{r}="",' + atc("p_pag") + '=""),"",' + atc("p_pag") + ')'),
    ("Pessoas que faltam pagar", 9, INT, '=IF(OR(A{r}="",' + atc("faltam") + '=""),"",' + atc("faltam") + ')'),
    ("H · Requisição prevista (€)", 12, EUR, '=IF(A{r}="","",SUMIFS(Requisições!$K:$K,Requisições!$C:$C,A{r}))'),
    ("A · Custo real das matérias-primas requisitadas (€)", 12, EUR, '=IF(A{r}="","",SUMIFS(Requisições!$R:$R,Requisições!$C:$C,A{r}))'),
    ("A - H · Desvio orçamental (€)", 12, EUR, rg('=IF(A{r}="","",{real}{r}-{est}{r})')),
    ("B · Matérias-primas complementares (€)", 12, EUR, '=IF(A{r}="","",SUMIFS(\'Guia - Complementares\'!$K:$K,\'Guia - Complementares\'!$C:$C,A{r})+SUMIFS(' + SE + 'J:$J,' + SE + 'D:$D,A{r}))'),
    ("B2 · Transferências recebidas de outros eventos (€)", 12, EUR, '=IF(A{r}="","",SUMIFS(' + gcol("cedido") + ',' + gcol("dest_cod") + ',A{r}))'),
    ("C = A + B + B2 · Custo total de produção (€)", 12, EUR, rg('=IF(A{r}="","",{real}{r}+{apoio}{r}+{receb_ev}{r})')),
    ("Custo por refeição servida (€)", 10, EUR, rg('=IF(OR(A{r}="",{p_pres}{r}="",{p_pres}{r}=0),"",{custo}{r}/{p_pres}{r})')),
    ("Doses transferidas", 9, INT, '=IF(A{r}="","",SUMIFS(' + gcol("doses") + ',' + gcol("orig") + ',A{r}))'),
    ("Valor previsto no bar (€)", 11, EUR, '=IF(A{r}="","",SUMIFS(' + gcol("prev") + ',' + gcol("orig") + ',A{r}))'),
    ("E · Receita do bar (€)", 12, EUR, '=IF(A{r}="","",SUMIFS(' + gcol("realiz") + ',' + gcol("orig") + ',A{r}))'),
    ("Receita entregue pelo bar (Florinda) (€)", 12, EUR, '=IF(A{r}="","",SUMIFS(' + gcol("entregue") + ',' + gcol("orig") + ',A{r}))'),
    ("Ganho do aproveitamento dos excedentes: E + F − B (€)", 13, EUR, rg('=IF(OR(A{r}="",AND(N({realiz}{r})=0,N({cedido}{r})=0)),"",N({realiz}{r})+N({cedido}{r})-N({apoio}{r}))')),
    ("F · Transferido para outros eventos (€)", 12, EUR, '=IF(A{r}="","",SUMIFS(' + gcol("cedido") + ',' + gcol("orig") + ',A{r}))'),
    ("O · Valor de oferta (informativo) (€)", 12, EUR, '=IF(A{r}="","",SUMIFS(' + gcol("oferta_valor") + ',' + gcol("orig") + ',A{r}))'),
    ("Doses rejeitadas", 9, INT, '=IF(A{r}="","",SUMIFS(' + gcol("rejeit") + ',' + gcol("orig") + ',A{r}))'),
    ("D · Receita do serviço, com os pagamentos todos efetuados (€)", 12, EUR, '=IF(A{r}="","",N(' + atc("receita") + '))'),
    ("Dos quais por receber (€)", 11, EUR, '=IF(A{r}="","",N(' + atc("por_receber") + '))'),
    ("G = D + E + F - C · Resultado real, com os pagamentos todos efetuados (€)", 13, EUR, rg('=IF(A{r}="","",{receita}{r}+{realiz}{r}+{cedido}{r}-{custo}{r})')),
    ("P · Margem oferecida pela escola (€)", 12, EUR, '=IF(A{r}="","",N(' + atc("compart") + '))'),
    ("G + P · Excedente ao preço de referência de 15 € (€)", 13, EUR, rg('=IF(A{r}="","",{resultado}{r}+{compart}{r})')),
    ("Receitas totais D + E + F + P (€)", 12, EUR, rg('=IF(A{r}="","",{receita}{r}+{realiz}{r}+{cedido}{r}+{compart}{r})')),
    ("Food cost = C ÷ receitas", 10, PCT, rg('=IF(OR(A{r}="",{receitas}{r}=0),"",{custo}{r}/{receitas}{r})')),
    ("ME · Margem de excedente real = G ÷ (D + E + F)", 10, PCT, rg('=IF(A{r}="","",IF(N({receita}{r})+N({realiz}{r})+N({cedido}{r})=0,"",N({resultado}{r})/(N({receita}{r})+N({realiz}{r})+N({cedido}{r}))))')),
    ("MR · Margem de excedente ao preço de referência de 15 € = (G + P) ÷ (D + E + F + P)", 12, PCT, rg('=IF(OR(A{r}="",{receitas}{r}=0),"",{res_comp}{r}/{receitas}{r})')),
    ("Avaliação do resultado (pelo food cost)", 22, None, rg("=IF(OR(A{r}=\"\",AND({custo}{r}=0,{receitas}{r}=0)),\"\",IF({receitas}{r}=0,\"Muito negativo\",IF({fc}{r}<='Equivalências Bar'!$F$10,\"Positivo forte\",IF({fc}{r}<='Equivalências Bar'!$F$11,\"Positivo\",IF({fc}{r}<=1,\"Positivo fraco\",IF({fc}{r}<='Equivalências Bar'!$F$12,\"Negativo próximo do custo\",\"Muito negativo\"))))))")),
    ("Guias por fechar", 8, INT, '=IF(A{r}="","",COUNTIFS(' + gcol("orig") + ',A{r},' + gcol("fecho") + ',"<>Sim"))'),
    ("Pagamentos (Rosa Bule)", 13, None, '=IF(A{r}="","",IF(' + atc("pag_ok") + '="Sim","Confirmado",IF(N(' + atc("receita") + ')=0,"","Por confirmar")))'),
]
rs["A1"] = "Mapa de Custos por Atividade"; fmt_cell(rs["A1"], bold=True, color=TEAL, size=14)
rs["A2"] = "Atualiza-se sozinho. As letras são as mesmas das Contas finais da guia em papel. A verde: resultado real. A laranja: ao preço de referência (15 €), o valor do nosso trabalho."; fmt_cell(rs["A2"], color="595959")
for j, (h, w, num, f) in enumerate(res_cols, start=1):
    c = rs.cell(row=3, column=j, value=h); fmt_cell(c, bold=True, color=WHITE, fill=("B5651D" if RC[j - 1] in ("compart", "res_comp", "receitas", "fc", "margem", "aval") else "2E7D32" if RC[j - 1] in ("resultado", "m_exc") else "5B7F8A"), align="center", wrap=True); c.border = BOX
    rs.column_dimensions[L(j)].width = w
    for k in range(N):
        r = R0 + k
        cc = rs.cell(row=r, column=j, value=f.format(r=r, a=k + 2)); fmt_cell(cc, num=num); cc.border = BOX
    if num and RC[j - 1] != "custo_pp":
        last = R0 + N - 1
        t = rs.cell(row=R0 + N, column=j, value=f"=SUM({L(j)}{R0}:{L(j)}{last})"); fmt_cell(t, bold=True, num=num, fill=TEAL2); t.border = BOX
# total ao topo, mais visível
rs["G2"] = "Total geral:"; fmt_cell(rs["G2"], bold=True, align="right")
for j in [RC.index(k) + 1 for k in ("est", "real", "dif_req", "apoio", "receb_ev", "custo", "realiz", "entregue", "ganho_ap", "cedido", "oferta", "receita", "por_rec", "resultado", "compart", "res_comp")]:
    c = rs.cell(row=2, column=j, value=f"=SUM({L(j)}{R0}:{L(j)}{R0+N-1})"); fmt_cell(c, bold=True, num=EUR, fill=TEAL2); c.border = BOX
rs.cell(row=R0 + N, column=1, value="TOTAL"); fmt_cell(rs.cell(row=R0 + N, column=1), bold=True, fill=TEAL2)
rs.row_dimensions[3].height = 45; rs.freeze_panes = "B4"
rs.page_setup.orientation = "landscape"; rs.sheet_properties.pageSetUpPr.fitToPage = True
rs.page_setup.fitToWidth = 1; rs.page_setup.fitToHeight = 0


# ---------------- Saídas Economato ----------------
se = sheet("Saídas Economato", [
    ("Data", 11, "in", DATE, None, None),
    ("Quem levou", 16, "in", None, None, None),
    ("Serviço que levou", 13, "in", None, None, "Cozinha ou Bar. O bar também regista, mesmo quando leva para um pedido da cozinha."),
    ("Atividade / destino", 28, "in", None, None, "Escolher a atividade, se houver. Assim o custo entra na coluna B do Resumo."),
    ("Produto", 24, "in", None, None, "Escolher da lista (folha Produtos)."),
    ("Unidade", 8, "calc", None, "=" + lk("E", "E"), None),
    ("Qtd", 9, "in", QTY, None, None),
    ("Custo unitário (€)", 11, "calc", EUR4, "=" + lk("G", "E"), "Último preço do catálogo."),
    ("N.º guia ou pedido", 11, "in", "@", None, "Se a saída já está na parte 2 de uma guia, NÃO registar aqui (contava duas vezes)."),
    ("Custo (€)", 11, "calc", EUR, '=IF(OR(G{r}="",H{r}=""),"",G{r}*H{r})', None),
    ("Observações", 30, "in", None, None, None),
], tab="806000")
dv_list(se, '"Cozinha,Bar"', "C"); dv_list(se, "Atividades!$A$2:$A$501", "D"); dv_list(se, LP, "E")
for i, row in enumerate([(datetime.date(2026, 12, 3), "Cecília", "Bar", None, "Leite meio-gordo", 2, None, "Cafés do bar (exemplo)"),
                         (datetime.date(2026, 12, 3), "Cecília", "Bar", "Jantar de Gala (exemplo)", "Açúcar branco", 1, "Pedido cozinha", "Levado pelo bar para um pedido da cozinha (exemplo)")], start=2):
    for col, val in zip((1, 2, 3, 4, 5, 7, 9, 11), row):
        if val is not None: se.cell(row=i, column=col, value=val)

# ---------------- Inventário Economato ----------------
iv = sheet("Inventário Economato", [
    ("Data da contagem", 11, "in", DATE, None, "Uma contagem por mês, feita pela pessoa responsável pelo apoio à cozinha (pode ser em aula técnica)."),
    ("Local", 13, "in", None, None, None),
    ("Produto", 24, "in", None, None, "Escolher da lista (folha Produtos)."),
    ("Unidade", 8, "calc", None, "=" + lk("E", "C"), None),
    ("Qtd contada", 10, "in", QTY, None, None),
    ("Custo unitário (€)", 11, "calc", EUR4, "=" + lk("G", "C"), None),
    ("Valor em stock (€)", 11, "calc", EUR, '=IF(OR(E{r}="",F{r}=""),"",E{r}*F{r})', None),
    ("Validade mais próxima", 11, "in", DATE, None, None),
    ("Alerta", 14, "calc", None, '=IF(H{r}="","",IF(H{r}<A{r},"Fora de prazo",IF(H{r}-A{r}<=30,"Usar este mês","")))', "Compara a validade com a data da contagem."),
    ("Contado por", 16, "in", None, None, None),
    ("Observações", 28, "in", None, None, None),
], tab="806000")
dv_list(iv, '"Economato,Arca,Câmara,Bar"', "B"); dv_list(iv, LP, "C")
for i, row in enumerate([("Economato", "Farinha T55", 18, datetime.date(2027, 3, 1)), ("Economato", "Arroz carolino", 4, datetime.date(2027, 6, 1)),
                         ("Economato", "Batata", 21, datetime.date(2026, 12, 20)), ("Economato", "Azeite", 0.7, datetime.date(2027, 10, 1))], start=2):
    iv.cell(row=i, column=1, value=datetime.date(2026, 12, 7))
    for col, val in zip((2, 3, 5, 8), row): iv.cell(row=i, column=col, value=val)
    iv.cell(row=i, column=10, value="Apoio à cozinha (exemplo)")

# ---------------- Congelados ----------------
cg = sheet("Congelados", [
    ("Produto / preparação", 28, "in", None, None, None),
    ("Atividade de origem", 26, "in", None, None, None),
    ("Qtd (kg)", 9, "in", QTY, None, None),
    ("Doses", 8, "in", INT, None, None),
    ("Data de congelação", 11, "in", DATE, None, None),
    ("Consumir até", 11, "in", DATE, None, None),
    ("Dias que faltam", 9, "calc", INT, '=IF(F{r}="","",F{r}-TODAY())', "Atualiza-se todos os dias."),
    ("Decisão", 30, "in", None, None, "Consumir já / Escoar no bar até à data / Reserva para evento (produção antecipada) / Aulas ou manutenção / Rejeitar"),
    ("Para que evento ou aula", 24, "in", None, None, None),
    ("Alerta", 14, "calc", None, '=IF(G{r}="","",IF(G{r}<0,"Fora de prazo",IF(G{r}<=7,"Urgente",IF(G{r}<=30,"Este mês",""))))', None),
    ("Valor (€)", 10, "in", EUR, None, "Custo aproximado, se se souber."),
    ("Responsável", 16, "in", None, None, None),
], tab="2E75B6")
dv_list(cg, "Atividades!$A$2:$A$501", "B")
dv_list(cg, '"Consumir já,Escoar no bar até à data,Reserva para evento (produção antecipada),Aulas ou manutenção,Rejeitar"', "H")
for i, row in enumerate([("Sopa de cozido", "Almoço Cozido à Portuguesa (exemplo)", 9, 30, datetime.date(2026, 12, 4), datetime.date(2027, 1, 4), "Escoar no bar até à data", "Bar (guia EX-G02, 10/12)"),
                         ("Mini quiches", "Coffee Break (exemplo)", 1.5, 50, datetime.date(2026, 12, 15), datetime.date(2027, 2, 15), "Reserva para evento (produção antecipada)", "Jantar de Gala (exemplo)")], start=2):
    for col, val in zip((1, 2, 3, 4, 5, 6, 8, 9), row): cg.cell(row=i, column=col, value=val)

# ---------------- Cenários ----------------
cn = wb.create_sheet("Cenários"); cn.sheet_properties.tabColor = "C55A11"; cn.sheet_view.showGridLines = False
cn["A1"] = "Qual o melhor aproveitamento dos excedentes? (exemplo: cozido à portuguesa, 3.º ACP, 04/12/2026)"; fmt_cell(cn["A1"], bold=True, color=TEAL, size=14)
cn["A2"] = "Amarelo: alterar à vontade. Os preços do bar estão por confirmar (sopa 1,20 € na tabela, 1,40 € por ser sopa forte; prato 4,20 €; menu 5,50 €)."; fmt_cell(cn["A2"], color="C00000")
heads = ["", "A · Só sopa para o bar", "B · Só feijoada com arroz para o bar", "A + B · As duas, em menor quantidade", "C · Sopa oferecida (Festival das Sopas)"]
for j, h in enumerate(heads, 1):
    c = cn.cell(row=4, column=j, value=h); fmt_cell(c, bold=True, color=WHITE, fill=TEAL, align="center", wrap=True); c.border = BOX
cn.column_dimensions["A"].width = 46
for j in "BCDE": cn.column_dimensions[j].width = 22
cn.row_dimensions[4].height = 32
LIN = 23  # primeira linha das compras
SA, SB = f'SUMIFS($E${LIN}:$E${LIN+19},$F${LIN}:$F${LIN+19},"A")', f'SUMIFS($E${LIN}:$E${LIN+19},$F${LIN}:$F${LIN+19},"B")'
def vend(x): return f"ROUND({x}6*{x}10,0)+ROUND({x}7*{x}10,0)"
def rec(x): return f"=ROUND({x}6*{x}10,0)*N({x}8)+ROUND({x}7*{x}10,0)*N({x}9)"
lines = [  # (rótulo, [B, C, D, E], tipo)
    ("Aproveitamento dos excedentes", ["Caldo, legumes e carnes → sopa", "Carnes → feijoada + arroz branco", "Os mesmos excedentes, repartidos: menos sopa e menos feijoada", "Caldo, legumes e carnes → sopa"], "txt"),
    ("Doses de sopa", [30, 0, 10, 30], "in"),
    ("Doses de feijoada", [0, 12, 8, 0], "in"),
    ("Preço da sopa (€ por dose)", [1.40, None, 1.40, 1.20], "in"),
    ("Preço da feijoada (€ por dose)", [None, 4.20, 4.20, None], "in"),
    ("Doses que se espera vender (%)", [0.8, 0.8, 0.8, 0], "in"),
    ("Doses vendidas previstas", ["=" + vend("B"), "=" + vend("C"), "=" + vend("D"), 0], "calc"),
    ("Receita prevista no bar (€)", [rec("B"), rec("C"), rec("D"), 0], "calc"),
    ("Custo extra: compras + economato (€)", ["=" + SA, "=" + SB, "=IF($B$6=0,0,B13*D6/$B$6)+IF($C$7=0,0,C13*D7/$C$7)", "=" + SA], "calc"),
    ("Ganho líquido (€)", ["=B12-B13", "=C12-C13", "=D12-D13", "=E12-E13"], "calc"),
    ("Valor da oferta (€, ao preço de tabela)", ["", "", "", "=E6*E8"], "calc"),
    ("Ganho por dose produzida (€)", ['=IF(B6+B7=0,"",B14/(B6+B7))', '=IF(C6+C7=0,"",C14/(C6+C7))', '=IF(D6+D7=0,"",D14/(D6+D7))', '=IF(E6+E7=0,"",E14/(E6+E7))'], "calc"),
    ("Melhor opção para vender", ['=IF(MAX(B14:D14)=B14,"◄ melhor","")', '=IF(MAX(B14:D14)=C14,"◄ melhor","")', '=IF(MAX(B14:D14)=D14,"◄ melhor","")', "Não gera dinheiro: é imagem da escola"], "calc"),
]
for i, (lab, vals, kind) in enumerate(lines, start=5):
    c = cn.cell(row=i, column=1, value=lab); fmt_cell(c, bold=True); c.border = BOX
    for j, v in enumerate(vals, start=2):
        c = cn.cell(row=i, column=j, value=v); c.border = BOX
        num = EUR if ("€" in lab) else (PCT if "%" in lab else (INT if "Doses" in lab else None))
        fmt_cell(c, fill=INPUT if (kind == "in" and v is not None and not str(v).startswith("=")) else None, num=num, align="center", wrap=True,
                 bold=lab.startswith("Ganho líquido") or lab.startswith("Melhor"))
cn.row_dimensions[5].height = 44
cn["A18"] = "Os excedentes são os mesmos: se se fizerem as duas, cada uma fica mais pequena (ex.: em vez de 30 sopas e 12 feijoadas, 10 sopas e 8 feijoadas). O custo extra das duas é proporcional às doses."; fmt_cell(cn["A18"], color="C00000", wrap=False)
cn["A19"] = "Se for vendida em menu (prato, sopa, sobremesa e sumo = 5,50 €), a sopa e a feijoada entram no mesmo menu: neste caso conta-se só o prato e a sopa, ao preço de cada um."; fmt_cell(cn["A19"], color="595959", wrap=False)
hdr_row = LIN - 1
for j, h in enumerate(["Produto", "Qtd", "Unidade", "Preço (€ por unidade)", "Custo (€)", "Cenário (A, B)", "Origem"], 1):
    c = cn.cell(row=hdr_row, column=j, value=h); fmt_cell(c, bold=True, color=WHITE, fill=TEAL, align="center", wrap=True); c.border = BOX
cn.cell(row=hdr_row - 1, column=1, value="Compras e saídas do economato para cada cenário"); fmt_cell(cn.cell(row=hdr_row - 1, column=1), bold=True, color=TEAL, size=12)
buys = [("Batata", 2, "kg", 0.99, "A", "Compra"), ("Cebola", 1, "kg", 1.29, "A", "Compra"), ("Alho", 0.25, "kg", 4.20, "A", "Compra"),
        ("Feijão encarnado cozido", 2.5, "kg", 1.80, "B", "Compra"), ("Arroz carolino", 1.2, "kg", 1.40, "B", "Compra"),
        ("Cebola", 0.5, "kg", 0.80, "B", "Cozinha - Economato"), ("Alho", 0.1, "kg", 4.20, "B", "Cozinha - Economato")]
for k in range(20):
    r = LIN + k
    for j in range(1, 8):
        c = cn.cell(row=r, column=j); c.border = BOX
        fmt_cell(c, fill=None if j == 5 else INPUT, num=EUR if j in (4, 5) else (QTY if j == 2 else None), align="center" if j > 1 else None)
    cn.cell(row=r, column=5, value=f'=IF(OR(B{r}="",D{r}=""),"",B{r}*D{r})')
    if k < len(buys):
        for j, v in zip((1, 2, 3, 4, 6, 7), buys[k]): cn.cell(row=r, column=j, value=v)
dv = DataValidation(type="list", formula1='"A,B"', allow_blank=True); cn.add_data_validation(dv); dv.add(f"F{LIN}:F{LIN+19}")
dv = DataValidation(type="list", formula1='"Compra,Cozinha - Economato,Cozinha - Arca,Bar"', allow_blank=True); cn.add_data_validation(dv); dv.add(f"G{LIN}:G{LIN+19}")
cn.column_dimensions["F"].width = 12; cn.column_dimensions["G"].width = 20
cn.conditional_formatting.add("B14:E14", FormulaRule(formula=["AND(ISNUMBER(B14),B14<0)"], fill=PatternFill("solid", fgColor="FFC7CE")))
cn.conditional_formatting.add("B17:D17", FormulaRule(formula=['B17="◄ melhor"'], fill=PatternFill("solid", fgColor="C6EFCE")))

# ---------------- Formatação condicional ----------------
green = PatternFill("solid", fgColor="C6EFCE"); red = PatternFill("solid", fgColor="FFC7CE"); amber = PatternFill("solid", fgColor="FFE699")
def cf(ws, rng, formula, fill):
    ws.conditional_formatting.add(rng, FormulaRule(formula=[formula], fill=fill))
cf(rc, f"P2:P{N+1}", 'P2="Conforme"', green); cf(rc, f"P2:P{N+1}", 'P2="Falta"', red)
cf(rc, f"P2:P{N+1}", 'P2="Excesso p/ economato"', amber); cf(rc, f"P2:P{N+1}", 'P2="Não requisitado"', red)
cf(rc, f"M2:M{N+1}", 'AND(ISNUMBER(M2),M2>0.05)', amber)
cf(rq, f"O2:O{N+1}", 'O2="Recebido"', green); cf(rq, f"O2:O{N+1}", 'OR(O2="Não recebido",O2="Recebido parcial")', red)
cf(rq, f"O2:O{N+1}", 'O2="Recebido com excesso"', amber)
for k, cond, fill in (("justif", "AND(ISNUMBER({c}2),{c}2<>0)", red), ("dif_rec", "AND(ISNUMBER({c}2),{c}2<>0)", red),
                      ("dif_preco", "AND(ISNUMBER({c}2),{c}2<>0)", amber), ("dif_real", "AND(ISNUMBER({c}2),{c}2<0)", red),
                      ("fecho", '{c}2="Sim"', green), ("fecho", '{c}2="Não"', amber)):
    c = G[k]; cf(gt, f"{c}2:{c}{N+1}", cond.format(c=c), fill)
for k, cond, fill in (("dif_entregue", "AND(ISNUMBER({c}2),{c}2<>0)", red), ("pag_ok", '{c}2="Sim"', green), ("pag_ok", '{c}2="Não"', amber)):
    c = G[k]; cf(gt, f"{c}2:{c}{N+1}", cond.format(c=c), fill)
for k, cond, fill in (("dif_p", "AND(ISNUMBER({c}2),{c}2<0)", amber), ("pag_ok", '{c}2="Sim"', green), ("pag_ok", '{c}2="Não"', amber)):
    c = A_[k]; cf(at, f"{c}2:{c}{N+1}", cond.format(c=c), fill)
c = Rz["pag"]; cf(rs, f"{c}{R0}:{c}{R0+N-1}", f'{c}{R0}="Por confirmar"', amber); cf(rs, f"{c}{R0}:{c}{R0+N-1}", f'{c}{R0}="Confirmado"', green)
c = Rz["aval"]
for txt, col in (("Positivo forte", "63BE7B"), ("Positivo", "A9D08E"), ("Positivo fraco", "C6EFCE"), ("Negativo próximo do custo", "FFE699"), ("Muito negativo", "FF8B8B")):
    cf(rs, f"{c}{R0}:{c}{R0+N-1}", f'{c}{R0}="{txt}"', PatternFill("solid", fgColor=col))
c = Rz["resultado"]; cf(rs, f"{c}{R0}:{c}{R0+N-1}", f'AND(ISNUMBER({c}{R0}),{c}{R0}<0)', red)

# ordem das folhas
order = ["Como usar", "Atividades", "Requisições", "Receção", "Guia Transferência", "Guia - Complementares", "Saídas Economato", "Resumo por Atividade", "Cenários", "Inventário Economato", "Congelados", "Produtos", "Equivalências Bar"]
wb._sheets = [wb[n] for n in order]
wb.save(OUT)
print("ok")
