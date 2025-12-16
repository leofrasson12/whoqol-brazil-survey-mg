# WHOQOL-BREF — Figuras e Tabelas Finais (v13)

Este notebook gera **tabelas e figuras prontas para publicação** a partir do arquivo:

- `data_public/dataset_analise_whoqol_v8_public_MIN.csv` (base analítica consolidada)

Inclui:
- Estatística descritiva (média ± erro-padrão; n e %)
- Consistência interna (alfa de Cronbach) a partir do **arquivo de itens do WHOQOL** (“Instrumento de Avaliação de Qualidade de Vida 2”)
- Associações (qui-quadrado + V de Cramér; correlações de Spearman)
- Regressões OLS com erros robustos (HC3) para os domínios do WHOQOL (cores por domínio)
- Correção para múltiplas comparações (FDR Benjamini–Hochberg)
- Agrupamento de **sistemas de doenças raros** (e, opcionalmente, de medclasses raras)

> Nota: A etapa que antes gerava “skipped” foi corrigida evitando `convert_dtypes()` antes do `statsmodels` e garantindo que colunas `string[python]` sejam convertidas para `object` antes do ajuste.

## Autores (ordem de autoria)
**Marcela T. G. Aparecido**; **Gabriel H. P. Vieira**; **Leonardo Frasson Reis**; **João V. V. Simão**; **Policarpo G. da Silva**.

## Contribuições (CRediT)
Redação do projeto de pesquisa: Marcela T. G. Aparecido; Policarpo G. da Silva. 
Coleta de dados: Marcela T. G. Aparecido; Gabriel H. P. Vieira. 
Metodologia: Marcela T. G. Aparecido; Leonardo Frasson Reis; Policarpo G. da Silva. 
Curadoria de dados: Marcela T. G. Aparecido; João V. V. Simão; Leonardo Frasson Reis. 
Análise formal: Marcela T. G. Aparecido; João V. V. Simão; Leonardo Frasson Reis; Policarpo G. da Silva. 
Redação – rascunho original do artigo: Marcela T. G. Aparecido; João V. V. Simão; Leonardo Frasson Reis; Policarpo G. da Silva. 
Redação – revisão e edição: Marcela T. G. Aparecido; João V. V. Simão; Leonardo Frasson Reis; Policarpo G. da Silva. 
Supervisão: Leonardo Frasson Reis; Policarpo G. da Silva.
