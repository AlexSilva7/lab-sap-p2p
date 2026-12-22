"""A API mock: imita a leitura das APIs OData V2 do S/4HANA."""
import base64
import os
import re
from html import escape
from itertools import count
from urllib.parse import quote

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response

from .dados import HOJE, NOME_EMPRESA, tabelas
from .odata import ErroOData, chave_url, filtrar, ordenar, valor_json
from .servicos import SERVICOS

USUARIO = os.environ.get("MOCK_USUARIO", "aluno")
SENHA = os.environ.get("MOCK_SENHA", "sap123")
PREFIXO = "/sap/opu/odata/sap"
# acima deste total, a resposta vem em páginas com __next (python -m mock_s4 --pagina 200)
PAGINA_SERVIDOR = int(os.environ.get("MOCK_PAGINA", "1000"))
# com --falhas, a cada 3 chamadas a primeira devolve 503, para treinar a nova tentativa
FALHAS = os.environ.get("MOCK_FALHAS") == "1"
_chamadas = count()

app = FastAPI(title="API mock do S/4HANA · curso Dados do SAP com Python", docs_url=None, redoc_url=None)


def erro(status, codigo, mensagem):
    return JSONResponse(status_code=status, content={
        "error": {"code": codigo, "message": {"lang": "pt", "value": mensagem}}})


@app.exception_handler(ErroOData)
async def _erro_odata(request, exc):
    return erro(exc.status, exc.codigo, exc.mensagem)


@app.middleware("http")
async def autenticacao(request: Request, call_next):
    if request.url.path.startswith(PREFIXO):
        h = request.headers.get("authorization", "")
        ok = False
        if h.lower().startswith("basic "):
            try:
                u, _, s = base64.b64decode(h[6:]).decode().partition(":")
                ok = (u, s) == (USUARIO, SENHA)
            except Exception:
                ok = False
        if not ok:
            r = erro(401, "/IWFND/CM_CONSUMER/401", "Usuário ou senha inválidos")
            r.headers["WWW-Authenticate"] = 'Basic realm="SAP NetWeaver Application Server (mock)"'
            return r
        if FALHAS and next(_chamadas) % 3 == 0:
            return erro(503, "MOCK/503", "Serviço temporariamente indisponível (falha simulada com --falhas)")
    return await call_next(request)


@app.get("/", response_class=HTMLResponse)
def inicio():
    linhas = []
    for nome, s in SERVICOS.items():
        ents = ", ".join(f"<a href='{PREFIXO}/{nome}/{e}?$top=5&$format=json'>{e}</a>" for e in s["entidades"])
        linhas.append(f"<tr><td><code>{nome}</code></td><td>{escape(s['descricao'])}</td><td>{ents}</td></tr>")
    return f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>API mock do S/4HANA</title>
<style>body{{font-family:system-ui,sans-serif;max-width:1000px;margin:40px auto;padding:0 20px;color:#1b2333}}
code{{background:#eef1f6;padding:2px 6px;border-radius:4px}}table{{border-collapse:collapse;width:100%}}
td,th{{border-bottom:1px solid #dde2ea;padding:8px;text-align:left;vertical-align:top}}</style>
<h1>API mock do S/4HANA está no ar</h1>
<p>Empresa fictícia: <b>{NOME_EMPRESA}</b> (empresa 1000). Dados gerados até {HOJE:%d/%m/%Y}.
Todos os números são inventados.</p>
<p>Usuário <code>{USUARIO}</code> · senha <code>{SENHA}</code> · endereço base <code>http://localhost:8000{PREFIXO}/</code></p>
<table><tr><th>Serviço</th><th>O que tem</th><th>Entidades</th></tr>{''.join(linhas)}</table>
<p>Curso independente, sem vínculo com a SAP SE. SAP e S/4HANA são marcas da SAP SE.</p></html>"""


def _servico(nome):
    if nome not in SERVICOS:
        raise ErroOData(404, "/IWFND/MED/170", f"Serviço '{nome}' não encontrado")
    return SERVICOS[nome]


@app.get(PREFIXO + "/{servico}/")
@app.get(PREFIXO + "/{servico}")
def raiz_servico(servico: str):
    s = _servico(servico)
    return {"d": {"EntitySets": list(s["entidades"])}}


TIPO_EDM = {"s": "Edm.String", "d": "Edm.DateTime", "n": "Edm.Decimal", "b": "Edm.Boolean"}


@app.get(PREFIXO + "/{servico}/$metadata")
def metadata(servico: str):
    s = _servico(servico)
    tipos, sets, assoc = [], [], []
    for nome, e in s["entidades"].items():
        props = "".join(f'<Property Name="{c}" Type="{TIPO_EDM[t]}" Nullable="true"/>' for c, t in e["campos"].items())
        keys = "".join(f'<PropertyRef Name="{k}"/>' for k in e["chave"])
        navs = "".join(f'<NavigationProperty Name="{n}" Relationship="mock.{nome}_{n}" FromRole="From" ToRole="To"/>'
                       for n in e["nav"])
        tipos.append(f'<EntityType Name="{nome}Type"><Key>{keys}</Key>{props}{navs}</EntityType>')
        sets.append(f'<EntitySet Name="{nome}" EntityType="mock.{nome}Type"/>')
    xml = ('<?xml version="1.0" encoding="utf-8"?><edmx:Edmx Version="1.0" '
           'xmlns:edmx="http://schemas.microsoft.com/ado/2007/06/edmx"><edmx:DataServices '
           'xmlns:m="http://schemas.microsoft.com/ado/2007/08/dataservices/metadata" m:DataServiceVersion="2.0">'
           '<Schema Namespace="mock" xmlns="http://schemas.microsoft.com/ado/2008/09/edm">'
           + "".join(tipos) + f'<EntityContainer Name="{servico}_Entities" m:IsDefaultEntityContainer="true">'
           + "".join(sets) + "</EntityContainer></Schema></edmx:DataServices></edmx:Edmx>")
    return Response(xml, media_type="application/xml")


KEY_RE = re.compile(r"^(?P<ent>[A-Za-z_]+)(?:\((?P<key>[^)]*)\))?(?:/(?P<nav>[A-Za-z_]+|\$count))?$")


def _linha(servico, ent_nome, e, row, base, select=None, expand=()):
    uri = f"{base}/{servico}/{chave_url(ent_nome, row, e['chave'])}"
    out = {"__metadata": {"id": uri, "uri": uri, "type": f"{servico}.{ent_nome}Type"}}
    for c, t in e["campos"].items():
        if select and c not in select:
            continue
        out[c] = valor_json(row.get(c), t)
    for nav, (alvo, ligacao) in e["nav"].items():
        if nav in expand:
            ea = SERVICOS[servico]["entidades"][alvo]
            filhos = [r for r in tabelas()[alvo] if all(r[k] == row[k] for k in ligacao)]
            out[nav] = {"results": [_linha(servico, alvo, ea, f, base) for f in filhos]}
        elif not select:
            out[nav] = {"__deferred": {"uri": f"{uri}/{nav}"}}
    return out


@app.get(PREFIXO + "/{servico}/{caminho:path}")
def ler(servico: str, caminho: str, request: Request):
    s = _servico(servico)
    m = KEY_RE.match(caminho)
    if not m or m["ent"] not in s["entidades"]:
        raise ErroOData(404, "/IWFND/MED/170", f"Recurso '{caminho}' não encontrado no serviço {servico}")
    ent_nome = m["ent"]
    e = s["entidades"][ent_nome]
    q = request.query_params
    base = str(request.base_url).rstrip("/") + PREFIXO
    fmt = q.get("$format", "json")
    if fmt != "json":
        raise ErroOData(400, "/IWFND/CM_MGW/004", "A mock só responde em JSON: use $format=json")
    rows = tabelas()[ent_nome]

    if m["key"]:
        partes = {}
        brutos = [p.strip() for p in m["key"].split(",")]
        if len(brutos) == 1 and "=" not in brutos[0]:
            partes[e["chave"][0]] = brutos[0].strip("'")
        else:
            for p in brutos:
                k, _, v = p.partition("=")
                partes[k.strip()] = v.strip().strip("'")
        if set(partes) != set(e["chave"]):
            raise ErroOData(400, "/IWFND/CM_MGW/004", f"Chave inválida. A chave de {ent_nome} é: {', '.join(e['chave'])}")
        achados = [r for r in rows if all(str(r[k]) == v for k, v in partes.items())]
        if not achados:
            raise ErroOData(404, "/IWBEP/CM_MGW_RT/020", f"Registro não encontrado: {m['key']}")
        row = achados[0]
        if m["nav"]:
            if m["nav"] not in e["nav"]:
                raise ErroOData(404, "/IWFND/MED/170", f"Navegação '{m['nav']}' não existe em {ent_nome}")
            ent_nome, ligacao = e["nav"][m["nav"]]
            e = s["entidades"][ent_nome]
            rows = [r for r in tabelas()[ent_nome] if all(r[k] == row[k] for k in ligacao)]
        else:
            select = [c.strip() for c in q.get("$select", "").split(",") if c.strip()]
            expand = [c.strip() for c in q.get("$expand", "").split(",") if c.strip()]
            return {"d": _linha(servico, ent_nome, e, row, base, select, expand)}

    campos = e["campos"]
    rows = filtrar(rows, q.get("$filter"), campos)
    if m["nav"] == "$count":
        return PlainTextResponse(str(len(rows)))
    rows = ordenar(rows, q.get("$orderby"), campos)
    total = len(rows)
    try:
        skip = int(q.get("$skip", 0))
        top = int(q["$top"]) if "$top" in q else None
    except ValueError:
        raise ErroOData(400, "/IWFND/CM_MGW/004", "$top e $skip precisam ser números inteiros")
    fim = len(rows) if top is None else min(skip + top, len(rows))
    proximo = None
    if fim - skip > PAGINA_SERVIDOR:
        fim = skip + PAGINA_SERVIDOR
        params = dict(q)
        params["$skip"] = str(fim)
        if top is not None:
            params["$top"] = str(top - PAGINA_SERVIDOR)
        proximo = f"{base}/{servico}/{caminho}?" + "&".join(f"{k}={quote(v)}" for k, v in params.items())
    pagina = rows[skip:fim]
    select = [c.strip() for c in q.get("$select", "").split(",") if c.strip()]
    for c in select:
        if c not in campos:
            raise ErroOData(400, "SY/530", f"Propriedade '{c}' não existe nesta entidade")
    expand = [c.strip() for c in q.get("$expand", "").split(",") if c.strip()]
    for c in expand:
        if c not in e["nav"]:
            raise ErroOData(400, "SY/530", f"Navegação '{c}' não existe em {ent_nome}")
    d = {"results": [_linha(servico, ent_nome, e, r, base, select, expand) for r in pagina]}
    if q.get("$inlinecount") == "allpages":
        d["__count"] = str(total)
    if proximo:
        d["__next"] = proximo
    return {"d": d}
