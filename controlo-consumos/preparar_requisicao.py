"""Prepara o Excel da requisição (Ficha Técnica) para gerar as folhas em papel.

Uso: python3 preparar_requisicao.py "<requisição.xlsx>" "<saída.xlsx>"

A ficha técnica fica igual. Acrescenta:
  Preencher                  - os poucos dados que faltam (amarelo)
  Receção (imprimir)         - Registo de Receção com os produtos da requisição
  Guia frente (imprimir)     - Guia de Transferência, cabeçalho preenchido
  Contas finais (imprimir)   - verso da guia: almoços, bar e contas finais, tudo calculado
"""
import re
import sys
import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as L
from openpyxl.formatting.rule import CellIsRule, FormulaRule

SRC, OUT = sys.argv[1], sys.argv[2]
VAZIO = "--vazio" in sys.argv  # modelo: sem os valores do exemplo
wb = openpyxl.load_workbook(SRC)
ft = wb.worksheets[0]
F = "'" + ft.title.replace("'", "''") + "'!"

TEAL, TEAL2, WHITE, GREY = "1F4E5F", "DDEBEE", "FFFFFF", "6B7B80"
INPUT, CALC = "FFF2CC", "F2F2F2"
GREEN, GREEN2, ORANGE, ORANGE2 = "2E7D32", "D9ECD9", "B5651D", "FBEEE0"
thin = Side(style="thin", color="B9C9CE")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
EUR = '#,##0.00 €;-#,##0.00 €;"–"'
QTY = '#,##0.###;-#,##0.###;"–"'
INT = '0;-0;"–"'
PCT = '0.0%;-0.0%;"–"'
DATE = "dd/mm/yyyy"


def fmt(c, bold=False, color="1D2A30", fill=None, num=None, align=None, wrap=False, size=10, italic=False, border=False):
    c.font = Font(name="Arial", bold=bold, color=color, size=size, italic=italic)
    if fill:
        c.fill = PatternFill("solid", fgColor=fill)
    if num:
        c.number_format = num
    c.alignment = Alignment(horizontal=align, vertical="center", wrap_text=wrap)
    if border:
        c.border = BOX


def put(ws, addr, v, **k):
    ws[addr] = v
    fmt(ws[addr], **k)
    return ws[addr]


def imprimir(ws, altura=1):
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, altura
    ws.print_options.horizontalCentered = True
    ws.page_margins.left = ws.page_margins.right = 0.35
    ws.page_margins.top = ws.page_margins.bottom = 0.45
    ws.sheet_view.showGridLines = False


def cabecalho(ws, titulo, sub, ultima_col):
    put(ws, "A1", "ESCOLA DE COMÉRCIO DE LISBOA · RESTAURANTE PEDAGÓGICO", color=GREY, size=8, bold=True)
    put(ws, "A2", titulo, bold=True, color=TEAL, size=16)
    put(ws, "A3", sub, color=GREY, size=9)
    for j in range(1, ultima_col + 1):
        ws.cell(row=4, column=j).border = Border(top=Side(style="medium", color=TEAL))


# ---------- localizar as células da ficha técnica ----------
def find(label):
    for row in ft.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.strip().lower().startswith(label.lower()):
                return c
    raise SystemExit(f"Não encontrei '{label}' na ficha técnica")


def right_of(label):
    c = find(label)
    for k in range(1, 6):
        v = ft.cell(row=c.row, column=c.column + k)
        if v.value not in (None, ""):
            return F + v.coordinate
    return F + ft.cell(row=c.row, column=c.column + 2).coordinate


hdr, tot = find("Ingredientes"), find("Total Custo")
first, last = hdr.row + 2, tot.row - 1
rows = list(range(first, last + 1))  # todas as linhas da ficha: as vazias ficam em branco
X = {"receita": right_of("NOME DA RECEITA"), "pax": right_of("Encomendas"), "turma": right_of("Turma"),
     "data": right_of("Data aula"), "prof": right_of("Formador"), "H": F + ft.cell(row=tot.row, column=18).coordinate}
a = find("Atividade:")
X["tipo"] = F + ft.cell(row=a.row + 1, column=a.column).coordinate

CARNE = "aba costela vaca frango cachaço entremeada barriga toucinho chispe orelha rabo pernil bacon chouriço morcela farinheira carne porco borrego peru pato coelho novilho vitela febra lombo".split()
FRUTA = "couve cenoura nabo batata hortelã coentros cebola alho limão laranja pera maçã salsa tomate alface abóbora pimento curgete beringela espinafre agrião cogumelo banana ananás morango alecrim tomilho louro".split()


def fatura(nome):
    n = nome.lower()
    if any(re.search(r"\b" + k, n) for k in CARNE):
        return "F1"
    if any(re.search(r"\b" + k, n) for k in FRUTA):
        return "F2"
    return "F3"


def nome_limpo(ref):
    x = f'TRIM(IFERROR(LEFT({ref},FIND(" - ",{ref})-1),{ref}))'
    return f'=IF({ref}="","",UPPER(LEFT({x},1))&MID({x},2,200))'


# ============================== Preencher ==============================
pr = wb.create_sheet("Preencher")
pr.sheet_properties.tabColor = "F4B400"
pr.column_dimensions["A"].width = 48
pr.column_dimensions["B"].width = 32
pr.column_dimensions["C"].width = 16
pr.column_dimensions["D"].width = 50
put(pr, "A1", "Preencher só as células amarelas", bold=True, color=TEAL, size=14)
put(pr, "A2", ("Preenche-se por ordem, à medida que as coisas acontecem: 1 requisição → 2 compras → 3 receção → 4 almoço → 5 bar. "
               "As folhas «(imprimir)» e as contas finais preenchem-se sozinhas." + ("" if VAZIO else " Os valores amarelos são do exemplo do cozido.")),
    color=GREY, italic=True, size=9, wrap=True)
pr.merge_cells("A2:D2")
pr.row_dimensions[2].height = 26
P = {}
r = 4


def titulo(t, cor=TEAL):
    global r
    for j in range(1, 5):
        fmt(pr.cell(row=r, column=j), fill=cor)
    put(pr, f"A{r}", t, bold=True, color=WHITE, fill=cor)
    r += 1


def linha(key, rotulo, valor, num=None, calc=False, nota="", col=2):
    global r
    put(pr, f"A{r}", rotulo, border=True)
    c = put(pr, f"{L(col)}{r}", valor, fill=CALC if calc else INPUT, num=num, bold=calc, border=True)
    if nota:
        put(pr, f"D{r}", nota, color=GREY, size=8, wrap=True)
    P[key] = f"Preencher!${L(col)}${r}"
    r += 1


titulo("1 · Requisição · vem da ficha técnica (não mexer)")
linha("atv", "Atividade", f'={X["receita"]}&" "&TEXT({X["data"]},"dd/mm")', calc=True)
linha("tipo", "Tipo", f'=IF({X["tipo"]}="","",UPPER(LEFT({X["tipo"]},1))&LOWER(MID({X["tipo"]},2,100)))', calc=True)
linha("data", "Data da aula / serviço", f'={X["data"]}', DATE, calc=True)
linha("turma", "Turma", f'={X["turma"]}', calc=True)
linha("prof", "Formador(a)", f'=PROPER({X["prof"]})', calc=True)
linha("pax", "Pessoas previstas na requisição", f'={X["pax"]}', INT, calc=True)
linha("H", "H · Requisição prevista (€)", f'={X["H"]}', EUR, calc=True)
r += 1
titulo("2 · Compras · números da requisição e da encomenda")
linha("nreq", "N.º da requisição", "R-118")
linha("nenc", "N.º da encomenda", "E-105")
linha("nguia", "N.º da guia de transferência", "G-031")
linha("drec", "Data de receção das mercadorias", datetime.date(2026, 12, 2), DATE)
r += 1
titulo("3 · Receção das mercadorias · Raquel Ratado")
put(pr, f"A{r}", "Fornecedor", bold=True, fill=TEAL2, border=True)
put(pr, f"B{r}", "N.º da fatura", bold=True, fill=TEAL2, border=True)
put(pr, f"C{r}", "Total € sem IVA", bold=True, fill=TEAL2, border=True)
r += 1
for k, (forn, nf, v) in zip(("1", "2", "3"), (("Talho", "FT A/1203", 112.75), ("Frutaria", "FT 456", 23.90), ("Mercearia", "FT 789", 21.36))):
    put(pr, f"A{r}", forn, fill=INPUT, border=True)
    put(pr, f"B{r}", nf, fill=INPUT, border=True)
    put(pr, f"C{r}", v, fill=INPUT, num=EUR, border=True)
    P["forn" + k], P["nf" + k], P["vf" + k] = (f"Preencher!$A${r}", f"Preencher!$B${r}", f"Preencher!$C${r}")
    if k == "1":
        put(pr, f"D{r}", f"F{k}: carnes e enchidos · F2: frutas e legumes · F3: mercearia", color=GREY, size=8)
    r += 1
linha("eco", "Fica no economato (€): o que veio a mais", 9.32, EUR, col=3, nota="Ex.: pacote de 1 kg quando a requisição pedia 0,5 kg.")
linha("A", "A · Custo real = faturas − economato (€)",
      f'=IF(COUNT({P["vf1"]},{P["vf2"]},{P["vf3"]})>0,N({P["vf1"]})+N({P["vf2"]})+N({P["vf3"]})-N({P["eco"]}),\'Receção (imprimir)\'!$K${9 + len(rows)})',
      EUR, calc=True, col=3, nota="Sem faturas aqui, usa o Registo de Receção; se também não for preenchido, considera-se que chegou tudo como na requisição (A = H).")
r += 1
titulo("4 · Almoço · Rosário recebe o dinheiro, Rosa Bule confirma", GREEN)
put(pr, f"A{r}", "Tipo de pessoa", bold=True, fill=GREEN2, border=True)
put(pr, f"B{r}", "Inscritos", bold=True, fill=GREEN2, border=True)
put(pr, f"C{r}", "Já pagaram", bold=True, fill=GREEN2, border=True)
r += 1
TIPOS = [("al", "Alunos · 8 € (referência 15 €)", 8, 15, 3, 3), ("pf", "Internos, convidados e familiares · 12 € (referência 15 €)", 12, 15, 14, 8),
         ("ex", "Externos à escola · 15 €", 15, 15, 0, 0), ("tk", "Takeaway · 8 € + 0,20 € por caixa (referência 11 €)", 8, 11, 6, 5)]
for k, nome, p, ref, i, pg in TIPOS:
    put(pr, f"A{r}", nome, border=True)
    put(pr, f"B{r}", i, fill=INPUT, num=INT, border=True)
    put(pr, f"C{r}", pg, fill=INPUT, num=INT, border=True)
    P["i_" + k], P["p_" + k] = f"Preencher!$B${r}", f"Preencher!$C${r}"
    r += 1
linha("serv", "Refeições servidas", 23, INT, nota="Quem reservou e não veio não conta.")
put(pr, f"A{r}", "Caixas de takeaway e extras (€): total · já recebido", border=True)
put(pr, f"B{r}", 5.60, fill=INPUT, num=EUR, border=True)
put(pr, f"C{r}", 5.20, fill=INPUT, num=EUR, border=True)
P["ext"], P["ext_r"] = f"Preencher!$B${r}", f"Preencher!$C${r}"
r += 1
linha("cb", "Coffee break: valor da fatura (€), se houver", None, EUR)
r += 1
titulo("5 · Aproveitamento e bar · cozinha e Florinda", ORANGE)
linha("B", "B · Matérias-primas complementares (€)", 4.32, EUR, nota="Compradas ou tiradas do economato/arca para aproveitar os excedentes.")
linha("E", "E · Receita do bar (€)", 33.60, EUR, nota="Só os produtos desta guia.")
linha("Eent", "Valor entregue pelo bar (€)", 33.60, EUR)
linha("F", "F · Valor transferido para outro evento (€)", 0, EUR)
linha("O", "O · Valor de oferta (€), se houver", None, EUR, nota="Informativo, não entra no resultado.")
pr.freeze_panes = "A4"

# ============================== Receção (imprimir) ==============================
rc = wb.create_sheet("Receção (imprimir)")
rc.sheet_properties.tabColor = TEAL
COLS = [("Produto", 36), ("Fatura", 7), ("Qtd\nrequisitada", 10), ("Unid.", 6), ("Valor previsto €\nrequisição", 12), ("Qtd\nrecebida", 10),
        ("Valor faturado €\nsem IVA", 12), ("Diferença €\nfaturado − previsto", 13), ("Fica no\neconomato €", 11), ("Observações", 22), ("Bate\ncerto ✓", 8)]
for j, (_, w) in enumerate(COLS, start=1):
    rc.column_dimensions[L(j)].width = w
cabecalho(rc, "Registo de Receção de Mercadorias", "Confere a fatura com a requisição · vai agrafado à guia da mesma atividade", len(COLS))
info = [("A5", "Atividade", P["atv"], "B5:D5"), ("E5", "N.º requisição", P["nreq"], "F5"), ("G5", "N.º encomenda", P["nenc"], "H5"),
        ("I5", "Data", P["drec"], "J5"), ("A6", "Faturas", None, None)]
for addr, lbl, ref, rng in info:
    put(rc, addr, lbl, bold=True, color=TEAL, size=9)
    if ref:
        c0 = rng.split(":")[0]
        put(rc, c0, f"={ref}", bold=True, num=DATE if lbl == "Data" else None)
        rc[c0].alignment = Alignment(vertical="center", shrink_to_fit=True)
        if ":" in rng:
            rc.merge_cells(rng)
rc["B6"] = f'="F1 "&{P["forn1"]}&" n.º "&{P["nf1"]}&"     F2 "&{P["forn2"]}&" n.º "&{P["nf2"]}&"     F3 "&{P["forn3"]}&" n.º "&{P["nf3"]}'
fmt(rc["B6"], size=9)
HR = 8
for j, (t, _) in enumerate(COLS, start=1):
    fmt(rc.cell(row=HR, column=j, value=t), bold=True, color=WHITE, fill=TEAL, align="center", wrap=True, size=8, border=True)
rc.row_dimensions[HR].height = 28
R0 = HR + 1
for i, fr in enumerate(rows):
    rr = R0 + i
    vals = [nome_limpo(f"{F}C{fr}"), (fatura(str(ft.cell(row=fr, column=3).value)) if ft.cell(row=fr, column=3).value else None), f"={F}K{fr}", f"={F}J{fr}", f"={F}R{fr}"] + [None] * 6
    for j, v in enumerate(vals, start=1):
        fmt(rc.cell(row=rr, column=j, value=v), num={3: QTY, 5: EUR}.get(j), align="center" if j in (2, 4, 11) else None, size=8, border=True)
    rc.cell(row=rr, column=11).value = "☐"
RT = R0 + len(rows)
for j in range(1, 12):
    fmt(rc.cell(row=RT, column=j), bold=True, fill=TEAL2, size=9, border=True, num=EUR)
rc[f"A{RT}"] = "Totais"
rc[f"D{RT}"] = "H"
rc[f"E{RT}"] = f"=SUM(E{R0}:E{RT - 1})"
rc[f"G{RT}"] = f'=IF(COUNT({P["vf1"]},{P["vf2"]},{P["vf3"]})>0,N({P["vf1"]})+N({P["vf2"]})+N({P["vf3"]}),SUM(G{R0}:G{RT - 1})+SUMIFS(E{R0}:E{RT - 1},G{R0}:G{RT - 1},""))'
rc[f"H{RT}"] = f'=G{RT}-E{RT}'
rc[f"I{RT}"] = f'=IF({P["eco"]}="",SUM(I{R0}:I{RT - 1}),{P["eco"]})'
rc[f"J{RT}"] = "A = faturado − economato"
rc[f"K{RT}"] = f'=G{RT}-N(I{RT})'
rc[f"J{RT}"].alignment = Alignment(horizontal="right", vertical="center")
rs = RT + 2
for col, t, n in (("A", "Receção das matérias-primas", "Raquel Ratado"), ("E", "Responsável pelas compras", ""), ("I", "Arquivo das faturas", "Florinda")):
    put(rc, f"{col}{rs}", t + (f"  ·  {n}" if n else ""), bold=True, color=TEAL, size=9)
    put(rc, f"{col}{rs + 2}", "Nome ____________  Assinatura ____________  Data ______", color=GREY, size=8)
put(rc, f"A{rs + 4}", "O total A passa para a linha A das Contas finais. Linha sem valor faturado: conta como na requisição. Registo por preencher: A = H. Não substitui o registo HACCP de receção.", color=GREY, size=8, italic=True)
rc.freeze_panes = f"A{R0}"
imprimir(rc)

# ============================== Guia frente (imprimir) ==============================
gf = wb.create_sheet("Guia frente (imprimir)")
gf.sheet_properties.tabColor = TEAL
GC = [("Produto / preparação", 24), ("Estado\nfresco / confecionado", 13), ("Conservação\nrefrig. / congel. / ambiente", 15), ("Peso\nkg", 7),
      ("Doses", 7), ("Preço de\ntabela €", 9), ("Valor\nprevisto €", 10), ("Doses\nrecebidas", 9), ("Vendidas /\nusadas", 9),
      ("Pessoal", 8), ("Rejeitadas", 9), ("Preço\npraticado €", 10), ("Valor\nrealizado €", 10)]
for j, (_, w) in enumerate(GC, start=1):
    gf.column_dimensions[L(j)].width = w
cabecalho(gf, "Guia de Transferência Interna", "Produção para o bar e aproveitamento de excedentes · cozinha → bar, outro evento ou oferta · FRENTE", len(GC))
put(gf, "K2", "N.º DA GUIA", bold=True, color=TEAL, size=8, align="right")
put(gf, "L2", f"={P['nguia']}", bold=True, size=14, color=TEAL)
info = [("A5", "Data", P["data"], "B5"), ("C5", "Origem", P["atv"], "D5:G5"), ("H5", "Turma", P["turma"], "I5"),
        ("J5", "Prof.", P["prof"], "K5:M5")]
for addr, lbl, ref, rng in info:
    put(gf, addr, lbl, bold=True, color=TEAL, size=9)
    c0 = rng.split(":")[0]
    put(gf, c0, f"={ref}", bold=True, num=DATE if lbl == "Data" else None)
    gf[c0].alignment = Alignment(vertical="center", shrink_to_fit=True)
    if ":" in rng:
        gf.merge_cells(rng)
put(gf, "A6", "Destino:   ☐ Bar     ☐ Outro evento: ____________________     ☐ Oferta, para: ____________________", size=9)
put(gf, "A7", "Serviço de origem:   ☐ Aula     ☐ Almoço pedagógico     ☐ Jantar     ☐ Coffee break     ☐ Bar     ☐ Outro", size=9)
put(gf, "A9", "1 · Produtos transferidos", bold=True, color=TEAL)
put(gf, "H9", "Preenche o destino (bar ou evento)", bold=True, color=ORANGE, size=8)
for j, (t, _) in enumerate(GC, start=1):
    fmt(gf.cell(row=10, column=j, value=t), bold=True, color=WHITE, fill=TEAL if j < 8 else ORANGE, align="center", wrap=True, size=8, border=True)
gf.row_dimensions[10].height = 30
for rr in range(11, 15):
    gf.row_dimensions[rr].height = 22
    for j in range(1, 14):
        fmt(gf.cell(row=rr, column=j), border=True, fill=ORANGE2 if j >= 8 else None)
for j, f in ((5, "=SUM(E11:E14)"), (7, "=SUM(G11:G14)"), (13, "=SUM(M11:M14)")):
    fmt(gf.cell(row=15, column=j, value=None), bold=True, fill=TEAL2, border=True, num=EUR)
put(gf, "A15", "Totais", bold=True, fill=TEAL2, border=True)
put(gf, "A17", "2 · Matérias-primas complementares (só se for preciso juntar alguma coisa)", bold=True, color=ORANGE)
for j, t in enumerate(["Matéria-prima", "Quantidade", "Unid.", "Origem", "", "", "Custo €"], start=1):
    fmt(gf.cell(row=18, column=j, value=t), bold=True, color=WHITE, fill=ORANGE, size=8, border=True, align="center")
gf.merge_cells("D18:F18")
for rr in range(19, 22):
    for j in range(1, 8):
        fmt(gf.cell(row=rr, column=j), border=True)
    gf.merge_cells(f"D{rr}:F{rr}")
gf.merge_cells("A22:F22")
put(gf, "A22", "B · Total das complementares (€)", bold=True, fill=ORANGE2, border=True)
put(gf, "G22", f'=IF({P["B"]}="","",{P["B"]})', bold=True, num=EUR, fill=ORANGE2, border=True)
sig = [("A24", "Cozinha autoriza a saída"), ("E24", "Destino confirma a receção"), ("J24", "Destino: fecho")]
for addr, t in sig:
    put(gf, addr, t, bold=True, color=TEAL, size=9)
    put(gf, addr[0] + "26", "Nome __________  Assinatura __________  Data ____", color=GREY, size=8)
put(gf, "A28", "Só se aproveita o que esteve sempre controlado (nada que tenha estado exposto em buffet ou em sala). Fecho: recebidas = vendidas + pessoal + rejeitadas.",
    color=GREY, size=8, italic=True)
imprimir(gf)

# ============================== Contas finais (imprimir) ==============================
cf = wb.create_sheet("Contas finais (imprimir)")
cf.sheet_properties.tabColor = GREEN
for j, w in enumerate([30, 9, 9, 9, 9, 9, 12, 12, 3, 7, 40, 13], start=1):
    cf.column_dimensions[L(j)].width = w
cabecalho(cf, "Guia de Transferência Interna · VERSO", "Almoços, bar e contas finais · calcula-se sozinho a partir da folha «Preencher»", 12)
put(cf, "K2", f'="Guia "&{P["nguia"]}&" · "&{P["atv"]}', bold=True, color=TEAL, align="right")
cf.merge_cells("K2:L2")

# ---- bloco 8
put(cf, "A5", "8 · Almoços pedagógicos   (Rosário recebe o dinheiro · Rosa Bule confirma os valores)", bold=True, color=GREEN)
H8 = ["Tipo de pessoa", "Preço\npago", "Margem\nda escola", "Inscritos", "Pagaram", "Faltam\npagar", "Valor\nrecebido €", "Margem da\nescola €"]
for j, t in enumerate(H8, start=1):
    fmt(cf.cell(row=6, column=j, value=t), bold=True, color=WHITE, fill=GREEN, align="center", wrap=True, size=8, border=True)
cf.row_dimensions[6].height = 28
nomes = {"al": "Alunos", "pf": "Internos, convidados e familiares", "ex": "Externos à escola", "tk": "Takeaway (+ 0,20 € por caixa)"}
for i, (k, _, p, ref, *_x) in enumerate(TIPOS):
    rr = 7 + i
    vals = [nomes[k], p, ref - p, f"={P['i_' + k]}", f"={P['p_' + k]}", f"=MAX(0,D{rr}-E{rr})", f"=E{rr}*B{rr}", f"=D{rr}*C{rr}"]
    for j, v in enumerate(vals, start=1):
        fmt(cf.cell(row=rr, column=j, value=v), num=EUR if j in (2, 3, 7, 8) else INT, size=9, border=True)
for j, v in enumerate(["Total", None, None, "=SUM(D7:D10)", "=SUM(E7:E10)", "=SUM(F7:F10)", "=SUM(G7:G10)", "=SUM(H7:H10)"], start=1):
    fmt(cf.cell(row=11, column=j, value=v), bold=True, fill=GREEN2, num=EUR if j in (7, 8) else INT, size=9, border=True)
put(cf, "A12", "Preço de referência: 15 € por refeição e 11 € no takeaway (não leva bebidas). A diferença para o preço pago é a margem da escola (P).",
    color=GREEN, size=8, italic=True)
cf.merge_cells("A12:H12")
cf["A12"].alignment = Alignment(wrap_text=True, vertical="center")
cf.row_dimensions[12].height = 24
b8 = [("Refeições servidas", f"={P['serv']}", INT), ("Caixas de takeaway e extras (€)", f"={P['ext']}", EUR),
      ("Valor recebido, com caixas e extras (€)", f"=G11+{P['ext_r']}", EUR), ("Valor por receber (€)", "=G18-G15", EUR),
      ("Coffee break: fatura (€)", f'=IF({P["cb"]}="","",{P["cb"]})', EUR),
      ("D · Total com os pagamentos todos efetuados (€)", f'=IF(N({P["cb"]})>0,{P["cb"]},SUMPRODUCT(D7:D10,B7:B10)+{P["ext"]})', EUR)]
for i, (t, f, n) in enumerate(b8):
    rr = 13 + i
    put(cf, f"A{rr}", t, size=9, bold=t.startswith("D ·"))
    cf.merge_cells(f"A{rr}:F{rr}")
    put(cf, f"G{rr}", f, num=n, bold=True, border=True, fill=GREEN2 if t.startswith("D ·") else None)
put(cf, "A20", "Dinheiro recebido: Rosário  ·  Valores confirmados: Rosa Bule   —   Assinaturas: ______________   ______________", color=GREY, size=8)

# ---- bloco 9
put(cf, "A22", "9 · Receita do bar   (só os produtos desta guia · confirma a Florinda)", bold=True, color=ORANGE)
b9 = [("E · Valor realizado no bar (€)", f"={P['E']}"), ("Valor entregue pelo bar (€)", f"={P['Eent']}"), ("Diferença: entregue − realizado (€)", f"=G24-G23")]
for i, (t, f) in enumerate(b9):
    rr = 23 + i
    put(cf, f"A{rr}", t, size=9)
    cf.merge_cells(f"A{rr}:F{rr}")
    put(cf, f"G{rr}", f, num=EUR, bold=True, border=True)
put(cf, "A27", "Florinda: ______________   Data ________", color=GREY, size=8)

# ---- bloco 10
put(cf, "J5", "10 · Contas finais", bold=True, color=TEAL)
for j, t in ((10, "Linha"), (11, "Descrição"), (12, "Valor")):
    fmt(cf.cell(row=6, column=j, value=t), bold=True, color=WHITE, fill=TEAL, align="center", size=8, border=True)
C = {}
contas = [
    ("H", "Requisição prevista", f"={P['H']}", EUR, None),
    ("A", "Custo real das matérias-primas (faturas − economato)", f"={P['A']}", EUR, None),
    ("A − H", "Desvio orçamental (positivo: acima do previsto)", "=L8-L7", EUR, None),
    ("B", "Matérias-primas complementares", f"={P['B']}", EUR, None),
    ("C", "Custo total de produção = A + B", "=L8+L10", EUR, "tot"),
    ("D", "Receita do serviço, com os pagamentos todos efetuados", "=G18", EUR, None),
    ("R", "Dos quais por receber (já incluído em D)", "=G16", EUR, "info"),
    ("E", "Receita do bar", f"={P['E']}", EUR, None),
    ("F", "Valor transferido para outro evento", f"={P['F']}", EUR, None),
    ("G", "Resultado real = D + E + F − C", "=L12+L14+L15-L11", EUR, "g"),
    ("ME", "Margem de excedente real = G ÷ (D + E + F)", '=IF(L12+L14+L15=0,"",L16/(L12+L14+L15))', PCT, "g"),
    ("O", "Valor de oferta (informativo)", f'=IF({P["O"]}="","",{P["O"]})', EUR, "info"),
    ("C ÷ N", "Custo por refeição servida", f'=IF(N({P["serv"]})=0,"",L11/{P["serv"]})', EUR, "info"),
    (None, "Ao preço de referência: o valor do nosso trabalho", None, None, "ref_h"),
    ("P", "Margem oferecida pela escola", "=H11", EUR, "ref"),
    ("G + P", "Excedente ao preço de referência", "=L16+L21", EUR, "ref_t"),
    ("MR", "Margem de excedente = (G + P) ÷ (D + E + F + P)", '=IF(L12+L14+L15+L21=0,"",L22/(L12+L14+L15+L21))', PCT, "ref_t"),
    ("FC", "Food cost = C ÷ (D + E + F + P)", '=IF(L12+L14+L15+L21=0,"",L11/(L12+L14+L15+L21))', PCT, "ref"),
]
for i, (lt, desc, f, n, kind) in enumerate(contas):
    rr = 7 + i
    if kind == "ref_h":
        for j in (10, 11, 12):
            fmt(cf.cell(row=rr, column=j), fill=ORANGE)
        put(cf, f"J{rr}", desc, bold=True, color=WHITE, fill=ORANGE, size=9)
        continue
    fill = {"tot": TEAL2, "g": GREEN2, "ref": ORANGE2, "ref_t": "F6D9B8"}.get(kind)
    put(cf, f"J{rr}", lt, bold=True, color=WHITE, fill="8FA5AB" if kind == "info" else (ORANGE if kind and kind.startswith("ref") else TEAL), align="center", size=9, border=True)
    put(cf, f"K{rr}", desc, size=9, bold=kind in ("tot", "g", "ref_t"), fill=fill, border=True)
    put(cf, f"L{rr}", f, num=n, size=9, bold=True, fill=fill, border=True)
    C[lt] = f"L{rr}"
put(cf, "J25", "G", bold=True, color=WHITE, fill=GREEN, align="center", size=11, border=True)
put(cf, "K25", "Resultado real · o que fica para a escola, com os pagamentos todos efetuados", bold=True, fill=GREEN2, size=9, border=True, wrap=True)
put(cf, "L25", f"={C['G']}", bold=True, num=EUR, fill=GREEN2, size=12, color=GREEN, border=True)
cf.row_dimensions[25].height = 26
put(cf, "K26", f'=IF({C["FC"]}="","","Avaliação: "&IF({C["FC"]}<=0.35,"Positivo forte",IF({C["FC"]}<=0.5,"Positivo",IF({C["FC"]}<=1,"Positivo fraco",IF({C["FC"]}<=1.4,"Negativo próximo do custo","Muito negativo")))))',
    bold=True, size=11, border=True)
cf.merge_cells("K26:L26")
for txt, col in (("Positivo forte", "63BE7B"), ("Positivo", "A9D08E"), ("Positivo fraco", "C6EFCE"), ("Negativo próximo do custo", "FFE699"), ("Muito negativo", "FF8B8B")):
    cf.conditional_formatting.add("K26", FormulaRule(formula=[f'$K$26="Avaliação: {txt}"'], fill=PatternFill("solid", fgColor=col)))
put(cf, "J27", "Pelo food cost: positivo forte até 35% · positivo 35–50% · positivo fraco 50–100% · negativo próximo do custo 100–140% · muito negativo acima de 140%.",
    color=GREY, size=7, italic=True)
put(cf, "J29", "Coordenação de cozinha: ______________        Catarina, verificado: ______________", color=GREY, size=8)
imprimir(cf)

titulo("6 · Contas finais · automático (folha «Contas finais (imprimir)»)", "8FA5AB")
if VAZIO:
    for row in pr.iter_rows():
        for c in row:
            if c.fill and c.fill.fgColor and c.fill.fgColor.rgb in ("00" + INPUT, "FF" + INPUT, INPUT) and c.column > 1:
                c.value = None

ordem = [ft.title, "Preencher", "Receção (imprimir)", "Guia frente (imprimir)", "Contas finais (imprimir)"]
wb._sheets = [wb[n] for n in ordem] + [x for x in wb.worksheets if x.title not in ordem]
wb.active = 1
wb.save(OUT)
print("ok", OUT, len(rows), "produtos")
