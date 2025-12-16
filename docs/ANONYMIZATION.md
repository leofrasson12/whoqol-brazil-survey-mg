# Política de dados públicos e desidentificação

Este repositório foi estruturado para permitir **reprodutibilidade científica** sem publicar identificadores diretos.

## O que é publicado em `data_public/`
- Bases **desidentificadas** necessárias para reproduzir as análises estatísticas e as figuras/tabelas do notebook.
- A versão recomendada para GitHub é `dataset_analise_whoqol_v8_public_MIN.csv` (menor superfície de reidentificação).

## O que NÃO deve ser publicado
- Arquivos brutos de coleta (ex.: export do Google Forms com timestamp, nome/contato, etc.).
- Qualquer tabela de mapeamento de IDs (`anon_id_map_PRIVATE_DO_NOT_COMMIT.csv`), pois reverte a pseudonimização.
- Qualquer campo com identificadores diretos (ex.: nome, documento, endereço, data de nascimento completa, coordenadas).

## Estratégias aplicadas (resumo)
1. **Remoção de identificadores diretos** (campos textuais e datas exatas).
2. **Pseudonimização** (uso de `pid` estável apenas para merge interno).
3. **Generalização/agrupamento** de quase-identificadores (ex.: categorias raras em cor/etnia, escolaridade, renda, ocupação).
4. **Microagregação (k=5)** para variáveis contínuas com potencial de unicidade (ex.: idade e escores), seguida de recomputação de z-scores.

## Checklist antes do push
- [ ] Confirmar que `data_private/` não está sendo rastreada pelo Git.
- [ ] Verificar se o commit não inclui colunas com textos livres (ex.: “outros: ____”).
- [ ] Verificar células raras em tabelas (ex.: contagens < 5) e agrupar se necessário.
- [ ] Usar a base `*_MIN.csv` por padrão no repositório público.
