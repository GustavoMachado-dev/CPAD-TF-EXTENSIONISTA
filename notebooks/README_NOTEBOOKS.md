# Notebooks de Análise - CPAD Project

##  Estrutura dos Notebooks

### 1. **diagnostico_ceap.ipynb** 
**Objetivo**: Investigar por que muitos deputados retornam `total_despesas_ceap = 0`

**Conteúdo**:
- Análise quantitativa do problema (% de zeros)
- Testes manuais com diferentes deputados
- Verificação direta da API
- Diagnóstico de possíveis causas

**Quando usar**: Antes de qualquer análise de gastos, para entender a qualidade dos dados CEAP

---

### 2. **analise_proposicoes_detalhada.ipynb** 
**Objetivo**: Análise completa das proposições de saúde (2020-2022)

**Conteúdo**:
- Análise temporal (por ano)
- Análise por tipo de proposição (PL, PEC, etc)
- Palavras-chave relacionadas à pandemia
- Deputados mais produtivos
- Análise de efetividade (taxa de aprovação)
- Exportação de rankings

**Outputs gerados**:
- `analise_proposicoes_ano_*.csv`
- `analise_proposicoes_tipo_*.csv`
- `top_deputados_volume_*.csv`
- `top_deputados_efetividade_*.csv`
- Gráficos PNG

---

### 3. **analise_gastos_ceap.ipynb** 
**Objetivo**: Análise de gastos CEAP e correlação com engajamento

**Conteúdo**:
- Estatísticas descritivas de gastos
- Gastos por partido
- Matriz de correlação (IES vs CEAP)
- Scatter plots bivariados
- Testes de significância estatística
- Segmentação por quartis de IES

**Outputs gerados**:
- `analise_gastos_partido_*.csv`
- `matriz_correlacao_*.csv`
- `gastos_por_quartil_ies_*.csv`
- Gráficos PNG

**Insights esperados**:
- Existe correlação entre engajamento e gastos?
- Partidos com maior IES gastam mais?
- Deputados mais produtivos têm despesas maiores?

---

### 4. **analise_partidos_comparativa.ipynb** 
**Objetivo**: Comparação detalhada entre partidos políticos

**Conteúdo**:
- Ranking de partidos por IES médio
- Análise multidimensional (IES vs Produtividade vs Efetividade)
- Comparação: grandes vs pequenos partidos
- Análise de dispersão interna (homogeneidade)
- Classificação em perfis (clustering simples)

**Outputs gerados**:
- `analise_completa_partidos_*.csv`
- `comparacao_tamanho_partidos_*.csv`
- Gráficos PNG

**Perfis identificados**:
1. Alto Engajamento + Alta Efetividade
2. Alto Engajamento + Baixa Efetividade
3. Baixo Engajamento + Alta Efetividade
4. Baixo Engajamento + Baixa Efetividade

---

### 5. **analise_engajamento_saude.ipynb** (Original) 
**Objetivo**: Pipeline completo de extração e análise inicial

**Conteúdo**:
- Extração de dados via pipeline
- Análise exploratória básica
- Rankings simples
- Visualizações preliminares

**Status**: Mantido para compatibilidade, mas recomenda-se usar os notebooks especializados acima

---

##  Ordem de Execução Recomendada

### Para Diagnóstico:
1. `diagnostico_ceap.ipynb` - Entender problema dos dados CEAP

### Para Análise Completa:
1. `analise_proposicoes_detalhada.ipynb` - Entender as proposições
2. `analise_gastos_ceap.ipynb` - Analisar gastos (se dados disponíveis)
3. `analise_partidos_comparativa.ipynb` - Comparar partidos

---

##  Dados Necessários

Todos os notebooks esperam encontrar em `../Store/`:
- `deputados_engajamento_YYYYMMDD_HHMMSS.csv`
- `proposicoes_saude_YYYYMMDD_HHMMSS.csv`

**Importante**: Ajuste os nomes dos arquivos nos notebooks conforme seus dados extraídos.

---

##  Problemas Conhecidos

### 1. Despesas CEAP Vazias
**Sintoma**: Muitos deputados com `total_despesas_ceap = 0`

**Possíveis causas**:
- Deputados assumiram após 2020
- Não tiveram despesas no período
- Problema na extração (verificar `DeputadoService.obter_despesas_deputado`)
- Rate limiting da API

**Solução**: Execute `diagnostico_ceap.ipynb` para investigar

### 2. Módulo `tqdm` não encontrado
**Solução**: 
```bash
pip install tqdm
```

### 3. Dados desatualizados
**Solução**: Execute novamente o pipeline de extração:
```python
from Pipeline.DataExtractionPipeline import DataExtractionPipeline
pipeline = DataExtractionPipeline(anos=[2020, 2021, 2022], id_legislatura=56)
df_deps, df_props = pipeline.executar_pipeline_completo()
```

---

##  Visualizações Geradas

Cada notebook gera gráficos PNG em `../Store/`:

### Proposições:
- `proposicoes_por_ano.png`
- `proposicoes_por_tipo.png`
- `top_deputados_proposicoes.png`

### Gastos CEAP:
- `distribuicao_gastos_ceap.png`
- `gastos_ceap_por_partido.png`
- `correlacao_engajamento_gastos.png`
- `scatter_engajamento_gastos.png`
- `gastos_por_quartil_ies.png`

### Partidos:
- `ranking_partidos_ies.png`
- `partidos_produtividade_efetividade.png`
- `comparacao_tamanho_partidos.png`

---

##  Alinhamento com RELATORIO.tex

Os notebooks implementam as análises propostas no relatório:

| Seção do Relatório | Notebook Correspondente |
|-------------------|------------------------|
| 2.3 Análise Exploratória | `analise_proposicoes_detalhada.ipynb` |
| 2.4 Verificação de Qualidade | `diagnostico_ceap.ipynb` |
| Objetivo 1: Mapear engajamento | `analise_proposicoes_detalhada.ipynb` |
| Objetivo 2: Analisar gastos | `analise_gastos_ceap.ipynb` |
| Objetivo 3: Identificar partidos | `analise_partidos_comparativa.ipynb` |

---

##  Próximos Passos

1. **Validação Manual**: Selecionar amostra de 50 proposições para validar classificação
2. **Análise Temporal Trimestral**: Adicionar granularidade temporal
3. **Redes de Coautoria**: Analisar colaboração entre deputados
4. **Dashboard Interativo**: Desenvolver em Power BI/Tableau
5. **Comparação Pré-Pandemia**: Se dados disponíveis (2017-2019)

---

##  Suporte

Para dúvidas:
- Consulte `Docs/RELATORIO.tex` para contexto teórico
- Verifique `README.md` principal para documentação do projeto
- Revise `Docs/endpoint_tables.md` para detalhes da API

---

**Última atualização**: 2025-01-25
**Versão**: 1.0
