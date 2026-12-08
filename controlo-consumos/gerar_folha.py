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
    ("1. Atividades", "Registar a atividade antes de tudo, com um nome que não se repita (ex.: Almoço Cozido 18/12, Aula Pastelaria 2.º ACP 09/12). É esse nome que se escolhe nas outras folhas para imputar os custos."),
    ("Pessoas e pagamentos", "Na folha Atividades registam-se as pessoas previstas, as que estiveram e as que pagaram, com o preço por pessoa. Nos coffee breaks não se contam pessoas: regista-se o valor faturado e o n.º da fatura. A Catarina confirma os pagamentos."),
    ("2. Produtos", "Catálogo com embalagem, conteúdo e preço da embalagem. O custo por kg, L ou unidade é calculado. Atualizar o preço sempre que chega uma fatura nova."),
    ("3. Requisições", "O professor pede em unidades de utilização (kg, L, un). A folha mostra as embalagens necessárias e o custo estimado. As compras indicam o N.º de encomenda em que a linha entrou."),
    ("4. Receção", "Quem recebe regista embalagens e valor faturado por produto e N.º de encomenda. A folha cruza com as requisições: Conforme, Falta, Excesso para economato, Não requisitado. O custo real volta sozinho para cada requisição."),
        ("5. Guia Transferência", "Uma só guia para tudo o que sai da cozinha para aproveitar, no bar ou noutro evento: estado do produto (fresco, confecionado ou congelado), peso, capitação, doses, preço por dose (pela tabela de equivalências) e valor previsto de venda. Quando o destino é outro evento, indica-se o evento de destino e o custo passa da atividade de origem para a de destino. No fecho, quem recebe regista as doses que chegaram de facto, as doses vendidas ou usadas, o preço a que o bar vendeu, as consumidas pelo pessoal e as rejeitadas, e confirma o fecho. A guia em papel, assinada, fica arquivada com o mesmo número."),
    ("6. Guia - Apoio", "A segunda parte da mesma guia: matérias-primas de apoio tiradas da cozinha (economato ou arca) ou do bar, fora da requisição (aulas práticas que produzem para o bar). Basta o N.º da guia: data, atividade e turma vêm sozinhas."),
    ("7. Equivalências Bar", "Tabela de preços por tipo de dose. Os valores são uma proposta e têm de ser aprovados pela direção."),
    ("8. Resumo por Atividade", "Mapa para a direção: pessoas previstas e que estiveram, custo estimado e real, custo por pessoa, valor previsto e realizado no bar, doses rejeitadas, custo líquido, receita do serviço, resultado e pagamentos por confirmar."),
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

# ---------------- Equivalências Bar ----------------
eq = wb.create_sheet("Equivalências Bar"); eq.sheet_properties.tabColor = "7F6000"
hdr = ["Equivalência", "Preço de venda por dose (€)", "Descrição"]
for j, h in enumerate(hdr, 1):
    c = eq.cell(row=1, column=j, value=h); fmt_cell(c, bold=True, color=WHITE, fill=TEAL, align="center", wrap=True); c.border = BOX
eqs = [("Refeição de bar", 3.50, "Prato completo servido como refeição"),
       ("Prato", 3.00, "Prato principal sem acompanhamento completo"),
       ("Sopa", 1.00, "Taça de sopa"),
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

# ---------------- Atividades ----------------
AC = ["atv", "notas", "tipo", "turma", "prof", "data", "p_prev", "p_pres", "p_pag", "preco_p", "faturado", "fatura", "receita", "dif_p", "pag_ok"]
A_ = {k: L(i + 1) for i, k in enumerate(AC)}
def ag(expr): return expr.replace("{r}", "\x00").format(**A_).replace("\x00", "{r}")
at = sheet("Atividades", [
    ("Atividade", 32, "in", "@", None, "Nome da aula, evento ou almoço. Não pode repetir-se: juntar a data se for preciso (ex.: Almoço Cozido 18/12)."),
    ("Notas", 30, "in", None, None, None),
    ("Tipo", 20, "in", None, None, None),
    ("Turma", 10, "in", None, None, None),
    ("Professor / Responsável", 20, "in", None, None, None),
    ("Data", 12, "in", DATE, None, None),
    ("Pessoas previstas", 10, "in", INT, None, "Almoços e jantares: quantas pessoas estavam previstas."),
    ("Pessoas que estiveram", 10, "in", INT, None, "Quantas pessoas vieram de facto (da guia em papel)."),
    ("Pessoas que pagaram", 10, "in", INT, None, "Confirmado pela Catarina."),
    ("Preço por pessoa (€)", 10, "in", EUR, None, None),
    ("Valor faturado (€)", 11, "in", EUR, None, "Coffee breaks e serviços por orçamento: valor da fatura. Nestes casos não se contam pessoas."),
    ("N.º fatura / orçamento", 13, "in", "@", None, None),
    ("Receita do serviço (€)", 12, "calc", EUR, ag('=IF({atv}{r}="","",IF({faturado}{r}<>"",{faturado}{r},N({p_pag}{r})*N({preco_p}{r})))'), "Valor faturado, ou pessoas que pagaram × preço por pessoa."),
    ("Diferença pessoas (estiveram - previstas)", 12, "calc", INT, ag('=IF(OR({p_prev}{r}="",{p_pres}{r}=""),"",{p_pres}{r}-{p_prev}{r})'), "Quando vêm menos pessoas do que o previsto, há mais sobras para aproveitar."),
    ("Pagamento confirmado (Catarina)", 13, "in", None, None, None),
])
dv_list(at, '"Aula prática,Aula prática para o bar,Almoço pedagógico,Jantar,Coffee break,Evento,Outro"', A_["tipo"])
dv_list(at, '"Sim,Não"', A_["pag_ok"])
import datetime
ex_at = [
    dict(atv="Almoço Cozido à Portuguesa (exemplo)", notas="Almoço pedagógico: cozido à portuguesa", tipo="Almoço pedagógico", turma="2.º ACP", prof="Mateus Freire", data=datetime.date(2026, 12, 18), p_prev=20, p_pres=10, p_pag=10, preco_p=12.00, pag_ok="Sim"),
    dict(atv="Pastelaria para o bar (exemplo)", notas="Aula prática com produção para o bar", tipo="Aula prática para o bar", turma="2.º ACP", prof="Mateus Freire", data=datetime.date(2026, 12, 9)),
    dict(atv="Jantar de Gala (exemplo)", notas="Jantar de Gala", tipo="Jantar", turma="2.º ACP", prof="Mateus Freire", data=datetime.date(2026, 12, 20), p_prev=40),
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
         ("Carne de vaca para cozer", "Carnes", "Embalagem 1 kg", 1, "kg", 9.50, "Fornecedor C"),
         ("Chouriço de carne", "Carnes", "Embalagem 1 kg", 1, "kg", 8.90, "Fornecedor C"),
         ("Couve portuguesa", "Frutas e legumes", "Caixa 10 kg", 10, "kg", 12.00, "Fornecedor D"),
         ("Batata", "Frutas e legumes", "Saco 25 kg", 25, "kg", 15.00, "Fornecedor D"),
         ("Cebola", "Frutas e legumes", "Saco 10 kg", 10, "kg", 8.00, "Fornecedor D"),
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
    ("Embalagens necessárias", 11, "calc", INT, '=IF(OR(G{r}="",E{r}=""),"",IFERROR(ROUNDUP(G{r}/INDEX(Produtos!$D$2:$D$501,MATCH(E{r},' + LP + ',0)),0),""))', "Arredondado para cima. O que sobra da última embalagem fica no economato."),
    ("Custo unitário previsto (€)", 12, "calc", EUR4, "=" + lk("G", "E"), "Pelo último preço do catálogo."),
    ("Custo estimado (€)", 12, "calc", EUR, '=IF(OR(G{r}="",J{r}=""),"",G{r}*J{r})', None),
    ("N.º encomenda", 11, "in", "@", None, "Preenchido pelas compras: em que encomenda ao fornecedor entrou esta linha."),
    ("Qtd recebida na encomenda", 11, "calc", QTY, '=IF(OR(L{r}="",E{r}=""),"",SUMIFS(Receção!$I:$I,Receção!$D:$D,L{r},Receção!$E:$E,E{r}))', "Total recebido deste produto nesta encomenda (folha Receção)."),
    ("Total pedido na encomenda", 11, "calc", QTY, '=IF(OR(L{r}="",E{r}=""),"",SUMIFS($G:$G,$L:$L,L{r},$E:$E,E{r}))', "Soma de todas as requisições deste produto nesta encomenda."),
    ("Estado da receção", 17, "calc", None, '=IF(E{r}="","",IF(L{r}="","Por encomendar",IF(M{r}=0,"Não recebido",IF(M{r}<N{r},"Recebido parcial",IF(M{r}>N{r},"Recebido com excesso","Recebido")))))', None),
    ("Qtd atribuída", 10, "calc", QTY, '=IF(OR(M{r}="",N{r}="",N{r}=0),"",G{r}*MIN(1,M{r}/N{r}))', "Se a entrega foi parcial, o recebido é repartido pelas requisições na proporção do pedido."),
    ("Custo unitário real (€)", 12, "calc", EUR4, '=IF(OR(M{r}="",M{r}=0),"",SUMIFS(Receção!$J:$J,Receção!$D:$D,L{r},Receção!$E:$E,E{r})/M{r})', "Valor faturado ÷ quantidade recebida."),
    ("Custo real (€)", 12, "calc", EUR, '=IF(OR(P{r}="",Q{r}=""),"",P{r}*Q{r})', None),
    ("Diferença real - estimado (€)", 12, "calc", EUR, '=IF(OR(R{r}="",K{r}=""),"",R{r}-K{r})', None),
])
dv_list(rq, "Atividades!$A$2:$A$501", "C"); dv_list(rq, LP, "E")
ex_rq = [("EX-R001", datetime.date(2026, 12, 14), "Almoço Cozido à Portuguesa (exemplo)", "Carne de vaca para cozer", 4, "EX-E01"),
         ("EX-R001", datetime.date(2026, 12, 14), "Almoço Cozido à Portuguesa (exemplo)", "Chouriço de carne", 2, "EX-E01"),
         ("EX-R001", datetime.date(2026, 12, 14), "Almoço Cozido à Portuguesa (exemplo)", "Couve portuguesa", 5, "EX-E01"),
         ("EX-R001", datetime.date(2026, 12, 14), "Almoço Cozido à Portuguesa (exemplo)", "Batata", 6, "EX-E01"),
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
    ("Recebido por", 16, "in", None, None, None),
    ("Observações", 28, "in", None, None, None),
])
dv_list(rc, LP, "E"); dv_list(rc, '"Conforme,Não conforme"', "R")
ex_rc = [(datetime.date(2026, 12, 16), "Fornecedor C", "FT 123", "EX-E01", "Carne de vaca para cozer", 4, 39.20),
         (datetime.date(2026, 12, 16), "Fornecedor C", "FT 123", "EX-E01", "Chouriço de carne", 2, 17.80),
         (datetime.date(2026, 12, 16), "Fornecedor D", "FT 456", "EX-E01", "Couve portuguesa", 1, 12.00),
         (datetime.date(2026, 12, 16), "Fornecedor D", "FT 456", "EX-E01", "Batata", 1, 15.50),
         (datetime.date(2026, 12, 5), "Fornecedor B", "FT 457", "EX-E01", "Natas 35%", 2, 7.80),
         (datetime.date(2026, 12, 5), "Fornecedor A", "FT 789", "EX-E01", "Farinha T55", 1, 22.00),
         (datetime.date(2026, 12, 5), "Fornecedor A", "FT 789", "EX-E01", "Chocolate 70%", 1, 37.50)]
for i, (d, f, g, e, p, emb, v) in enumerate(ex_rc, start=2):
    for col, val in ((1, d), (2, f), (3, g), (4, e), (5, p), (6, emb), (10, v), (18, "Conforme"), (19, "Exemplo")):
        rc.cell(row=i, column=col, value=val)

# ---------------- Guia - Apoio (matérias-primas de apoio da guia) ----------------
GA = "'Guia Transferência'!$A$2:$A$501"
ca = sheet("Guia - Apoio", [
    ("N.º guia", 10, "in", "@", None, "O mesmo número da Guia de Transferência Interna. Data, atividade e turma vêm da guia."),
    ("Data", 11, "calc", DATE, '=IF(A{r}="","",IFERROR(INDEX(\'Guia Transferência\'!$B$2:$B$501,MATCH(A{r},' + GA + ',0)),""))', None),
    ("Atividade", 26, "calc", None, '=IF(A{r}="","",IFERROR(INDEX(\'Guia Transferência\'!$C$2:$C$501,MATCH(A{r},' + GA + ',0)),""))', None),
    ("Turma", 9, "calc", None, '=IF(C{r}="","",IFERROR(INDEX(Atividades!$D$2:$D$501,MATCH(C{r},Atividades!$A$2:$A$501,0)),""))', None),
    ("Preparação", 26, "in", None, None, "Para que preparação da guia foi usada (ex.: Bolo de chocolate)."),
    ("Matéria-prima de apoio", 24, "in", None, None, "Só o que foi tirado da cozinha (economato ou arca) ou do bar, fora da requisição."),
    ("Unidade", 8, "calc", None, "=" + lk("E", "F"), None),
    ("Qtd utilizada", 10, "in", QTY, None, None),
    ("Custo unitário (€)", 11, "calc", EUR4, "=" + lk("G", "F"), "Último preço do catálogo."),
    ("Custo (€)", 11, "calc", EUR, '=IF(OR(H{r}="",I{r}=""),"",H{r}*I{r})', None),
    ("Origem", 20, "in", None, None, "Cozinha (economato ou arca) ou bar."),
])
dv_list(ca, GA, "A"); dv_list(ca, LP, "F"); dv_list(ca, '"Cozinha - Economato,Cozinha - Arca,Bar"', "K")
ex_ca = [("EX-G01", "Bolo de chocolate", "Ovos M", 24, "Cozinha - Economato"), ("EX-G01", "Bolo de chocolate", "Manteiga sem sal", 1, "Cozinha - Arca"), ("EX-G01", "Bolo de chocolate", "Açúcar branco", 1.5, "Cozinha - Economato"), ("EX-G01", "Bolo de chocolate", "Leite meio-gordo", 1, "Bar"),
         ("EX-G02", "Sopa de cozido", "Feijão encarnado cozido", 1, "Cozinha - Economato"), ("EX-G02", "Sopa de cozido", "Cebola", 0.5, "Cozinha - Economato")]
for i, (gn, prep_, p_, q, orig_) in enumerate(ex_ca, start=2):
    for col, val in ((1, gn), (5, prep_), (6, p_), (8, q), (11, orig_)):
        ca.cell(row=i, column=col, value=val)

# ---------------- Guia Transferência ----------------
LE = "'Equivalências Bar'!$A$2:$A$21"
# colunas da guia, por nome, para as fórmulas ficarem legíveis
GC = ["num", "data", "orig", "dest", "dest_cod", "prep", "forma", "estado", "equiv", "peso", "cap", "doses", "custo_prep",
      "custo_dose", "preco_tab", "prev", "ate", "aut", "rec_por", "receb", "dif_rec", "vend", "preco_prat", "pessoal",
      "rejeit", "motivo", "justif", "realiz", "dif_real", "dif_preco", "aprov", "cedido", "fecho", "entregue", "dif_entregue", "pag_ok"]
G = {k: L(i + 1) for i, k in enumerate(GC)}
def g(expr):  # substitui {nome} pela letra da coluna e {r} pela linha
    return expr.replace("{r}", "\x00").format(**G).replace("\x00", "{r}")
EV = '{dest}{r}="Outro evento"'
gt = sheet("Guia Transferência", [
    ("N.º guia", 9, "in", "@", None, "O mesmo número da guia em papel assinada."),
    ("Data", 11, "in", DATE, None, None),
    ("Atividade de origem", 26, "in", None, None, "Aula, evento ou almoço de onde sai o produto."),
    ("Destino", 13, "in", None, None, "Bar ou Outro evento."),
    ("Evento de destino", 26, "in", None, None, "Só quando o destino é outro evento."),
    ("Preparação", 24, "in", None, None, None),
    ("Forma de consumo", 20, "in", None, None, "Como vai ser servido. Ex.: prato quente reaquecido, fatia, taça individual."),
    ("Estado do produto", 13, "in", None, None, "Fresco, confecionado ou congelado."),
    ("Equivalência", 16, "in", None, None, "Escolher da lista (folha Equivalências Bar)."),
    ("Peso total (kg)", 9, "in", QTY, None, None),
    ("Capitação (g por dose)", 10, "in", INT, None, None),
    ("Doses previstas", 9, "calc", INT, g('=IF(OR({peso}{r}="",{cap}{r}="",{cap}{r}=0),"",ROUNDDOWN({peso}{r}*1000/{cap}{r},0))'), "Peso total ÷ capitação, arredondado para baixo."),
    ("Custo da preparação (€)", 11, "in", EUR, None, "Da ficha técnica. Necessário quando o destino é outro evento, para passar o custo."),
    ("Custo por dose (€)", 10, "calc", EUR, g('=IF(OR({custo_prep}{r}="",{doses}{r}="",{doses}{r}=0),"",{custo_prep}{r}/{doses}{r})'), None),
    ("Preço tabela (€ por dose)", 10, "calc", EUR, g("=IF({equiv}{r}=\"\",\"\",IFERROR(INDEX('Equivalências Bar'!$B$2:$B$21,MATCH({equiv}{r}," + LE + ",0)),\"\"))"), "Vem da tabela de equivalências."),
    ("Valor previsto de venda (€)", 11, "calc", EUR, g('=IF(OR({doses}{r}="",{preco_tab}{r}="",' + EV + '),"",{doses}{r}*{preco_tab}{r})'), "Só para o bar."),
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
    ("Valor realizado no bar (€)", 11, "calc", EUR, g('=IF(OR({vend}{r}="",{preco_tab}{r}="",' + EV + '),"",{vend}{r}*IF({preco_prat}{r}="",{preco_tab}{r},{preco_prat}{r}))'), "Doses vendidas × preço praticado."),
    ("Diferença realizado - previsto (€)", 11, "calc", EUR, g('=IF(OR({realiz}{r}="",{prev}{r}=""),"",{realiz}{r}-{prev}{r})'), None),
    ("Diferença de preço (€ por dose)", 10, "calc", EUR, g('=IF(OR({preco_prat}{r}="",{preco_tab}{r}=""),"",{preco_prat}{r}-{preco_tab}{r})'), "Preço praticado - preço da tabela."),
    ("Aproveitamento", 10, "calc", PCT, g('=IF(OR({vend}{r}="",{doses}{r}="",{doses}{r}=0),"",({vend}{r}+N({pessoal}{r}))/IF({receb}{r}="",{doses}{r},{receb}{r}))'), "(Vendidas/usadas + pessoal) ÷ doses recebidas."),
    ("Valor passado a outro evento (€, ao custo)", 12, "calc", EUR, g('=IF(OR(NOT(' + EV + '),{vend}{r}="",{custo_dose}{r}=""),"",{vend}{r}*{custo_dose}{r})'), "Doses usadas × custo por dose. Sai do custo da origem e entra no custo do evento de destino."),
    ("Fecho confirmado", 11, "in", None, None, "Sim quando quem recebeu assinou o fecho da guia em papel."),
    ("Valor entregue pelo bar (€)", 11, "in", EUR, None, "Dinheiro das vendas entregue pelo bar. Confirmado pela Catarina."),
    ("Diferença entregue - realizado (€)", 11, "calc", EUR, g('=IF(OR({entregue}{r}="",{realiz}{r}=""),"",{entregue}{r}-{realiz}{r})'), None),
    ("Pagamento confirmado (Catarina)", 12, "in", None, None, None),
])
dv_list(gt, "Atividades!$A$2:$A$501", G["orig"]); dv_list(gt, '"Bar,Outro evento"', G["dest"])
dv_list(gt, "Atividades!$A$2:$A$501", G["dest_cod"]); dv_list(gt, '"Fresco,Confecionado,Congelado"', G["estado"])
dv_list(gt, LE, G["equiv"]); dv_list(gt, '"Sim,Não"', G["fecho"]); dv_list(gt, '"Sim,Não"', G["pag_ok"])
dv_list(gt, '"Fim do prazo,Aspeto / qualidade,Quebra,Outro"', G["motivo"])
ex_gt = [
    dict(num="EX-G01", data=datetime.date(2026, 12, 9), orig="Pastelaria para o bar (exemplo)", dest="Bar", prep="Bolo de chocolate", forma="Fatia", estado="Confecionado", equiv="Bolo / Fatia", peso=2.4, cap=120, custo_prep=14.20, ate=datetime.date(2026, 12, 11), aut="Mateus Freire", rec_por="Cecília", receb=20, vend=17, preco_prat=1.20, pessoal=2, rejeit=1, motivo="Aspeto / qualidade", fecho="Sim", entregue=20.40, pag_ok="Sim"),
    dict(num="EX-G02", data=datetime.date(2026, 12, 19), orig="Almoço Cozido à Portuguesa (exemplo)", dest="Bar", prep="Sopa de cozido", forma="Taça de sopa", estado="Confecionado", equiv="Sopa", peso=6, cap=300, custo_prep=18.00, ate=datetime.date(2026, 12, 20), aut="Mateus Freire", rec_por="Cecília", receb=20, vend=16, pessoal=2, rejeit=2, motivo="Fim do prazo", fecho="Sim", entregue=16.00, pag_ok="Sim"),
    dict(num="EX-G03", data=datetime.date(2026, 12, 15), orig="Coffee Break (exemplo)", dest="Outro evento", dest_cod="Jantar de Gala (exemplo)", prep="Mini quiches", forma="Canapé no welcome drink", estado="Congelado", equiv="Snack", peso=1.5, cap=30, custo_prep=9.00, ate=datetime.date(2026, 12, 20), aut="Mateus Freire", rec_por="Rosa Almeida", receb=50, vend=46, rejeit=4, motivo="Quebra", fecho="Sim"),
]
for i, d in enumerate(ex_gt, start=2):
    for k, v in d.items():
        gt.cell(row=i, column=GC.index(k) + 1, value=v)

# ---------------- Resumo por Atividade ----------------
rs = wb.create_sheet("Resumo por Atividade"); rs.sheet_properties.tabColor = "375623"
R0 = 4  # primeira linha de dados
GT = "'Guia Transferência'!$"
def gcol(k): return GT + G[k] + ":$" + G[k]
RC = ["atv", "notas", "tipo", "p_prev", "p_pres", "est", "real", "apoio", "receb_ev", "custo", "custo_pp", "doses", "prev_bar",
      "realiz", "cedido", "rejeit", "liq", "receita", "resultado", "guias", "pag"]
Rz = {k: L(i + 1) for i, k in enumerate(RC)}
def rg(expr): return expr.replace("{r}", "\x00").replace("{a}", "\x01").format(**Rz).replace("\x00", "{r}").replace("\x01", "{a}")
def atc(k): return "Atividades!" + A_[k] + "{a}"
res_cols = [
    ("Atividade", 30, None, '=IF(Atividades!A{a}="","",Atividades!A{a})'),
    ("Notas", 24, None, '=IF(A{r}="","",Atividades!B{a}&"")'),
    ("Tipo", 16, None, '=IF(A{r}="","",Atividades!C{a}&"")'),
    ("Pessoas previstas", 9, INT, '=IF(OR(A{r}="",' + atc("p_prev") + '=""),"",' + atc("p_prev") + ')'),
    ("Pessoas que estiveram", 9, INT, '=IF(OR(A{r}="",' + atc("p_pres") + '=""),"",' + atc("p_pres") + ')'),
    ("Custo estimado (requisições)", 12, EUR, '=IF(A{r}="","",SUMIFS(Requisições!$K:$K,Requisições!$C:$C,A{r}))'),
    ("Custo real (requisições)", 12, EUR, '=IF(A{r}="","",SUMIFS(Requisições!$R:$R,Requisições!$C:$C,A{r}))'),
    ("Matérias-primas de apoio", 11, EUR, '=IF(A{r}="","",SUMIFS(\'Guia - Apoio\'!$J:$J,\'Guia - Apoio\'!$C:$C,A{r}))'),
    ("Aproveitamentos recebidos de outros eventos", 12, EUR, '=IF(A{r}="","",SUMIFS(' + gcol("cedido") + ',' + gcol("dest_cod") + ',A{r}))'),
    ("Custo total", 11, EUR, rg('=IF(A{r}="","",{real}{r}+{apoio}{r}+{receb_ev}{r})')),
    ("Custo por pessoa que esteve", 10, EUR, rg('=IF(OR(A{r}="",{p_pres}{r}="",{p_pres}{r}=0),"",{custo}{r}/{p_pres}{r})')),
    ("Doses transferidas", 9, INT, '=IF(A{r}="","",SUMIFS(' + gcol("doses") + ',' + gcol("orig") + ',A{r}))'),
    ("Valor previsto de venda no bar", 11, EUR, '=IF(A{r}="","",SUMIFS(' + gcol("prev") + ',' + gcol("orig") + ',A{r}))'),
    ("Valor realizado no bar", 11, EUR, '=IF(A{r}="","",SUMIFS(' + gcol("realiz") + ',' + gcol("orig") + ',A{r}))'),
    ("Aproveitamentos passados a outros eventos", 12, EUR, '=IF(A{r}="","",SUMIFS(' + gcol("cedido") + ',' + gcol("orig") + ',A{r}))'),
    ("Doses rejeitadas", 9, INT, '=IF(A{r}="","",SUMIFS(' + gcol("rejeit") + ',' + gcol("orig") + ',A{r}))'),
    ("Custo líquido (custo total - realizado - passado)", 13, EUR, rg('=IF(A{r}="","",{custo}{r}-{realiz}{r}-{cedido}{r})')),
    ("Receita do serviço", 11, EUR, '=IF(A{r}="","",N(' + atc("receita") + '))'),
    ("Resultado (receita - custo líquido)", 12, EUR, rg('=IF(A{r}="","",{receita}{r}-{liq}{r})')),
    ("Guias por fechar", 8, INT, '=IF(A{r}="","",COUNTIFS(' + gcol("orig") + ',A{r},' + gcol("fecho") + ',"<>Sim"))'),
    ("Pagamento", 13, None, '=IF(A{r}="","",IF(' + atc("pag_ok") + '="Sim","Confirmado",IF(N(' + atc("receita") + ')=0,"","Por confirmar")))'),
]
rs["A1"] = "Mapa de Custos por Atividade"; fmt_cell(rs["A1"], bold=True, color=TEAL, size=14)
rs["A2"] = "Atualiza-se sozinho a partir das outras folhas. Não preencher."; fmt_cell(rs["A2"], color="595959")
for j, (h, w, num, f) in enumerate(res_cols, start=1):
    c = rs.cell(row=3, column=j, value=h); fmt_cell(c, bold=True, color=WHITE, fill="5B7F8A", align="center", wrap=True); c.border = BOX
    rs.column_dimensions[L(j)].width = w
    for k in range(N):
        r = R0 + k
        cc = rs.cell(row=r, column=j, value=f.format(r=r, a=k + 2)); fmt_cell(cc, num=num); cc.border = BOX
    if num and RC[j - 1] != "custo_pp":
        last = R0 + N - 1
        t = rs.cell(row=R0 + N, column=j, value=f"=SUM({L(j)}{R0}:{L(j)}{last})"); fmt_cell(t, bold=True, num=num, fill=TEAL2); t.border = BOX
# total ao topo, mais visível
rs["E2"] = "Total geral:"; fmt_cell(rs["E2"], bold=True, align="right")
for j in [RC.index(k) + 1 for k in ("real", "apoio", "receb_ev", "custo", "realiz", "cedido", "liq", "receita", "resultado")]:
    c = rs.cell(row=2, column=j, value=f"=SUM({L(j)}{R0}:{L(j)}{R0+N-1})"); fmt_cell(c, bold=True, num=EUR, fill=TEAL2); c.border = BOX
rs.cell(row=R0 + N, column=1, value="TOTAL"); fmt_cell(rs.cell(row=R0 + N, column=1), bold=True, fill=TEAL2)
rs.row_dimensions[3].height = 45; rs.freeze_panes = "B4"
rs.page_setup.orientation = "landscape"; rs.sheet_properties.pageSetUpPr.fitToPage = True
rs.page_setup.fitToWidth = 1; rs.page_setup.fitToHeight = 0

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
c = Rz["resultado"]; cf(rs, f"{c}{R0}:{c}{R0+N-1}", f'AND(ISNUMBER({c}{R0}),{c}{R0}<0)', red)

# ordem das folhas
order = ["Como usar", "Atividades", "Requisições", "Receção", "Guia Transferência", "Guia - Apoio", "Resumo por Atividade", "Produtos", "Equivalências Bar"]
wb._sheets = [wb[n] for n in order]
wb.save(OUT)
print("ok")
