"""Prepara um Excel de requisição (Ficha Técnica) para o controlo de consumos.

Uso: python3 preparar_requisicao.py "<requisição.xlsx>" "<saída.xlsx>"

Mantém a ficha técnica intacta e acrescenta três folhas, todas ligadas à ficha:
  1. Dados da atividade  - o que vem da ficha + o que falta (amarelo) + previsão do almoço
  2. Registo de Receção  - pronto a imprimir, com os produtos, quantidades e valores previstos
  3. Para o Controlo     - linhas prontas a copiar para o Excel "Controlo de Consumos e Aproveitamento"
"""
import re
import sys
import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as L

SRC, OUT = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(SRC)
ft = wb.worksheets[0]
F = "'" + ft.title.replace("'", "''") + "'!"

TEAL, TEAL2, WHITE = "1F4E5F", "DDEBEE", "FFFFFF"
INPUT, CALC, ORANGE, GREEN = "FFF2CC", "F2F2F2", "B5651D", "2E7D32"
thin = Side(style="thin", color="B9C9CE")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
EUR = '#,##0.00 €;-#,##0.00 €;"-"'
QTY = '#,##0.###;-#,##0.###;"-"'
PCT = '0.0%;-0.0%;"-"'
DATE = "dd/mm/yyyy"


def fmt(c, bold=False, color="1D2A30", fill=None, num=None, align=None, wrap=False, size=10, italic=False):
    c.font = Font(name="Arial", bold=bold, color=color, size=size, italic=italic)
    if fill:
        c.fill = PatternFill("solid", fgColor=fill)
    if num:
        c.number_format = num
    c.alignment = Alignment(horizontal=align, vertical="center", wrap_text=wrap)


# ---------- localizar as células da ficha técnica pelos rótulos ----------
def find(label, col=None):
    for row in ft.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.strip().lower().startswith(label.lower()) and (col is None or c.column == col):
                return c
    raise SystemExit(f"Não encontrei '{label}' na ficha técnica")


def value_right(label):
    c = find(label)
    for k in range(1, 6):
        v = ft.cell(row=c.row, column=c.column + k)
        if v.value not in (None, ""):
            return v.coordinate
    return ft.cell(row=c.row, column=c.column + 2).coordinate


hdr = find("Ingredientes")
tot = find("Total Custo")
real = find("Custo Real")
first, last = hdr.row + 2, tot.row - 1
rows = [r for r in range(first, last + 1) if ft.cell(row=r, column=3).value]
c_receita = value_right("NOME DA RECEITA")
c_pax = value_right("Encomendas")
c_turma = value_right("Turma")
c_data = value_right("Data aula")
c_form = value_right("Formador")
atv_lbl = find("Atividade:")
c_atv = ft.cell(row=atv_lbl.row + 1, column=atv_lbl.column).coordinate
c_H = ft.cell(row=tot.row, column=18).coordinate        # R: preço da encomenda
c_real = ft.cell(row=real.row, column=18).coordinate


# fatura provável de cada produto: F1 talho, F2 frutaria, F3 mercearia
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


# ======================= 1. Dados da atividade =======================
da = wb.create_sheet("Dados da atividade")
da.sheet_properties.tabColor = TEAL
da.column_dimensions["A"].width = 44
da.column_dimensions["B"].width = 34
da.column_dimensions["C"].width = 58
da["A1"] = "Dados da atividade"
fmt(da["A1"], bold=True, color=TEAL, size=14)
da["A2"] = "Cinzento: vem da ficha técnica, não mexer. Amarelo: preencher. Serve a guia, o Registo de Receção e o Excel de controlo."
fmt(da["A2"], color="595959", italic=True)
da.merge_cells("A2:C2")

D = {}
r = 4


def secao(titulo):
    global r
    c = da.cell(row=r, column=1, value=titulo)
    fmt(c, bold=True, color=WHITE, fill=TEAL)
    for j in (2, 3):
        fmt(da.cell(row=r, column=j), fill=TEAL)
    r += 1


def campo(key, rotulo, valor, num=None, entrada=False, nota=""):
    global r
    a = da.cell(row=r, column=1, value=rotulo)
    b = da.cell(row=r, column=2, value=valor)
    c = da.cell(row=r, column=3, value=nota)
    fmt(a)
    fmt(b, fill=INPUT if entrada else CALC, num=num, bold=not entrada)
    fmt(c, color="6B7B80", size=9, wrap=True)
    for x in (a, b, c):
        x.border = BOX
    D[key] = f"'Dados da atividade'!$B${r}"
    r += 1


secao("Da ficha técnica")
campo("receita", "Receita", f"={F}{c_receita}")
campo("data", "Data da aula / serviço", f"={F}{c_data}", DATE)
campo("atv", "Nome da atividade (igual em todo o lado)", f'=IF({F}{c_receita}="","",{F}{c_receita}&" "&TEXT({F}{c_data},"dd/mm"))',
      nota="É este o nome a usar na guia, na receção e no Excel de controlo.")
campo("tipo", "Tipo de atividade", f'=IF({F}{c_atv}="","",UPPER(LEFT({F}{c_atv},1))&LOWER(MID({F}{c_atv},2,100)))')
campo("turma", "Turma", f"={F}{c_turma}")
campo("prof", "Formador(a)", f'=IF({F}{c_form}="","",UPPER(LEFT({F}{c_form},1))&LOWER(MID({F}{c_form},2,1))&MID(PROPER({F}{c_form}),3,100))')
campo("pax", "Pessoas previstas na encomenda", f"={F}{c_pax}", "0")
campo("H", "H · Requisição prevista (€)", f"={F}{c_H}", EUR, nota="Linha H das Contas finais. Vem do total da ficha técnica.")
campo("real10", "Custo real da ficha (com a margem de segurança)", f"={F}{c_real}", EUR, nota="Informativo: é o total da ficha com a margem de segurança.")
campo("nprod", "N.º de produtos requisitados", f'=COUNTA({F}C{first}:C{last})', "0")

r += 1
secao("Para preencher")
campo("nreq", "N.º da requisição", "R-118", entrada=True)
campo("dreq", "Data da requisição", datetime.date(2026, 11, 27), DATE, entrada=True)
campo("nenc", "N.º da encomenda (compras)", "E-105", entrada=True)
campo("nguia", "N.º da guia de transferência (se houver)", "G-031", entrada=True)
campo("resp", "Responsável pelo serviço de restaurante", "Rosa Bule", entrada=True, nota="Confirma os valores do bloco 8.")
campo("caixa", "Recebe o dinheiro", "Rosário", entrada=True)
campo("rec", "Receção das matérias-primas", "Raquel Ratado", entrada=True)
campo("arq", "Arquivo das faturas", "Florinda", entrada=True)
campo("f1", "Fornecedor F1", "Talho", entrada=True)
campo("f2", "Fornecedor F2", "Frutaria", entrada=True)
campo("f3", "Fornecedor F3", "Mercearia", entrada=True)

r += 1
secao("Reservas (do Google Sheet de reservas) e previsão do almoço")
PRECOS = [("al", "Alunos", 8, 15), ("pf", "Internos (professores e colaboradores), convidados e familiares", 12, 15),
          ("ex", "Externos à escola", 15, 15), ("tk", "Takeaway (+ 0,20 € por caixa)", 8, 11)]
RESERVAS = {"al": 3, "pf": 14, "ex": 0, "tk": 6}
h = da.cell(row=r, column=1, value="Tipo de pessoa")
h2 = da.cell(row=r, column=2, value="Reservas")
h3 = da.cell(row=r, column=3, value="Preço pago · preço de referência")
for x in (h, h2, h3):
    fmt(x, bold=True, fill=TEAL2)
    x.border = BOX
r += 1
for k, nome, p, ref in PRECOS:
    campo("i_" + k, nome, RESERVAS[k], "0", entrada=True, nota=f"{p} € · referência {ref} €")
    D["p_" + k], D["ref_" + k] = p, ref
campo("caixas", "Caixas de takeaway e extras previstos (€)", '=' + D["i_tk"] + '*0.2', EUR, entrada=True, nota="0,20 € por caixa; acrescentar outros extras.")
inscr = "+".join(D["i_" + k] for k, *_ in PRECOS)
campo("insc", "Pessoas inscritas", f"={inscr}", "0")
d_prev = "+".join(f'{D["i_" + k]}*{D["p_" + k]}' for k, *_ in PRECOS) + "+" + D["caixas"]
p_prev = "+".join(f'{D["i_" + k]}*{D["ref_" + k] - D["p_" + k]}' for k, *_ in PRECOS)
campo("Dprev", "D previsto · receita com os pagamentos todos efetuados (€)", f"={d_prev}", EUR)
campo("Pprev", "P previsto · margem oferecida pela escola (€)", f"={p_prev}", EUR, nota="Preço de referência − preço pago: 15 € para as refeições, 11 € para o takeaway (sem bebidas).")
campo("Gprev", "Excedente previsto do almoço = D − H (€)", f'={D["Dprev"]}-{D["H"]}', EUR, nota="Sem bar nem transferências: só o almoço.")
campo("FCprev", "Food cost previsto = H ÷ (D + P)", f'=IF({D["Dprev"]}+{D["Pprev"]}=0,"",{D["H"]}/({D["Dprev"]}+{D["Pprev"]}))', PCT,
      nota="Positivo forte até 35% · Positivo 35–50% · Positivo fraco 50–100%.")
campo("CPprev", "Custo previsto por refeição (€)", f'=IF({D["insc"]}=0,"",{D["H"]}/{D["insc"]})', EUR)
da.freeze_panes = "A4"

# ======================= 2. Registo de Receção =======================
rc = wb.create_sheet("Registo de Receção")
rc.sheet_properties.tabColor = "5B7F8A"
COLS = [("Produto", 34), ("Fatura\nF1, F2, F3", 9), ("Qtd\nrequisitada", 11), ("Unid.", 6), ("Valor previsto €\n(requisição)", 13),
        ("Qtd recebida", 11), ("Valor faturado €\nsem IVA", 13), ("Diferença €\nfaturado − previsto", 14),
        ("Fica no economato\n(qtd)", 13), ("Fica no economato\n(€)", 13), ("Bate com a\nrequisição", 11), ("Aviso de preço", 13), ("Observações", 24)]
for j, (_, w) in enumerate(COLS, start=1):
    rc.column_dimensions[L(j)].width = w
rc["A1"] = "Registo de Receção de Mercadorias"
fmt(rc["A1"], bold=True, color=TEAL, size=15)
rc["A2"] = "Escola de Comércio de Lisboa · Restaurante Pedagógico · confere a fatura com a requisição"
fmt(rc["A2"], color="595959")
cab = [("A4", "Atividade", D["atv"]), ("E4", "N.º requisição", D["nreq"]), ("H4", "N.º encomenda", D["nenc"]), ("K4", "N.º guia", D["nguia"]),
       ("A5", "Data da aula", D["data"]), ("E5", "Turma", D["turma"]), ("H5", "Formador(a)", D["prof"]), ("K5", "Receção em", None)]
for addr, lbl, ref in cab:
    c = rc[addr]
    c.value = lbl
    fmt(c, bold=True, color=TEAL, size=9)
    v = rc.cell(row=c.row, column=c.column + 1, value=f"={ref}" if ref else None)
    fmt(v, fill=CALC if ref else INPUT, num=DATE if "Data" in lbl else None, bold=True)
    v.alignment = Alignment(vertical="center", shrink_to_fit=True)
    span = {1: 3, 5: 2, 8: 2, 11: 2}[c.column]
    rc.merge_cells(start_row=c.row, start_column=c.column + 1, end_row=c.row, end_column=c.column + span)
for i, k in enumerate(("f1", "f2", "f3")):
    col = 1 + i * 4
    c = rc.cell(row=6, column=col, value=f"F{i + 1} · fornecedor")
    fmt(c, bold=True, color=TEAL, size=9)
    v = rc.cell(row=6, column=col + 1, value=f"={D[k]}")
    fmt(v, fill=INPUT, bold=True)
    n = rc.cell(row=6, column=col + 2, value=None)
    fmt(n, fill=INPUT)
    rc.cell(row=7, column=col + 2, value="↑ n.º da fatura").font = Font(name="Arial", size=8, color="6B7B80", italic=True)
rc["M7"] = "Amarelo: preencher na receção"
fmt(rc["M7"], color="6B7B80", size=9, italic=True)

HR = 8
for j, (t, _) in enumerate(COLS, start=1):
    c = rc.cell(row=HR, column=j, value=t)
    fmt(c, bold=True, color=WHITE, fill=TEAL, align="center", wrap=True, size=9)
    c.border = BOX
rc.row_dimensions[HR].height = 32
R0 = HR + 1
dv = DataValidation(type="list", formula1='"F1,F2,F3"', allow_blank=True)
rc.add_data_validation(dv)
for i, fr in enumerate(rows):
    rr = R0 + i
    a, b, c_, d_, e, f, g, hh, ii, jj, kk, ll, mm = (f"{L(j)}{rr}" for j in range(1, 14))
    vals = [
        nome_limpo(f"{F}C{fr}"),
        fatura(str(ft.cell(row=fr, column=3).value)),
        f"={F}K{fr}",
        f"={F}J{fr}",
        f"={F}R{fr}",
        None, None,
        f'=IF({g}="","",{g}-{e})',
        None,
        f'=IF(OR({ii}="",{f}="",{f}=0,{g}=""),"",{g}/{f}*{ii})',
        f'=IF({g}="","",IF(ABS({hh})<0.005,"✓","ver"))',
        f'=IF(OR({g}="",{f}="",{f}=0),"",IF({g}/{f}>{F}L{fr}*1.005,"preço subiu",IF({g}/{f}<{F}L{fr}*0.995,"preço desceu","")))',
        None,
    ]
    for j, v in enumerate(vals, start=1):
        c = rc.cell(row=rr, column=j, value=v)
        entrada = j in (2, 6, 7, 9, 13)
        fmt(c, fill=INPUT if entrada else (CALC if j in (8, 10, 11, 12) else None),
            num={3: QTY, 5: EUR, 6: QTY, 7: EUR, 8: EUR, 9: QTY, 10: EUR}.get(j), align="center" if j in (2, 4, 11) else None, size=9)
        c.border = BOX
    dv.add(f"B{rr}")
RT = R0 + len(rows)
tl = [("A", "Totais"), ("E", f"=SUM(E{R0}:E{RT - 1})"), ("G", f"=SUM(G{R0}:G{RT - 1})"), ("H", f'=IF(G{RT}=0,"",G{RT}-E{RT})'),
      ("J", f"=SUM(J{R0}:J{RT - 1})"), ("L", "A = faturado − economato"), ("M", f'=IF(G{RT}=0,"",G{RT}-J{RT})')]
for col in range(1, 14):
    c = rc.cell(row=RT, column=col)
    fmt(c, bold=True, fill=TEAL2, num=EUR, size=9)
    c.border = BOX
for col, v in tl:
    rc[f"{col}{RT}"] = v
rc[f"D{RT}"] = "H"
fmt(rc[f"D{RT}"], bold=True, color=WHITE, fill=TEAL, align="center")
rc[f"L{RT}"].alignment = Alignment(horizontal="right", vertical="center", wrap_text=True)
rc.row_dimensions[RT].height = 26
rc.conditional_formatting.add(f"K{R0}:K{RT - 1}", openpyxl.formatting.rule.CellIsRule(operator="equal", formula=['"ver"'], fill=PatternFill("solid", fgColor="FFE699")))
rc.conditional_formatting.add(f"K{R0}:K{RT - 1}", openpyxl.formatting.rule.CellIsRule(operator="equal", formula=['"✓"'], fill=PatternFill("solid", fgColor="C6EFCE")))

rs = RT + 2
for i, (titulo, ref, txt) in enumerate((("Receção das matérias-primas", D["rec"], "Contei as quantidades e conferi com a requisição e as faturas."),
                                         ("Responsável pelas compras", None, "Verificado contra a nota de encomenda."),
                                         ("Arquivo das faturas", D["arq"], "Faturas recebidas e arquivadas com este registo."))):
    col = 1 + i * 4 + (1 if i else 0)
    c = rc.cell(row=rs, column=col, value=titulo)
    fmt(c, bold=True, color=TEAL)
    n = rc.cell(row=rs, column=col + 2, value=f"={ref}" if ref else None)
    fmt(n, color="5B7F8A", italic=True)
    t = rc.cell(row=rs + 1, column=col, value=txt)
    fmt(t, color="6B7B80", size=8)
    s = rc.cell(row=rs + 3, column=col, value="Nome ____________  Assinatura ____________  Data ________")
    fmt(s, color="6B7B80", size=8)
rc.cell(row=rs + 5, column=1, value="O total A passa para a linha A das Contas finais da guia. O total H é a linha H. Não substitui o registo HACCP de receção.")
fmt(rc.cell(row=rs + 5, column=1), color="6B7B80", size=8, italic=True)
rc.freeze_panes = f"B{R0}"
rc.page_setup.orientation = "landscape"
rc.page_setup.paperSize = rc.PAPERSIZE_A4
rc.sheet_properties.pageSetUpPr.fitToPage = True
rc.page_setup.fitToWidth, rc.page_setup.fitToHeight = 1, 1
rc.print_options.horizontalCentered = True
rc.page_margins.left = rc.page_margins.right = 0.4
rc.page_margins.top = rc.page_margins.bottom = 0.5

# ======================= 3. Para o Controlo =======================
pc = wb.create_sheet("Para o Controlo")
pc.sheet_properties.tabColor = GREEN
pc["A1"] = "Linhas prontas para o Excel «Controlo de Consumos e Aproveitamento»"
fmt(pc["A1"], bold=True, color=TEAL, size=14)
pc["A2"] = ("Como copiar: selecionar as linhas por baixo de cada cabeçalho (sem o cabeçalho), Copiar, e na folha indicada do Excel de controlo "
            "clicar na primeira linha livre, coluna A, e usar Colar especial → Valores. As colunas seguintes o Excel de controlo calcula sozinho.")
fmt(pc["A2"], color="595959", wrap=True)
pc.merge_cells("A2:L2")
pc.row_dimensions[2].height = 30
widths = [30, 12, 30, 18, 30, 14, 12, 12, 12, 13, 13, 12]
for j, w in enumerate(widths, start=1):
    pc.column_dimensions[L(j)].width = w


def bloco(row, titulo, cab, linhas, nums):
    c = pc.cell(row=row, column=1, value=titulo)
    fmt(c, bold=True, color=WHITE, fill=GREEN)
    for j in range(2, len(cab) + 1):
        fmt(pc.cell(row=row, column=j), fill=GREEN)
    for j, t in enumerate(cab, start=1):
        x = pc.cell(row=row + 1, column=j, value=t)
        fmt(x, bold=True, fill=TEAL2, wrap=True, size=9, align="center")
        x.border = BOX
    pc.row_dimensions[row + 1].height = 30
    for i, ln in enumerate(linhas):
        for j, v in enumerate(ln, start=1):
            x = pc.cell(row=row + 2 + i, column=j, value=v)
            fmt(x, num=nums.get(j), size=9)
            x.border = BOX
    return row + 2 + len(linhas) + 1


nxt = bloco(4, "1 · Folha «Atividades» (colunas A a K)",
            ["Atividade", "Notas", "Tipo", "Turma", "Professor / Responsável (produção)", "Responsável pelo serviço de restaurante", "Data",
             "Inscritos: alunos (8 €)", "Inscritos: internos, convidados e familiares (12 €)", "Inscritos: externos (15 €)", "Inscritos: takeaway (8 €)"],
            [[f"={D['atv']}", f'="Requisição "&{D["nreq"]}&": "&{D["receita"]}&", "&{D["pax"]}&" pax"', f"={D['tipo']}", f"={D['turma']}",
              f"={D['prof']}", f"={D['resp']}", f"={D['data']}", f"={D['i_al']}", f"={D['i_pf']}", f"={D['i_ex']}", f"={D['i_tk']}"]],
            {7: DATE})

req_lin = []
for i, fr in enumerate(rows):
    rr = R0 + i
    req_lin.append([f"={D['nreq']}", f"={D['dreq']}", f"={D['atv']}", f"={D['prof']}", f"='Registo de Receção'!A{rr}", f"={F}J{fr}",
                    f"={F}K{fr}", f'="Ao "&{F}J{fr}', f"={F}K{fr}", f"={F}L{fr}", f"={F}R{fr}", f"={D['nenc']}"])
nxt = bloco(nxt, "2 · Folha «Requisições» (colunas A a L)",
            ["N.º requisição", "Data", "Atividade", "Professor", "Produto", "Unidade", "Qtd pedida", "Embalagem", "Embalagens necessárias",
             "Custo unitário previsto (€)", "Custo estimado (€)", "N.º encomenda"], req_lin, {2: DATE, 7: QTY, 9: QTY, 10: EUR, 11: EUR})

rec_lin = []
for i in range(len(rows)):
    rr = R0 + i
    g = f"'Registo de Receção'!G{rr}"
    ok = f'{g}=""'
    forn = f'IF(\'Registo de Receção\'!B{rr}="F1",{D["f1"]},IF(\'Registo de Receção\'!B{rr}="F2",{D["f2"]},{D["f3"]}))'
    nfat = f'IF(\'Registo de Receção\'!B{rr}="F1",\'Registo de Receção\'!$C$6,IF(\'Registo de Receção\'!B{rr}="F2",\'Registo de Receção\'!$G$6,\'Registo de Receção\'!$K$6))'
    rec_lin.append([f'=IF({ok},"",\'Registo de Receção\'!$L$5)', f'=IF({ok},"",{forn})', f'=IF({ok},"",{nfat}&"")', f'=IF({ok},"",{D["nenc"]})',
                    f"=IF({ok},\"\",'Registo de Receção'!A{rr})", f"=IF({ok},\"\",'Registo de Receção'!F{rr})", f'=IF({ok},"",1)',
                    f"=IF({ok},\"\",'Registo de Receção'!D{rr})", f"=IF({ok},\"\",'Registo de Receção'!F{rr})", f"=IF({ok},\"\",{g})"])
bloco(nxt, "3 · Folha «Receção» (colunas A a J) · aparece à medida que se preenche o Registo de Receção",
      ["Data", "Fornecedor", "N.º guia / fatura", "N.º encomenda", "Produto", "Embalagens recebidas", "Conteúdo da embalagem", "Unidade",
       "Qtd recebida", "Valor faturado s/ IVA (€)"], rec_lin, {1: DATE, 6: QTY, 9: QTY, 10: EUR})
pc.freeze_panes = "A4"
for ws_ in (da, pc):
    ws_.page_setup.orientation = "landscape"
    ws_.page_setup.paperSize = ws_.PAPERSIZE_A4
    ws_.sheet_properties.pageSetUpPr.fitToPage = True
    ws_.page_setup.fitToWidth, ws_.page_setup.fitToHeight = 1, 0

ordem = ["Dados da atividade", ft.title, "Registo de Receção", "Para o Controlo"]
wb._sheets = [wb[n] for n in ordem] + [x for x in wb.worksheets if x.title not in ordem]
wb.active = 0
wb.save(OUT)
print("ok", OUT, len(rows), "produtos")
