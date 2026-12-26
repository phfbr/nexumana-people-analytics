# Medidas DAX

As 34 medidas do painel, extraídas do próprio arquivo `.pbix`.

## Visão Geral

### Headcount

```dax
VAR UltimoDia = MAX(dCalendario[Date])
RETURN
    CALCULATE(
        DISTINCTCOUNT('BASE INDICADOR'[Matrícula]),
        'BASE INDICADOR'[Situação Agrupada] = "Ativo",
        dCalendario[Date] = UltimoDia
    )
```

### Admissões

```dax
CALCULATE(
    COUNTROWS('BASE INDICADOR'),
    FILTER(
        'BASE INDICADOR',
        EOMONTH('BASE INDICADOR'[Admissão], 0) = 'BASE INDICADOR'[DATA]
    )
)
```

### Desligamentos

```dax
CALCULATE(
    COUNTROWS('BASE INDICADOR'),
    'BASE INDICADOR'[Situação Agrupada] = "Desligado"
)
```

### Headcount Médio

```dax
AVERAGEX(VALUES(dCalendario[Ano-Mês Nº]), [Headcount])
```

### Turnover

```dax
DIVIDE(([Admissões] + [Desligamentos]) / 2, [Headcount Médio])
```

### Idade Média

```dax
VAR UltimoDia = MAX(dCalendario[Date])
RETURN
    CALCULATE(
        AVERAGE('BASE INDICADOR'[IDADE]),
        'BASE INDICADOR'[Situação Agrupada] = "Ativo",
        dCalendario[Date] = UltimoDia
    )
```

## Admissões e Demissões

### Saldo

```dax
[Admissões] - [Desligamentos]
```

### Cor Saldo

```dax
SWITCH(
    TRUE(),
    [Saldo] < 0, "#FF6B5E",
    [Saldo] > 0, "#00F5A0",
    "#F1FAF7"
)
```

### Taxa de Saída

```dax
DIVIDE([Desligamentos], [Headcount Médio])
```

### % das Saídas

```dax
DIVIDE([Desligamentos], CALCULATE([Desligamentos], REMOVEFILTERS('BASE INDICADOR'[Faixa Tempo de Casa], 'BASE INDICADOR'[Faixa Ordem])))
```

## Massa Salarial

### Folha

```dax
VAR UltimoDia = MAX(dCalendario[Date])
RETURN
CALCULATE(
    SUM('BASE INDICADOR'[Salário]),
    'BASE INDICADOR'[Situação Agrupada] = "Ativo",
    dCalendario[Date] = UltimoDia
)
```

### Salário Médio

```dax
DIVIDE([Folha], [Headcount])
```

## PCD

### PCD Base

```dax
CALCULATE([Headcount], 'BASE INDICADOR'[Tip Contrato] <> "Aprendiz")
```

### PCD Ativos

```dax
CALCULATE([PCD Base], 'BASE INDICADOR'[DEFICIENTE] = "Sim") + 0
```

### PCD Cota

```dax
SUMX(
    VALUES('BASE INDICADOR'[Empresa]),
    VAR Total = [PCD Base]
    VAR Pct = SWITCH(TRUE(), Total > 1000, 5, Total > 500, 4, Total > 200, 3, Total >= 100, 2, 0)
    RETURN ROUNDUP(DIVIDE(Total * Pct, 100), 0)
)
```

### PCD Déficit

```dax
SUMX(VALUES('BASE INDICADOR'[Empresa]), MAX([PCD Cota] - [PCD Ativos], 0))
```

### PCD Excedente

```dax
SUMX(VALUES('BASE INDICADOR'[Empresa]), IF([PCD Cota] > 0, MAX([PCD Ativos] - [PCD Cota], 0), 0))
```

### PCD Atingimento

```dax
DIVIDE([PCD Cota] - [PCD Déficit], [PCD Cota])
```

### Cor Déficit PCD

```dax
IF([PCD Déficit] > 0, "#FF6B5E", "#00F5A0")
```

### PCD Atingimento Tabela

```dax
IF(
    ISBLANK([PCD Atingimento]),
    "-",
    FORMAT([PCD Atingimento], "0.0%")
)
```

## Aprendizes

### Aprendiz Base

```dax
CALCULATE([Headcount], 'BASE INDICADOR'[GERA_COTA_APRENDIZ] = "SIM")
```

### Aprendiz Contratados

```dax
CALCULATE([Headcount], 'BASE INDICADOR'[Tip Contrato] = "Aprendiz") + 0
```

### Aprendiz Cota

```dax
SUMX(
    VALUES('BASE INDICADOR'[Filial]),
    VAR Total = [Aprendiz Base]
    RETURN IF(Total >= 7, ROUNDUP(DIVIDE(Total * 5, 100), 0), 0)
)
```

### Aprendiz Déficit

```dax
SUMX(VALUES('BASE INDICADOR'[Filial]), MAX([Aprendiz Cota] - [Aprendiz Contratados], 0))
```

### Aprendiz Excedente

```dax
SUMX(VALUES('BASE INDICADOR'[Filial]), IF([Aprendiz Cota] > 0, MAX([Aprendiz Contratados] - [Aprendiz Cota], 0), 0))
```

### Aprendiz Atingimento

```dax
DIVIDE([Aprendiz Cota] - [Aprendiz Déficit], [Aprendiz Cota])
```

### Cor Déficit Aprendiz

```dax
IF([Aprendiz Déficit] > 0, "#FF6B5E", "#00F5A0")
```

### Aprendiz Atingimento Tabela

```dax
IF(ISBLANK([Aprendiz Atingimento]), "-", FORMAT([Aprendiz Atingimento], "0.0%"))
```

## Treinamento

### Conclusão Código de Conduta

```dax
DIVIDE(CALCULATE([Headcount], 'BASE INDICADOR'[Código de Conduta] = "Sim"), [Headcount])
```

### Conclusão Anticorrupção

```dax
DIVIDE(CALCULATE([Headcount], 'BASE INDICADOR'[Anti C e Anti Sub] = "Sim"), [Headcount])
```

### Conclusão Combate ao Assédio

```dax
DIVIDE(CALCULATE([Headcount], 'BASE INDICADOR'[Combate ao Assédio] = "Sim"), [Headcount])
```

### Conclusão Conflito de Interesses

```dax
DIVIDE(CALCULATE([Headcount], 'BASE INDICADOR'[Conflito de Interesse] = "Sim"), [Headcount])
```

### Conclusão Ato e Fato Relevante

```dax
DIVIDE(CALCULATE([Headcount], 'BASE INDICADOR'[Ato e Fato Relevante] = "Sim"), [Headcount])
```

### Conclusão Média

```dax
DIVIDE([Conclusão Código de Conduta] + [Conclusão Anticorrupção] + [Conclusão Combate ao Assédio] + [Conclusão Conflito de Interesses] + [Conclusão Ato e Fato Relevante], 5)
```
