"""Gera a base fictícia do laboratório.

Tudo sai de sementes fixas: todo aluno vê os mesmos números das aulas.
Nenhum dado aqui vem de empresa real.
"""
import os
import random
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

from faker import Faker

HOJE = date(2026, 11, 30)          # "hoje" do laboratório: data de corte para aging e vencidos
INICIO = date(2026, 1, 5)
EMPRESA, CENTRO, MOEDA = "1000", "1010", "BRL"
NOME_EMPRESA = "Metalúrgica Exemplo S.A."

MATERIAIS = [
    # código, descrição, unidade, preço base, faixa de quantidade
    ("MAT-0042", "Luva de proteção", "UN", "12.50", (100, 800)),
    ("MAT-0007", "Óculos de segurança", "UN", "18.90", (50, 300)),
    ("MAT-0015", "Protetor auricular", "UN", "4.20", (200, 1000)),
    ("MAT-0103", "Chapa de aço 2 mm", "KG", "8.75", (500, 5000)),
    ("MAT-0110", "Barra redonda 1/2 pol", "KG", "9.40", (300, 3000)),
    ("MAT-0125", "Tubo de aço carbono", "M", "32.00", (50, 600)),
    ("MAT-0201", "Disco de corte 7 pol", "UN", "11.30", (50, 400)),
    ("MAT-0205", "Eletrodo de solda", "KG", "27.80", (20, 200)),
    ("MAT-0210", "Arame MIG 1,0 mm", "KG", "19.60", (50, 400)),
    ("MAT-0301", "Óleo lubrificante", "L", "24.50", (20, 300)),
    ("MAT-0305", "Graxa industrial", "KG", "38.00", (10, 100)),
    ("MAT-0350", "Parafuso sextavado M10", "CX", "46.00", (10, 120)),
    ("MAT-0355", "Porca M10", "CX", "21.00", (10, 120)),
    ("MAT-0401", "Tinta epóxi cinza", "L", "64.00", (20, 200)),
    ("MAT-0410", "Solvente", "L", "17.50", (20, 200)),
    ("MAT-0502", "Rolamento 6205", "UN", "29.90", (10, 120)),
    ("MAT-0510", "Correia em V", "UN", "45.00", (5, 60)),
    ("MAT-0601", "Embalagem de papelão", "UN", "3.10", (500, 4000)),
]
CONDICOES = {"Z015": 15, "Z030": 30, "Z045": 45, "Z060": 60}
RAMOS = ["Aços", "Distribuidora", "Ferragens", "Suprimentos", "Comercial", "Química", "Embalagens", "Rolamentos", "Ferramentas"]
COMPRADORES = ["A.LIMA", "B.SOUZA", "C.ROCHA", "D.MATOS"]
REQUISITANTES = ["J.PEREIRA", "M.COSTA", "R.ALVES", "T.NUNES", "V.DIAS", "L.MORAES"]


def q2(x):
    return Decimal(x).quantize(Decimal("0.01"), ROUND_HALF_UP)


def proximo_util(d):
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


class Numerador:
    def __init__(self, inicio, largura, reservados=()):
        self.n, self.w, self.res = inicio, largura, set(reservados)

    def __call__(self):
        while str(self.n).zfill(self.w) in self.res:
            self.n += 1
        s = str(self.n).zfill(self.w)
        self.n += 1
        return s


def gerar():
    rnd = random.Random(20260)
    fk = Faker("pt_BR")
    fk.seed_instance(20260)

    T = {k: [] for k in [
        "A_Supplier", "A_PurchaseRequisitionHeader", "A_PurchaseRequisitionItem", "A_PurchaseOrder",
        "A_PurchaseOrderItem", "A_MaterialDocumentHeader", "A_MaterialDocumentItem", "A_SupplierInvoice",
        "A_SuplrInvcItemPurOrdRef", "A_OperationalAcctgDocItemCube"]}

    n_req = Numerador(10000001, 10, {"0010000123"})
    n_po = Numerador(4500001000, 10, {"4500001234"})
    n_gr = Numerador(5000004000, 10, {"5000004567"})
    n_inv = Numerador(5105600000, 10, {"5105600789"})
    n_fi = Numerador(5100000000, 10, {"5100000321"})
    n_pay = Numerador(2000000000, 10, {"2000000555"})
    n_nf = Numerador(1000, 6, {"000123"})

    # ---------- fornecedores ----------
    forn = [("100045", "Fornecedora Alfa Ltda.", "Z030")]
    usados = {"100045"}
    while len(forn) < 24:
        cod = str(100001 + len(forn) * 3)
        if cod in usados:
            continue
        nome = f"{rnd.choice(RAMOS)} {fk.last_name()} {rnd.choice(['Ltda.', 'Ltda.', 'S.A.', 'EIRELI'])}"
        if any(nome == f[1] for f in forn):
            continue
        forn.append((cod, nome, rnd.choice(list(CONDICOES))))
        usados.add(cod)
    mat_forn = {}
    for cod, nome, cond in forn:
        mat_forn[cod] = rnd.sample(MATERIAIS, rnd.randint(2, 5))
        T["A_Supplier"].append(dict(
            Supplier=cod, SupplierName=nome, SupplierAccountGroup="FORN", TaxNumber1=fk.cnpj(),
            PaymentIsBlockedForSupplier=False, CreationDate=date(2019, 1, 2) + timedelta(days=rnd.randint(0, 2000))))
    mat_forn["100045"] = [MATERIAIS[0]] + [m for m in mat_forn["100045"] if m[0] != "MAT-0042"][:2]
    cond_forn = {c: k for c, _, k in forn}
    peso = [6 if c == "100045" else rnd.choice([1, 1, 2, 3, 5]) for c, _, _ in forn]

    faturas = []   # (dict da fatura, data de vencimento, bloqueio)

    def nova_requisicao(dt, itens):
        req = n_req()
        T["A_PurchaseRequisitionHeader"].append(dict(
            PurchaseRequisition=req, PurchaseRequisitionType="NB", PurReqnDescription=itens[0][1]))
        out = []
        for i, (mat, desc, un, preco, qtd) in enumerate(itens):
            it = str((i + 1) * 10)
            T["A_PurchaseRequisitionItem"].append(dict(
                PurchaseRequisition=req, PurchaseRequisitionItem=it, Material=mat, PurchaseRequisitionItemText=desc,
                Plant=CENTRO, CompanyCode=EMPRESA, RequestedQuantity=Decimal(qtd), BaseUnit=un,
                PurchaseRequisitionPrice=q2(preco), PurReqnItemCurrency=MOEDA,
                RequisitionerName=rnd.choice(REQUISITANTES), CreationDate=dt,
                DeliveryDate=dt + timedelta(days=21), PurchasingDocument="", PurchasingDocumentItem=""))
            out.append((req, it))
        return out

    def lancar_fatura(sup, dt_fat, itens_ref, nf=None, desvio=None, bloqueio="", ano="2026", num=None, fi=None):
        """itens_ref: [(po, item, qtd, valor, ref_gr)]"""
        inv = num or n_inv()
        total = sum(v for *_, v, _ in itens_ref) if itens_ref else desvio
        cond = cond_forn[sup]
        venc = dt_fat + timedelta(days=CONDICOES[cond])
        f = dict(SupplierInvoice=inv, FiscalYear=ano, CompanyCode=EMPRESA, DocumentDate=dt_fat,
                 PostingDate=dt_fat, InvoicingParty=sup, SupplierInvoiceIDByInvcgParty=nf or f"NF-{n_nf()}",
                 DocumentCurrency=MOEDA, InvoiceGrossAmount=q2(total), PaymentTerms=cond,
                 DueCalculationBaseDate=dt_fat, PaymentBlockingReason=bloqueio, SupplierInvoiceStatus="5")
        T["A_SupplierInvoice"].append(f)
        for i, (po, it, qtd, val, gr) in enumerate(itens_ref):
            T["A_SuplrInvcItemPurOrdRef"].append(dict(
                SupplierInvoice=inv, FiscalYear=ano, SupplierInvoiceItem=str(i + 1).zfill(6), PurchaseOrder=po,
                PurchaseOrderItem=it, Plant=CENTRO, QuantityInPurchaseOrderUnit=Decimal(qtd),
                PurchaseOrderQuantityUnit=None, SupplierInvoiceItemAmount=q2(val), DocumentCurrency=MOEDA,
                ReferenceDocument=gr[0] if gr else "", ReferenceDocumentFiscalYear=gr[1] if gr else ""))
        doc = fi or n_fi()
        linha = dict(CompanyCode=EMPRESA, FiscalYear=ano, AccountingDocument=doc, AccountingDocumentItem="1",
                     AccountingDocumentType="RE", FinancialAccountType="K", Supplier=sup, PostingDate=dt_fat,
                     DocumentDate=dt_fat, NetDueDate=venc, DebitCreditCode="H",
                     AmountInCompanyCodeCurrency=-q2(total), CompanyCodeCurrency=MOEDA, PaymentTerms=cond,
                     OriginalReferenceDocument=inv + ano, DocumentReferenceID=f["SupplierInvoiceIDByInvcgParty"],
                     ClearingAccountingDocument="", ClearingDate=None)
        T["A_OperationalAcctgDocItemCube"].append(linha)
        faturas.append((f, linha))
        return f, linha

    # ---------- exemplo das aulas (módulo 3): pedido 4500001234 ----------
    d_req, d_po, d_gr, d_fat = date(2026, 3, 2), date(2026, 3, 5), date(2026, 3, 10), date(2026, 3, 13)
    T["A_PurchaseRequisitionHeader"].append(dict(PurchaseRequisition="0010000123", PurchaseRequisitionType="NB",
                                                  PurReqnDescription="Luva de proteção"))
    T["A_PurchaseRequisitionItem"].append(dict(
        PurchaseRequisition="0010000123", PurchaseRequisitionItem="10", Material="MAT-0042",
        PurchaseRequisitionItemText="Luva de proteção", Plant=CENTRO, CompanyCode=EMPRESA,
        RequestedQuantity=Decimal(500), BaseUnit="UN", PurchaseRequisitionPrice=q2("12.50"),
        PurReqnItemCurrency=MOEDA, RequisitionerName="A.LIMA", CreationDate=d_req,
        DeliveryDate=date(2026, 3, 16), PurchasingDocument="4500001234", PurchasingDocumentItem="10"))
    T["A_PurchaseOrder"].append(dict(
        PurchaseOrder="4500001234", CompanyCode=EMPRESA, PurchaseOrderType="NB", Supplier="100045",
        PurchasingOrganization="1000", PurchasingGroup="001", PurchaseOrderDate=d_po, DocumentCurrency=MOEDA,
        PaymentTerms="Z030", CreatedByUser="B.SOUZA", CreationDate=d_po))
    T["A_PurchaseOrderItem"].append(dict(
        PurchaseOrder="4500001234", PurchaseOrderItem="10", Material="MAT-0042",
        PurchaseOrderItemText="Luva de proteção", Plant=CENTRO, OrderQuantity=Decimal(500),
        PurchaseOrderQuantityUnit="UN", NetPriceAmount=q2("12.50"), NetPriceQuantity=Decimal(1),
        DocumentCurrency=MOEDA, PurchaseRequisition="0010000123", PurchaseRequisitionItem="10",
        IsCompletelyDelivered=True, IsFinallyInvoiced=True))
    T["A_MaterialDocumentHeader"].append(dict(
        MaterialDocumentYear="2026", MaterialDocument="5000004567", DocumentDate=d_gr, PostingDate=d_gr,
        MaterialDocumentHeaderText="Entrada pedido 4500001234", CreatedByUser="R.FISCAL"))
    T["A_MaterialDocumentItem"].append(dict(
        MaterialDocumentYear="2026", MaterialDocument="5000004567", MaterialDocumentItem="1", Material="MAT-0042",
        Plant=CENTRO, GoodsMovementType="101", QuantityInEntryUnit=Decimal(500), EntryUnit="UN",
        PurchaseOrder="4500001234", PurchaseOrderItem="10", Supplier="100045",
        GdsMvtExtAmtInCoCodeCrcy=q2("6250"), CompanyCodeCurrency=MOEDA))
    f, linha = lancar_fatura("100045", d_fat, [("4500001234", "10", 500, Decimal("6250"), ("5000004567", "2026"))],
                             nf="NF-000123", num="5105600789", fi="5100000321")
    pagamentos_fixos = {id(linha): ("2000000555", date(2026, 4, 10))}

    # ---------- fluxo gerado ----------
    dias = [INICIO + timedelta(days=i) for i in range((HOJE - INICIO).days + 1)]
    dias = [d for d in dias if d.weekday() < 5]
    abertos_sem_pedido = 0
    for _ in range(420):
        d_po = rnd.choice(dias)
        sup = rnd.choices([f[0] for f in forn], weights=peso)[0]
        mats = rnd.sample(mat_forn[sup], min(len(mat_forn[sup]), rnd.choice([1, 1, 1, 2, 2, 3])))
        itens = []
        for (mat, desc, un, preco, (qa, qb)) in mats:
            qtd = rnd.randint(qa // 10, qb // 10) * 10
            p = q2(Decimal(preco) * Decimal(str(round(rnd.uniform(0.92, 1.10), 3))))
            itens.append((mat, desc, un, p, qtd))
        reqs = nova_requisicao(d_po - timedelta(days=rnd.randint(1, 8)), itens) if rnd.random() < 0.9 else None
        po = n_po()
        T["A_PurchaseOrder"].append(dict(
            PurchaseOrder=po, CompanyCode=EMPRESA, PurchaseOrderType="NB", Supplier=sup,
            PurchasingOrganization="1000", PurchasingGroup=rnd.choice(["001", "002", "003"]),
            PurchaseOrderDate=d_po, DocumentCurrency=MOEDA, PaymentTerms=cond_forn[sup],
            CreatedByUser=rnd.choice(COMPRADORES), CreationDate=d_po))
        lead = rnd.randint(3, 25)
        d_gr = proximo_util(d_po + timedelta(days=lead))
        parcial = rnd.random() < 0.1
        refs = []
        for i, (mat, desc, un, p, qtd) in enumerate(itens):
            it = str((i + 1) * 10)
            if reqs:
                r = [x for x in T["A_PurchaseRequisitionItem"] if (x["PurchaseRequisition"], x["PurchaseRequisitionItem"]) == reqs[i]][0]
                r["PurchasingDocument"], r["PurchasingDocumentItem"] = po, it
            recebido = d_gr <= HOJE
            T["A_PurchaseOrderItem"].append(dict(
                PurchaseOrder=po, PurchaseOrderItem=it, Material=mat, PurchaseOrderItemText=desc, Plant=CENTRO,
                OrderQuantity=Decimal(qtd), PurchaseOrderQuantityUnit=un, NetPriceAmount=p,
                NetPriceQuantity=Decimal(1), DocumentCurrency=MOEDA,
                PurchaseRequisition=reqs[i][0] if reqs else "", PurchaseRequisitionItem=reqs[i][1] if reqs else "",
                IsCompletelyDelivered=recebido and not parcial, IsFinallyInvoiced=False))
            refs.append((it, mat, un, p, qtd))
        if d_gr > HOJE:
            continue                                   # pedido em aberto: nada recebido ainda
        entregas = [(d_gr, 0.6 if parcial else 1.0)]
        if parcial and proximo_util(d_gr + timedelta(days=rnd.randint(5, 20))) <= HOJE:
            entregas.append((proximo_util(d_gr + timedelta(days=rnd.randint(5, 20))), 0.4))
        for d_e, frac in entregas:
            gr = n_gr()
            T["A_MaterialDocumentHeader"].append(dict(
                MaterialDocumentYear="2026", MaterialDocument=gr, DocumentDate=d_e, PostingDate=d_e,
                MaterialDocumentHeaderText=f"Entrada pedido {po}",
                CreatedByUser=rnd.choice(["R.FISCAL", "R.FISCAL", "ALMOX01"])))
            itens_fat = []
            for j, (it, mat, un, p, qtd) in enumerate(refs):
                q = int(round(qtd * frac))
                val = q2(p * q)
                T["A_MaterialDocumentItem"].append(dict(
                    MaterialDocumentYear="2026", MaterialDocument=gr, MaterialDocumentItem=str(j + 1), Material=mat,
                    Plant=CENTRO, GoodsMovementType="101", QuantityInEntryUnit=Decimal(q), EntryUnit=un,
                    PurchaseOrder=po, PurchaseOrderItem=it, Supplier=sup,
                    GdsMvtExtAmtInCoCodeCrcy=val, CompanyCodeCurrency=MOEDA))
                itens_fat.append((po, it, q, val, (gr, "2026")))
            d_fat = proximo_util(d_e + timedelta(days=rnd.choice([0, 1, 2, 3, 5, 8, 12])))
            if d_fat > HOJE or rnd.random() < 0.04:
                continue                               # entrada sem fatura
            bloqueio = ""
            if rnd.random() < 0.035:                   # caso plantado: preço divergente
                k = Decimal(str(round(rnd.uniform(1.05, 1.15), 3)))
                itens_fat = [(a, b, c, q2(v * k), g) for (a, b, c, v, g) in itens_fat]
                bloqueio = "R" if rnd.random() < 0.5 else ""
            lancar_fatura(sup, d_fat, itens_fat, bloqueio=bloqueio)
        for x in T["A_PurchaseOrderItem"]:
            if x["PurchaseOrder"] == po:
                x["IsFinallyInvoiced"] = any(r["PurchaseOrder"] == po for r in T["A_SuplrInvcItemPurOrdRef"])

    # requisições ainda sem pedido
    for _ in range(25):
        mat, desc, un, preco, (qa, qb) = rnd.choice(MATERIAIS)
        nova_requisicao(rnd.choice(dias[-40:]), [(mat, desc, un, q2(preco), rnd.randint(qa // 10, qb // 10) * 10)])

    # caso plantado: faturas sem pedido (serviços lançados direto)
    for _ in range(7):
        sup = rnd.choice(forn)[0]
        lancar_fatura(sup, rnd.choice(dias[:-10]), [], desvio=Decimal(rnd.randint(80, 900)) * 10)

    # caso plantado: mesma nota lançada duas vezes
    candidatas = [fl for fl in faturas if fl[0]["PaymentBlockingReason"] == "" and fl[1]["NetDueDate"] < HOJE - timedelta(days=40)
                  and fl[0]["SupplierInvoice"] != "5105600789"]
    for f0, l0 in rnd.sample(candidatas, 4):
        itens0 = [r for r in T["A_SuplrInvcItemPurOrdRef"] if r["SupplierInvoice"] == f0["SupplierInvoice"]]
        d2 = proximo_util(f0["DocumentDate"] + timedelta(days=rnd.randint(2, 9)))
        lancar_fatura(f0["InvoicingParty"], d2,
                      [(r["PurchaseOrder"], r["PurchaseOrderItem"], r["QuantityInPurchaseOrderUnit"],
                        r["SupplierInvoiceItemAmount"], (r["ReferenceDocument"], r["ReferenceDocumentFiscalYear"]))
                       for r in itens0], nf=f0["SupplierInvoiceIDByInvcgParty"])

    # unidade do pedido nas referências da fatura
    un_po = {(x["PurchaseOrder"], x["PurchaseOrderItem"]): x["PurchaseOrderQuantityUnit"] for x in T["A_PurchaseOrderItem"]}
    for r in T["A_SuplrInvcItemPurOrdRef"]:
        r["PurchaseOrderQuantityUnit"] = un_po[(r["PurchaseOrder"], r["PurchaseOrderItem"])]

    # ---------- pagamentos (F110 às terças e sextas) ----------
    def corrida(d):
        """última corrida de pagamento (terça ou sexta) até a data d"""
        while d.weekday() not in (1, 4):
            d -= timedelta(days=1)
        return d

    lotes = {}
    for f, l in faturas:
        if id(l) in pagamentos_fixos:
            continue
        if f["PaymentBlockingReason"]:
            continue
        r = rnd.random()
        if r < 0.86:
            d_pag = corrida(l["NetDueDate"])
            while d_pag <= f["PostingDate"]:
                d_pag = corrida(d_pag + timedelta(days=4))
        elif r < 0.95:
            d_pag = corrida(l["NetDueDate"] + timedelta(days=rnd.randint(5, 25)))
        else:
            continue                                   # ficou sem pagar
        if d_pag > HOJE:
            continue
        lotes.setdefault((d_pag, f["InvoicingParty"]), []).append(l)
    for (d_pag, sup), linhas in sorted(lotes.items()):
        doc = n_pay()
        for l in linhas:
            l["ClearingAccountingDocument"], l["ClearingDate"] = doc, d_pag
        T["A_OperationalAcctgDocItemCube"].append(dict(
            CompanyCode=EMPRESA, FiscalYear="2026", AccountingDocument=doc, AccountingDocumentItem="1",
            AccountingDocumentType="KZ", FinancialAccountType="K", Supplier=sup, PostingDate=d_pag,
            DocumentDate=d_pag, NetDueDate=d_pag, DebitCreditCode="S",
            AmountInCompanyCodeCurrency=-sum(l["AmountInCompanyCodeCurrency"] for l in linhas),
            CompanyCodeCurrency=MOEDA, PaymentTerms="", OriginalReferenceDocument="", DocumentReferenceID="F110",
            ClearingAccountingDocument=doc, ClearingDate=d_pag))
    for lid, (doc, d_pag) in pagamentos_fixos.items():
        l = [x for x in T["A_OperationalAcctgDocItemCube"] if id(x) == lid][0]
        l["ClearingAccountingDocument"], l["ClearingDate"] = doc, d_pag
        T["A_OperationalAcctgDocItemCube"].append(dict(
            CompanyCode=EMPRESA, FiscalYear="2026", AccountingDocument=doc, AccountingDocumentItem="1",
            AccountingDocumentType="KZ", FinancialAccountType="K", Supplier="100045", PostingDate=d_pag,
            DocumentDate=d_pag, NetDueDate=d_pag, DebitCreditCode="S", AmountInCompanyCodeCurrency=q2("6250"),
            CompanyCodeCurrency=MOEDA, PaymentTerms="", OriginalReferenceDocument="", DocumentReferenceID="F110",
            ClearingAccountingDocument=doc, ClearingDate=d_pag))

    if os.environ.get("MOCK_CASOS") == "1":
        from .casos import incluir_casos
        incluir_casos(T)

    # ano do documento de compensação e marcas de estorno
    for l in T["A_OperationalAcctgDocItemCube"]:
        l.setdefault("ClearingDocFiscalYear", str(l["ClearingDate"].year) if l["ClearingDate"] else "")
        l.setdefault("IsReversal", False)
        l.setdefault("IsReversed", False)

    # ordena como o SAP devolveria (pela chave)
    from .servicos import SERVICOS
    for srv in SERVICOS.values():
        for nome, e in srv["entidades"].items():
            T[nome].sort(key=lambda r: tuple(str(r[k]) for k in e["chave"]))
    return T


_CACHE = None


def tabelas():
    global _CACHE
    if _CACHE is None:
        _CACHE = gerar()
    return _CACHE
