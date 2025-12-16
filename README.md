# WHOQOL Brazil Survey – Análise reprodutível (dados desidentificados)

Este repositório contém o pipeline e os produtos de análise (tabelas/figuras) de um estudo transversal exploratório que avalia **qualidade de vida (WHOQOL-BREF)** e fatores sociodemográficos/ocupacionais em **residentes de zona rural** de um município do interior de Minas Gerais (Brasil).  
A estrutura foi planejada para ser **publicável em GitHub** com **dados desidentificados** em `data_public/`, preservando reprodutibilidade.

## Objetivo do estudo (síntese)
Analisar a qualidade de vida de residentes de zona rural e suas associações com variáveis sociodemográficas, condições de saúde, uso de medicamentos e exposições ocupacionais (ex.: carga de trabalho, contato com agrotóxicos), conforme descrito no projeto de pesquisa (ver `docs/` e materiais internos do projeto).

## Estrutura do repositório

```
whoqol-brazil-survey/
├── data_public/                         # Dados desidentificados (publicáveis)
│   ├── dataset_analise_whoqol_v8_public_MIN.csv
│   ├── dataset_analise_whoqol_v8_public.csv
│   ├── whoqol_respostas_public.csv
│   ├── dados_sociodemograficos_engineered_public.xlsx
│   └── dados_sociodemograficos_para_analise_public.xlsx
├── data_private/                        # NÃO versionar (brutos + mapas de ID)
├── notebooks/
│   └── notebook_figuras_tabelas_finais_whoqol_v13_public.ipynb
├── scripts/
│   └── 01_anonymize_public_release.py   # Gera `data_public/` a partir de `data_private/`
├── outputs/
│   ├── figures/
│   └── tables/
├── docs/
│   ├── ANONYMIZATION.md
│   └── gitignore_snippet_for_public_release.txt
├── requirements.txt
├── environment.yml
├── CITATION.cff
├── LICENSE
└── README.md
```

## Política de dados (leia antes de usar)
- **Publicável:** apenas `data_public/` (bases desidentificadas).  
- **Não publicável:** `data_private/` (arquivos brutos e qualquer tabela que reverta pseudonimização, como mapas de ID).  
Detalhes: `docs/ANONYMIZATION.md`.

## Reprodutibilidade: como rodar localmente

### Opção A — Conda (recomendado)
```bash
conda env create -f environment.yml
conda activate whoqol-brazil-survey
python -m ipykernel install --user --name whoqol-brazil-survey --display-name "whoqol-brazil-survey"
jupyter notebook
```

### Opção B — pip/venv
```bash
python -m venv .venv
source .venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
jupyter notebook
```

## Executar as análises
1. Abra `notebooks/notebook_figuras_tabelas_finais_whoqol_v13_public.ipynb`.
2. Garanta que os caminhos de leitura estejam apontando para `data_public/`.
3. Rode todas as células para reproduzir tabelas e figuras (salve em `outputs/` se desejado).

## Atualizar a base pública a partir de dados privados (workflow seguro)
Se você tiver os dados brutos localmente (fora do GitHub):

1. Coloque os brutos em `data_private/` (NÃO versionado).
2. Execute:
```bash
python scripts/01_anonymize_public_release.py
```
3. Confirme que apenas `data_public/` foi atualizado e faça commit somente desses arquivos.

## Ética em pesquisa (contexto)
O projeto segue a **Resolução CNS 466/2012** e prevê participação voluntária com **TCLE/TALE**, com submissão ao Comitê de Ética e Pesquisa da Universidade do Estado de Minas Gerais (UEMG), conforme descrito no projeto de pesquisa.

## Autores (ordem de autoria)
1. Marcela T. G. Aparecido  
2. Gabriel H. P. Vieira  
3. Leonardo Frasson Reis  
4. João V. V. Simão  
5. Policarpo G. da Silva  

> Observação: a ordem acima segue a convenção acordada entre os autores para este repositório e manuscrito.


## Como citar
Veja `CITATION.cff`.

## Licença
- Código: MIT (ver `LICENSE`).  
- Dados: somente a versão desidentificada em `data_public/` é disponibilizada neste repositório; qualquer reuso deve respeitar as condições acordadas no projeto e na submissão ética.
