# Junta vários PDF num só, dando a cada fonte uma etiqueta única.
# (O pdfunite mantém etiquetas iguais, como "DAAAAA+", em fontes diferentes,
#  e alguns leitores, como a Pré-visualização do Mac e do iPhone, trocam as letras.)
# Uso: python3 juntar_pdfs.py saida.pdf entrada1.pdf entrada2.pdf ...
import string
import sys

from pypdf import PdfReader, PdfWriter
from pypdf.generic import DictionaryObject, NameObject

out, ins = sys.argv[1], sys.argv[2:]
w = PdfWriter()
for path in ins:
    for page in PdfReader(path).pages:
        w.add_page(page)

count = 0
def etiqueta():  # AAAAAA, AAAAAB, ...
    global count
    t = "".join(string.ascii_uppercase[(count // 26 ** k) % 26] for k in range(5, -1, -1))
    count += 1
    return t

# Percorre todos os objetos do PDF final: cada fonte (com o seu descritor) recebe uma etiqueta nova.
for obj in list(w._objects):
    if not isinstance(obj, DictionaryObject) or obj.get("/Type") != "/Font":
        continue
    base = str(obj.get("/BaseFont", ""))
    fd0 = obj.get("/FontDescriptor")
    nome = str(fd0.get_object().get("/FontName", "")) if fd0 is not None else ""
    if (len(base) > 8 and base[7] == "+") or (len(nome) > 8 and nome[7] == "+"):  # inclui fontes Type 3
        t = etiqueta()
        if len(base) > 8 and base[7] == "+":
            obj[NameObject("/BaseFont")] = NameObject("/" + t + base[7:])
        for d in [obj] + [x.get_object() for x in obj.get("/DescendantFonts", [])]:
            if d is not obj and "/BaseFont" in d:
                b = str(d["/BaseFont"])
                if len(b) > 8 and b[7] == "+":
                    d[NameObject("/BaseFont")] = NameObject("/" + t + b[7:])
            fd = d.get("/FontDescriptor")
            if fd is not None:
                fd = fd.get_object()
                n = str(fd.get("/FontName", ""))
                if len(n) > 8 and n[7] == "+":
                    fd[NameObject("/FontName")] = NameObject("/" + t + n[7:])
with open(out, "wb") as fh:
    w.write(fh)
print("ok", out, len(w.pages), "páginas")
