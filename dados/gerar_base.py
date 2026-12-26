"""Gera uma base fictícia de RH no formato de retrato mensal (uma linha por pessoa por mês).

Os nomes das colunas seguem uma planilha de RH comum. Todos os valores são inventados e saem de uma semente fixa.
Documentos, contatos, endereço, dados bancários e nome da mãe ficaram de fora de propósito.
"""
import csv
import random
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

random.seed(2026)
SAIDA = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
MESES = [(ano, mes) for ano in (2024, 2025) for mes in range(1, 13)]
QUADRO_INICIAL = 1080
REAJUSTES = {date(2024, 5, 1): 3.8, date(2025, 5, 1): 4.5}

# empresa: (peso no quadro, número de filiais)
EMPRESAS = {"NUVEXA": (32, 48), "KAVORA": (23, 34), "ZAVIRA": (13, 20), "TORVIX": (8, 12), "LUMEXA": (7, 10),
            "AXORA": (6, 9), "VELORA": (5, 7), "BRAVIX": (3, 5), "ZENTRI": (2, 3), "MOVIRA": (1, 2)}
BUS = {"Litoral": ("BA", "ES", "SE"), "Planalto": ("GO", "MT", "TO"), "Serra": ("PR", "SC", "RS"),
       "Insumos": ("MG", "MS", "SP"), "Corporativo": ("SP",)}
LOCAIS = ("Loja", "Estoque", "Escritório", "Oficina")
# diretoria: (peso, áreas)
DIRETORIAS = {
    "Vendas Leste": (14, ("Vendas", "Pós-venda")), "Vendas Oeste": (14, ("Vendas", "Pós-venda")),
    "Operações": (17, ("Estoque", "Expedição", "Manutenção")), "Logística": (9, ("Transporte", "Frota")),
    "Suprimentos": (5, ("Compras", "Contratos")), "Finanças": (5, ("Tesouraria", "Contas a Pagar")),
    "Cobrança": (4, ("Crédito", "Cobrança")), "Contabilidade": (4, ("Contabilidade", "Fiscal")),
    "Pessoas": (4, ("Recrutamento", "Folha de Pagamento")), "Tecnologia": (5, ("Sistemas", "Dados", "Suporte")),
    "Marketing": (2, ("Marketing",)), "Jurídico": (2, ("Jurídico",)), "Auditoria": (1, ("Auditoria",)),
    "Qualidade": (3, ("Qualidade",)), "Assistência Técnica": (5, ("Assistência Técnica",)),
    "Planejamento": (2, ("Planejamento",)), "Atendimento": (4, ("Atendimento",)), "Sustentabilidade": (1, ("Meio Ambiente",)),
    "Segurança do Trabalho": (2, ("Segurança do Trabalho",)), "Presidência": (1, ("Gestão Executiva",))}
# grupo: (peso, salário-base, nível de chefia, proporção de mulheres, nome no singular, senioridades)
JPS = ("Júnior", "Pleno", "Sênior")
GRUPOS = {
    "Diretores": (1, 24000, 1, .20, "Diretor(a)", ("",)), "Gerentes": (6, 13000, 2, .24, "Gerente", ("",)),
    "Coordenadores": (6, 8800, 3, .30, "Coordenador(a)", ("",)), "Supervisores": (6, 6600, 4, .27, "Supervisor(a)", ("",)),
    "Especialistas": (5, 7800, 0, .33, "Especialista", ("",)), "Analistas": (18, 5000, 0, .45, "Analista", JPS),
    "Consultores": (20, 5400, 0, .20, "Consultor(a)", JPS), "Técnicos": (6, 3600, 0, .22, "Técnico(a)", ("",)),
    "Assistentes": (14, 2900, 0, .52, "Assistente", ("",)), "Operadores": (12, 2600, 0, .10, "Operador(a)", ("",)),
    "Auxiliares": (4, 2100, 0, .35, "Auxiliar", ("",)), "Aprendizes": (2, 900, 0, .50, "Aprendiz", ("",))}
ORDEM = list(GRUPOS)
FATOR = {"": 1, "Júnior": .8, "Pleno": 1, "Sênior": 1.3}
TREINOS = {"Código de Conduta": .92, "Anti C e Anti Sub": .78, "Combate ao Assédio": .71,
           "Conflito de Interesse": .66, "Ato e Fato Relevante": .61}
SAIDAS = {"Pedido de demissão": (45, ("Nova proposta", "Motivo pessoal", "Mudança de cidade")),
          "Dispensa sem justa causa": (43, ("Desempenho", "Redução de quadro", "Reestruturação")),
          "Término de contrato": (9, ("Fim do prazo",)), "Dispensa por justa causa": (3, ("Conduta",))}
COLUNAS = """DATA;DATA NUM;Empresa;Matrícula;Nome Funcionário;Tip Contrato;Nome Cargo;Sit Atual;Local;Posto Trabalho;Admissão;Salário
C.Custo;Nome C.Custo;Carga Horária;Sexo;Escolaridade;Nascimento;Estado Civil;Cod;Filial;UF;Sindicato;Classificação;Area;Diretoria;Regional
Data Últ Alter Sal;Motivo;% Reaj;Gestor;Demissão;TC Anos;Bate Ponto;Modelo de Trabalho;BU;BP;Grade;IDADE;GERA_COTA_APRENDIZ;MOTIVO DEM
CAUSA DEMISSÃO;COR;DEFICIENTE;TIPO DEFICIÊNCIA;GESTOR 2;GESTOR 3;GESTOR 4;GESTOR 5;Liderança;Tempo de Casa;Situação Agrupada
Hierarquia de Cargos;Span of control;Anti C e Anti Sub;Ato e Fato Relevante;Combate ao Assédio;Conflito de Interesse;Código de Conduta"""
COLUNAS = COLUNAS.replace("\n", ";").split(";")


def sorteia(pesos):
    """Sorteia uma chave de um dicionário cujo valor é o peso ou uma tupla que começa pelo peso."""
    return random.choices(list(pesos), [v[0] if isinstance(v, tuple) else v for v in pesos.values()])[0]


def fim_mes(ano, mes):
    return date(ano + mes // 12, mes % 12 + 1, 1) - timedelta(days=1)


def anos(inicio, fim):
    return (fim - inicio).days / 365.25


def decimal(v):
    return f"{v:.2f}".replace(".", ",")


def criar_filiais():
    filiais, cod = {}, 0
    for emp, (_, qtd) in EMPRESAS.items():
        filiais[emp] = []
        for i in range(qtd):
            cod += 1
            bu = "Corporativo" if i == 0 else random.choice([b for b in BUS if b != "Corporativo"])
            filiais[emp].append(dict(cod=cod, nome=f"Filial {cod:03d}", bu=bu, uf=random.choice(BUS[bu]),
                                     peso=14 if i == 0 else random.uniform(.6, 2.4),
                                     locais=random.sample(LOCAIS, random.randint(2, 4))))
    return filiais


FILIAIS = criar_filiais()


def pessoa(n, admissao, filial=None, grupo=None):
    emp = next(e for e, fs in FILIAIS.items() if filial in fs) if filial else sorteia(EMPRESAS)
    filial = filial or random.choices(FILIAIS[emp], [f["peso"] for f in FILIAIS[emp]])[0]
    grupo, diretoria = grupo or sorteia(GRUPOS), sorteia(DIRETORIAS)
    _, base, nivel, mulheres, titulo, senioridades = GRUPOS[grupo]
    area, senioridade = random.choice(DIRETORIAS[diretoria][1]), random.choice(senioridades)
    aprendiz = grupo == "Aprendizes"
    idade = random.uniform(16, 22) if aprendiz else min(66, max(19, random.gauss(37 + 5 * bool(nivel), 9)))
    if aprendiz:
        admissao = max(admissao, date(MESES[0][0] - 1, 6, 1))
    nascimento = max(admissao, date(*MESES[0], 1)) - timedelta(days=int(idade * 365.25))
    if not aprendiz:
        admissao = max(admissao, nascimento + timedelta(days=int(18.2 * 365.25)))
    pcd = random.random() < .032
    centro = 1000 + list(DIRETORIAS).index(diretoria) * 10 + DIRETORIAS[diretoria][1].index(area)
    superior = {"Superior completo": 70, "Pós-graduação": 30} if nivel in (1, 2) else {"Superior completo": 75, "Superior incompleto": 25}
    medio = {"Ensino médio completo": 75, "Superior incompleto": 20, "Ensino fundamental completo": 5}
    alto = nivel or grupo in ("Especialistas", "Analistas", "Consultores")
    return dict(
        nivel=nivel, admissao=admissao, saida=None, salario=round(base * FATOR[senioridade] * random.uniform(.88, 1.15), -1),
        gestor=None, reajuste=None, nascimento=nascimento, treinos={t: random.random() < p for t, p in TREINOS.items()},
        fixo={"Empresa": emp, "Matrícula": n, "Nome Funcionário": f"Colaborador {n:04d}",
              "Tip Contrato": "Aprendiz" if aprendiz else "Empregado",
              "Nome Cargo": " ".join(filter(None, (titulo, "de", area, senioridade))),
              "Local": f"{random.choice(filial['locais'])} - {filial['nome']}", "Posto Trabalho": f"P{centro}-{ORDEM.index(grupo) + 1:02d}",
              "Admissão": admissao, "C.Custo": centro, "Nome C.Custo": area, "Carga Horária": 120 if aprendiz else 220,
              "Sexo": "Feminino" if random.random() < mulheres else "Masculino",
              "Escolaridade": "Ensino médio incompleto" if aprendiz else sorteia(superior if alto else medio),
              "Nascimento": nascimento, "Estado Civil": "Solteiro" if aprendiz else sorteia({"Solteiro": 45, "Casado": 45, "Divorciado": 10}),
              "Cod": filial["cod"], "Filial": filial["nome"], "UF": filial["uf"], "Sindicato": f"Sindicato fictício {filial['uf']}",
              "Classificação": "Administrativo" if diretoria not in ("Vendas Leste", "Vendas Oeste", "Operações", "Logística") else "Negócio",
              "Area": area, "Diretoria": diretoria, "Regional": f"Regional {filial['bu']} {filial['uf']}",
              "Bate Ponto": "Não" if nivel in (1, 2) else "Sim",
              "Modelo de Trabalho": sorteia({"Presencial": 45, "Híbrido": 45, "Remoto": 10}) if filial["bu"] == "Corporativo" and grupo not in ("Operadores", "Auxiliares", "Aprendizes") else "Presencial",
              "BU": filial["bu"], "BP": f"BP {list(BUS).index(filial['bu']) + 1:02d}", "Grade": 13 - ORDEM.index(grupo),
              "GERA_COTA_APRENDIZ": "NÃO" if aprendiz or nivel in (1, 2) or grupo == "Técnicos" else "SIM",
              "COR": sorteia({"Parda": 45, "Branca": 41, "Preta": 11, "Amarela": 2, "Indígena": 1}),
              "DEFICIENTE": "Sim" if pcd else "Não",
              "TIPO DEFICIÊNCIA": sorteia({"Física": 45, "Auditiva": 25, "Visual": 20, "Intelectual": 10}) if pcd else "",
              "Liderança": "SIM" if nivel else "NÃO", "Hierarquia de Cargos": f"{ORDEM.index(grupo) + 1:02d} - {grupo}"})


def definir_gestores(ativos):
    """Mantém o gestor enquanto ele estiver ativo; senão escolhe outro de nível acima, de preferência na mesma empresa."""
    ids = {id(p) for p in ativos}
    for p in ativos:
        if p["gestor"] is not None and id(p["gestor"]) in ids or p["nivel"] == 1:
            continue
        acima = [g for g in ativos if g["nivel"] and (g["nivel"] < p["nivel"] if p["nivel"] else g["nivel"] > 1)]
        perto = [g for g in acima if g["fixo"]["Empresa"] == p["fixo"]["Empresa"]]
        p["gestor"] = random.choice(perto or acima)


def linha(p, mes, equipe):
    saiu = p["saida"] is not None
    cadeia, g = [], p["gestor"]
    while g is not None:
        cadeia.append(g["fixo"]["Nome Funcionário"]); g = g["gestor"]
    cadeia += [""] * (5 - len(cadeia))
    ref = p["saida"][0] if saiu else mes
    casa = anos(p["admissao"], ref)
    situacao = "7-Desligado" if saiu else sorteia({"1-Ativo": 91, "2-Férias": 6, "3-Afastado": 3})
    reaj = p["reajuste"]
    return p["fixo"] | {t: "Sim" if ok else "Não" for t, ok in p["treinos"].items()} | {
        "DATA": mes, "DATA NUM": mes.month, "Sit Atual": situacao, "Salário": int(p["salario"]),
        "Data Últ Alter Sal": reaj or p["admissao"], "Motivo": "Reajuste anual" if reaj else "Admissão", "% Reaj": decimal(REAJUSTES[reaj] if reaj else 0),
        "Gestor": cadeia[0], "GESTOR 2": cadeia[1], "GESTOR 3": cadeia[2], "GESTOR 4": cadeia[3], "GESTOR 5": cadeia[4],
        "Demissão": p["saida"][0] if saiu else "", "MOTIVO DEM": p["saida"][1] if saiu else "", "CAUSA DEMISSÃO": p["saida"][2] if saiu else "",
        "TC Anos": decimal(casa), "Tempo de Casa": int(casa), "IDADE": int(anos(p["nascimento"], ref)),
        "Situação Agrupada": "Desligado" if saiu else "Ativo", "Span of control": equipe[id(p)] if p["nivel"] else ""}


def main():
    inicio = date(*MESES[0], 1)
    antes = lambda: inicio - timedelta(days=int(random.expovariate(1 / 1350)) + 1)
    ativos = [pessoa(n, antes(), f) for n, f in enumerate((f for fs in FILIAIS.values() for f in fs), 1)]
    while len(ativos) < QUADRO_INICIAL:
        ativos.append(pessoa(len(ativos) + 1, antes()))
    prox, linhas = len(ativos) + 1, []
    for ano, mes in MESES:
        ini, fim = date(ano, mes, 1), fim_mes(ano, mes)
        novos = [pessoa(prox + i, ini + timedelta(days=random.randrange(fim.day))) for i in range(random.randint(13, 23))]
        prox += len(novos)
        # contrato de aprendiz dura no máximo dois anos; quem termina é substituído por outro aprendiz
        vencidos = [p for p in ativos if p["fixo"]["Tip Contrato"] == "Aprendiz" and anos(p["admissao"], fim) >= 1.85]
        for _ in vencidos:
            novos.append(pessoa(prox, fim - timedelta(days=random.randrange(10)), grupo="Aprendizes"))
            prox += 1
        if ini in REAJUSTES:
            for p in ativos:
                p["salario"], p["reajuste"] = round(p["salario"] * (1 + REAJUSTES[ini] / 100), -1), ini
        definir_gestores(ativos + novos)
        saem = vencidos + random.sample([p for p in ativos if p not in vencidos], random.randint(17, 26))
        ficam = [p for p in ativos + novos if p not in saem]
        definir_gestores(ficam)
        equipe = Counter(id(p["gestor"]) for p in ficam if p["gestor"] is not None)
        for p in saem:
            motivo = "Término de contrato" if p["fixo"]["Tip Contrato"] == "Aprendiz" else sorteia(SAIDAS)
            p["saida"] = (ini + timedelta(days=random.randrange(fim.day)), motivo, random.choice(SAIDAS[motivo][1]))
        linhas += [linha(p, fim, equipe) for p in ativos + novos]
        ativos = ficam
    with open(SAIDA / "base_rh_ficticia.csv", "w", newline="", encoding="utf-8-sig") as arq:
        w = csv.DictWriter(arq, COLUNAS, delimiter=";")
        w.writeheader()
        w.writerows(linhas)


if __name__ == "__main__":
    main()
