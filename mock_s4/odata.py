"""O pedaço de OData V2 que a mock entende: $filter, $select, $expand, $orderby, $top, $skip, $inlinecount."""
import re
from datetime import date, datetime, timezone
from decimal import Decimal


class ErroOData(Exception):
    def __init__(self, status, codigo, mensagem):
        super().__init__(mensagem)
        self.status, self.codigo, self.mensagem = status, codigo, mensagem


# ---------- $filter ----------
TOKEN = re.compile(r"""
    \s*(?:
      (?P<datetime>datetime'[^']*')
    | (?P<str>'(?:[^']|'')*')
    | (?P<num>-?\d+(?:\.\d+)?[mMdD]?)
    | (?P<par>[(),])
    | (?P<id>[A-Za-z_][A-Za-z0-9_/]*)
    )""", re.X)

OPS = {"eq", "ne", "gt", "ge", "lt", "le"}
FUNCS = {"substringof", "startswith", "endswith", "tolower", "toupper"}


def tokens(s):
    pos, out = 0, []
    s = s.strip()
    while pos < len(s):
        m = TOKEN.match(s, pos)
        if not m or m.end() == pos:
            raise ErroOData(400, "SY/530", f"Erro de sintaxe no $filter perto de: {s[pos:pos + 20]!r}")
        kind = m.lastgroup
        out.append((kind, m.group(kind)))
        pos = m.end()
    return out


class Parser:
    def __init__(self, s, campos):
        self.t, self.i, self.campos = tokens(s), 0, campos

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def take(self, val=None):
        k, v = self.peek()
        if val is not None and v != val:
            raise ErroOData(400, "SY/530", f"Erro de sintaxe no $filter: esperado {val!r}, veio {v!r}")
        self.i += 1
        return k, v

    def parse(self):
        e = self.expr_or()
        if self.i != len(self.t):
            raise ErroOData(400, "SY/530", f"Erro de sintaxe no $filter perto de {self.peek()[1]!r}")
        return e

    def expr_or(self):
        e = self.expr_and()
        while self.peek()[1] == "or":
            self.take()
            e = ("or", e, self.expr_and())
        return e

    def expr_and(self):
        e = self.expr_not()
        while self.peek()[1] == "and":
            self.take()
            e = ("and", e, self.expr_not())
        return e

    def expr_not(self):
        if self.peek()[1] == "not":
            self.take()
            return ("not", self.expr_not())
        return self.expr_cmp()

    def expr_cmp(self):
        a = self.valor()
        if self.peek()[1] in OPS:
            op = self.take()[1]
            return (op, a, self.valor())
        return a

    def valor(self):
        k, v = self.take()
        if v == "(":
            e = self.expr_or()
            self.take(")")
            return e
        if k == "str":
            return ("lit", v[1:-1].replace("''", "'"))
        if k == "datetime":
            txt = v[9:-1]
            try:
                return ("lit", datetime.fromisoformat(txt).date())
            except ValueError:
                raise ErroOData(400, "SY/530", f"Data inválida no $filter: {v}")
        if k == "num":
            return ("lit", Decimal(v.rstrip("mMdD")))
        if k == "id":
            if v in ("true", "false"):
                return ("lit", v == "true")
            if v == "null":
                return ("lit", None)
            if v in FUNCS:
                self.take("(")
                args = [self.expr_or()]
                while self.peek()[1] == ",":
                    self.take()
                    args.append(self.expr_or())
                self.take(")")
                return ("fn", v, args)
            if v not in self.campos:
                raise ErroOData(400, "SY/530", f"Propriedade '{v}' não existe nesta entidade")
            return ("campo", v)
        raise ErroOData(400, "SY/530", f"Erro de sintaxe no $filter perto de {v!r}")


def avaliar(e, row):
    tag = e[0]
    if tag == "lit":
        return e[1]
    if tag == "campo":
        return row.get(e[1])
    if tag == "and":
        return bool(avaliar(e[1], row)) and bool(avaliar(e[2], row))
    if tag == "or":
        return bool(avaliar(e[1], row)) or bool(avaliar(e[2], row))
    if tag == "not":
        return not avaliar(e[1], row)
    if tag == "fn":
        a = [avaliar(x, row) for x in e[2]]
        f = e[1]
        if f == "substringof":
            return str(a[0]).lower() in str(a[1] or "").lower()
        if f == "startswith":
            return str(a[0] or "").startswith(str(a[1]))
        if f == "endswith":
            return str(a[0] or "").endswith(str(a[1]))
        if f == "tolower":
            return str(a[0] or "").lower()
        if f == "toupper":
            return str(a[0] or "").upper()
    a, b = avaliar(e[1], row), avaliar(e[2], row)
    if isinstance(a, Decimal) and isinstance(b, str):
        b = Decimal(b)
    if isinstance(b, Decimal) and isinstance(a, str):
        try:
            a = Decimal(a)
        except Exception:
            b = str(b)
    if tag == "eq":
        return a == b
    if tag == "ne":
        return a != b
    if a is None or b is None:
        return False
    return {"gt": a > b, "ge": a >= b, "lt": a < b, "le": a <= b}[tag]


def filtrar(rows, texto, campos):
    if not texto:
        return rows
    arv = Parser(texto, campos).parse()
    return [r for r in rows if avaliar(arv, r)]


def ordenar(rows, texto, campos):
    if not texto:
        return rows
    for parte in reversed([p.strip() for p in texto.split(",") if p.strip()]):
        nome, *dirc = parte.split()
        if nome not in campos:
            raise ErroOData(400, "SY/530", f"Propriedade '{nome}' não existe nesta entidade")
        desc = bool(dirc) and dirc[0].lower() == "desc"
        rows = sorted(rows, key=lambda r: (r.get(nome) is not None, r.get(nome) if r.get(nome) is not None else ""), reverse=desc)
    return rows


# ---------- formato de resposta (OData V2, JSON "verbose") ----------
def valor_json(v, tipo):
    if v is None:
        return None
    if tipo == "d":
        ms = int(datetime(v.year, v.month, v.day, tzinfo=timezone.utc).timestamp() * 1000)
        return f"/Date({ms})/"
    if tipo == "n":
        return format(v, "f")
    if tipo == "b":
        return bool(v)
    return str(v)


def chave_url(entidade, row, campos_chave):
    if len(campos_chave) == 1:
        return f"{entidade}('{row[campos_chave[0]]}')"
    return entidade + "(" + ",".join(f"{k}='{row[k]}'" for k in campos_chave) + ")"
