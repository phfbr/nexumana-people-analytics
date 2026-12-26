# Nexumana | People Analytics

Painel de RH em Power BI, com oito páginas: quadro, admissões e demissões, folha, despesas por diretoria, cotas legais, treinamentos obrigatórios e rotatividade.

**Baseado em um projeto real, recriado com dados fictícios.** Empresas, pessoas, salários e a marca Nexumana são inventados. Os números não descrevem nenhuma empresa.

No projeto original, os dados vinham do ERP Senior e eram consolidados com SQL e Excel. Nesta recriação, a fonte é um CSV fictício, tratado no Power Query e modelado no Power BI com DAX.

![Visão Geral](docs/imagens/01-visao-geral.png)

## Páginas

| Página | O que responde |
|---|---|
| Visão Geral | Qual é o tamanho do quadro e como ele se divide por empresa, BU e sexo? |
| [Admissões e Demissões](docs/imagens/02-admissoes-e-demissoes.png) | Quem entra, quem sai e por quê? |
| [Massa Salarial](docs/imagens/03-massa-salarial.png) | Como a folha evolui e qual é o salário médio por nível de cargo? |
| [Headcount e Despesas](docs/imagens/04-headcount-e-despesas.png) | Quanto cada diretoria pesa no quadro e na folha? |
| [Cota de PCD](docs/imagens/05-cota-pcd.png) | Quais empresas estão abaixo da cota? |
| [Cota de Aprendizes](docs/imagens/06-cota-aprendizes.png) | Em quais filiais faltam aprendizes? |
| [Treinamentos Obrigatórios](docs/imagens/07-treinamentos.png) | Quais empresas e diretorias estão atrasadas? |
| [Análise de Rotatividade](docs/imagens/08-rotatividade.png) | Em quais diretorias e com quanto tempo de casa as pessoas saem? |

## Dados

`dados/base_rh_ficticia.csv` tem uma linha por pessoa por mês, de janeiro de 2024 a dezembro de 2025: 25.330 linhas, 59 colunas, 10 empresas e 150 filiais. É gerada por `dados/gerar_base.py`, com semente fixa e só com a biblioteca padrão do Python:

```bash
python dados/gerar_base.py dados
```

## Regras de cálculo

- **Headcount e folha** são a posição do último mês do período filtrado. Somar os meses contaria a mesma pessoa várias vezes.
- **Turnover** é a média entre admissões e desligamentos, dividida pelo headcount médio.
- **Taxa de saída** considera só os desligamentos, divididos pelo headcount médio.
- **Cota de PCD** é calculada por empresa: 2% de 100 a 200 pessoas, 3% até 500, 4% até 1.000 e 5% acima disso. Aprendizes ficam fora da base.
- **Cota de aprendiz** é calculada por filial: 5% das pessoas em funções que geram cota, a partir de 7 pessoas.
- **Déficit** é somado empresa a empresa (ou filial a filial). O excedente de uma não cobre a falta de outra.

As regras de cota são uma simplificação para estudo e não substituem a análise da legislação.

Todas as medidas estão em [`docs/medidas.md`](docs/medidas.md).

## Como abrir

1. Baixe `powerbi/nexumana-people-analytics.pbix` e abra no Power BI Desktop. Os dados já estão dentro do arquivo.
2. Para atualizar, vá em **Transformar dados > Configurações da fonte de dados > Alterar fonte** e aponte para o seu `base_rh_ficticia.csv`.

## Autoria

Painel montado por Pedro Henrique Barbosa no Power BI. A base fictícia, as medidas e os fundos visuais foram feitos com a ajuda do Claude, da Anthropic.

[Portfólio](https://phfbr.github.io/#p-rh) · [LinkedIn](https://www.linkedin.com/in/phfbr/)
