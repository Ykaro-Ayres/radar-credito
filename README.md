# Radar do crédito

**Quanto as famílias brasileiras têm em atraso, e por quê?** Dashboard interativo com dados do Banco Central, atualizado por um robô no GitHub Actions.

### [Abrir o dashboard](https://ykaro-ayres.github.io/radar-credito/)

![Prévia do dashboard](docs/img/preview.png)

## Principais achados (outubro de 2026)

- As famílias têm cerca de **R$ 289 bilhões** em operações com atraso acima de 90 dias, **34% a mais** em 12 meses. A carteira de crédito cresceu 9% no período.
- Dos R$ 73 bilhões a mais, cerca de R$ 54 bilhões vêm da alta da taxa de inadimplência e R$ 20 bilhões do crescimento da carteira.
- Entre as quatro linhas comparadas, o **crédito pessoal não consignado** foi o que mais piorou: +2,6 p.p., chegando a 11,5%.
- A variação em 12 meses da Selic se parece mais com a da inadimplência **5 meses depois** (correlação de 0,86). Correlação não prova causa.

Os textos do dashboard são calculados a partir dos dados, então mudam junto com eles.

## O que dá para explorar

- Seis indicadores e quatro períodos, com transição animada
- Inadimplência por modalidade: crédito pessoal, cartão, veículos e cheque especial
- Defasagem entre Selic e inadimplência, de 0 a 18 meses
- Simulador de cenários: quanto muda, em reais, se a taxa ou a carteira mudarem

## Como os dados se atualizam

```
GitHub Actions (todo dia, do 24 ao 5, quando saem os dados do mês)
   ├── src/coletar.py → API do Banco Central (SGS) → validação → data/raw/series.csv e docs/data.json
   └── deploy no GitHub Pages
```

O coletor confere meses faltantes, valores fora da faixa e perda de histórico. Se algo falhar, o site continua com os últimos dados válidos.

## Método

| Medida | Como é calculada |
|---|---|
| Valor em atraso | saldo da carteira × taxa de inadimplência (**estimativa**) |
| Efeito da taxa | saldo atual × variação da taxa em 12 meses |
| Efeito da carteira | variação do saldo em 12 meses × taxa anterior |
| Defasagem da Selic | correlação de Pearson entre as variações em 12 meses, deslocando a Selic |

Séries do SGS: 20541, 21084, 21112, 21113, 21114, 21121, 21129, 20740, 4189 e 29034.

**Limites:** os dados são agregados e não permitem prever o risco de um cliente específico. O simulador é uma conta de sensibilidade, não uma previsão. Desde janeiro de 2025 vale a Resolução CMN 4.966, que deixa operações em atraso mais tempo na carteira antes da baixa a prejuízo. Parte da alta vem dessa mudança, como explica o [Banco Central](https://www.bcb.gov.br/content/ri/relatorioinflacao/202509/rpm202509b6p.pdf).

## Rodar localmente

```bash
pip install -r requirements.txt
python src/coletar.py
cd docs && python -m http.server 8000   # abra http://localhost:8000
```

## Tecnologias

Python (requests), JavaScript e SVG sem bibliotecas, GitHub Actions e GitHub Pages.

## Autor

Ykaro Souza, [github.com/Ykaro-Ayres](https://github.com/Ykaro-Ayres)
