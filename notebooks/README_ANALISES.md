# Guia de Análises - Relatório CRISP-DM

##  Visão Geral

Este diretório contém scripts otimizados para análise do engajamento parlamentar em saúde durante a pandemia (2020-2022), conforme especificado no relatório CRISP-DM.

##  Objetivos do Relatório

1. **Mapear proposições de saúde aprovadas** durante a pandemia
2. **Identificar deputados mais engajados** na pauta de saúde
3. **Calcular IES** (Índice de Engajamento em Saúde) por deputado e partido
4. **Correlacionar engajamento com gastos CEAP**
5. **Comparar desempenho por partido político**

##  Arquivos Disponíveis

### 1. `analise_relatorio.py`
**Script principal de análise**

Executa todas as análises especificadas no relatório:
- Extração de dados via pipeline
- Análise de proposições (volume, aprovação, tipos)
- Análise de gastos CEAP
- Cálculo e ranking do IES
- Análise partidária
- Correlação engajamento vs gastos
- Exportação de resultados

**Como executar:**
```bash
cd notebooks
python analise_relatorio.py
```

**Saídas geradas:**
- `Store/ranking_deputados_TIMESTAMP.csv` - Top 20 deputados por IES
- `Store/ranking_partidos_TIMESTAMP.csv` - Ranking de partidos
- `Store/relatorio_resumo_TIMESTAMP.txt` - Relatório textual resumido

---

### 2. `visualizacoes_relatorio.py`
**Geração de gráficos e visualizações**

Cria todos os gráficos necessários para o relatório:
1. Distribuição do IES (histograma + boxplot)
2. Top 15 deputados por IES
3. Proposições por ano (volume + taxa de aprovação)
4. Ranking de partidos por IES médio
5. Correlação IES vs Gastos CEAP
6. Proposições por tipo

**Como executar:**
```bash
cd notebooks
python visualizacoes_relatorio.py
```

**Pré-requisito:** Execute primeiro `analise_relatorio.py` para gerar os dados.

**Saídas geradas:**
- `Store/grafico_distribuicao_ies.png`
- `Store/grafico_top_deputados.png`
- `Store/grafico_proposicoes_ano.png`
- `Store/grafico_ranking_partidos.png`
- `Store/grafico_correlacao_gastos.png`
- `Store/grafico_proposicoes_tipo.png`

---

### 3. Notebooks Jupyter (legados)
- `analise_engajamento_saude.ipynb` - Versão original com tqdm
- `analise_simples.ipynb` - Versão simplificada
- `analise_otimizada.ipynb` - Versão otimizada
- `analise_engajamento_saude_v2.ipynb` - Versão 2

**Nota:** Os scripts Python (`analise_relatorio.py` e `visualizacoes_relatorio.py`) são mais eficientes e focados nos objetivos do relatório.

##  Fluxo de Trabalho Recomendado

### Opção 1: Análise Completa (Recomendado)
```bash
# 1. Executar análise completa
cd notebooks
python analise_relatorio.py

# 2. Gerar visualizações
python visualizacoes_relatorio.py
```

### Opção 2: Análise Rápida (Teste)
Edite `analise_relatorio.py` e ajuste os parâmetros:
```python
df_deputados, df_proposicoes = pipeline.executar_pipeline_completo(
    amostra_despesas=10,      # Reduzir para 10
    limite_proposicoes=50     # Reduzir para 50
)
```

### Opção 3: Usar Dados Já Extraídos
Se você já tem CSVs em `Store/`, pode pular a extração:
```python
import pandas as pd

# Carregar dados existentes
df_deputados = pd.read_csv('Store/deputados_engajamento_TIMESTAMP.csv')
df_proposicoes = pd.read_csv('Store/proposicoes_saude_TIMESTAMP.csv')

# Continuar com as análises...
```

##  Análises Implementadas

### 1. Análise de Proposições
- **Volume total** por ano (2020, 2021, 2022)
- **Taxa de aprovação** geral e por ano
- **Distribuição por tipo** (PL, PEC, PLP, etc.)
- **Identificação de proposições aprovadas**

### 2. Análise de Gastos CEAP
- **Total gasto** no período
- **Média e mediana** por deputado
- **Distribuição de gastos**
- **Deputados com/sem dados de despesas**

### 3. Índice de Engajamento em Saúde (IES)
- **Cálculo do IES** para todos os deputados
- **Estatísticas descritivas** (média, mediana, desvio)
- **Top 20 deputados** mais engajados
- **Distribuição do IES** na população

**Fórmula do IES:**
```
IES = 0.40 × DL + 0.30 × DD + 0.15 × DC + 0.15 × DO
```
Onde:
- **DL**: Dimensão Legislativa (proposições + aprovações)
- **DD**: Dimensão Deliberativa (comissões)
- **DC**: Dimensão Discursiva (discursos)
- **DO**: Dimensão Organizacional (frentes)

### 4. Análise Partidária
- **IES médio por partido**
- **Número de deputados por partido**
- **Total de proposições por partido**
- **Taxa de aprovação média por partido**
- **Gastos médios por partido**

### 5. Correlação Engajamento vs Gastos
- **Matriz de correlação** (IES, proposições, gastos)
- **Scatter plot** com linha de tendência
- **Interpretação estatística** da correlação

##  Interpretação dos Resultados

### Níveis de IES
| Faixa | Nível | Descrição |
|-------|-------|-----------|
| 8.0 - 10.0 | MUITO ALTO | Altamente engajado |
| 6.0 - 7.9 | ALTO | Engajamento consistente |
| 4.0 - 5.9 | MÉDIO | Engajamento moderado |
| 2.0 - 3.9 | BAIXO | Engajamento limitado |
| 0.0 - 1.9 | MUITO BAIXO | Pouca atividade |

### Correlação
| Valor | Interpretação |
|-------|---------------|
| < 0.3 | Correlação FRACA |
| 0.3 - 0.7 | Correlação MODERADA |
| > 0.7 | Correlação FORTE |

##  Configurações

### Parâmetros Ajustáveis

**Em `analise_relatorio.py`:**
```python
# Anos de análise
anos=[2020, 2021, 2022]

# Legislatura
id_legislatura=56  # 2019-2023

# Limites para teste
amostra_despesas=50        # Deputados para análise de despesas
limite_proposicoes=200     # Proposições por ano
```

**Em `visualizacoes_relatorio.py`:**
```python
# Número de itens nos rankings
n=15  # Top N deputados
n=12  # Top N partidos
n=10  # Top N tipos de proposições

# Critério mínimo
min_deputados=3  # Mínimo de deputados por partido
```

##  Validação de Dados

### Checklist de Qualidade
- [ ] Deputados únicos (sem duplicatas)
- [ ] Proposições com ano correto (2020-2022)
- [ ] IES calculado para todos os deputados
- [ ] Dados de despesas disponíveis (pelo menos amostra)
- [ ] Correlações calculadas corretamente

### Problemas Conhecidos
1. **Despesas CEAP vazias**: Alguns deputados podem não ter dados
2. **Classificação de aprovação**: Baseada em keywords (pode ter imprecisão)
3. **Mudanças partidárias**: Considera último partido registrado

##  Referências

- **Relatório CRISP-DM**: `../Docs/RELATORIO.tex`
- **Fórmula IES**: `../Docs/FORMULA_IES.md`
- **Endpoints API**: `../Docs/endpoint_tables.md`
- **Pipeline**: `../Pipeline/DataExtractionPipeline.py`
- **Serviços**: `../Service/`

##  Contribuindo

Para adicionar novas análises:
1. Adicione função em `analise_relatorio.py`
2. Adicione visualização em `visualizacoes_relatorio.py`
3. Documente neste README
4. Atualize o relatório CRISP-DM

##  Suporte

Para dúvidas:
- Consulte o relatório em `../Docs/RELATORIO.tex`
- Veja exemplos nos notebooks existentes
- Verifique a documentação da API da Câmara

---

**Última atualização:** 2025-01-25
**Versão:** 1.0
