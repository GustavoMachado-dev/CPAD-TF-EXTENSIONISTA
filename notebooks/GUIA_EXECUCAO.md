#  Guia de Execução - Análise Final CPAD

##  Visão Geral

Este guia explica como executar a análise completa do projeto CPAD conforme especificado no relatório CRISP-DM.

##  Objetivo do Projeto

**Analisar o engajamento parlamentar em proposições de saúde durante a pandemia (2020-2022) e correlacionar com gastos da CEAP.**

### Questões de Pesquisa:
1. Quantas proposições de saúde foram aprovadas durante a pandemia?
2. Quem foram os deputados mais engajados na pauta de saúde?
3. Como o engajamento se relaciona com os gastos parlamentares?
4. Quais partidos priorizaram a agenda de saúde?

##  Arquivo Principal

**`ANALISE_FINAL_CPAD.py`** - Script completo que executa todas as análises

##  Pré-requisitos

### 1. Dependências Python
```bash
pip install requests pandas numpy matplotlib seaborn jupyter
```

### 2. Estrutura de Diretórios
```
CPAD-PROJECT/
 notebooks/
    ANALISE_FINAL_CPAD.py  ← Você está aqui
 Store/                      ← Resultados serão salvos aqui
 Service/
 Pipeline/
 Utils/
```

##  Como Executar

### Opção 1: Execução Direta (Recomendado)
```bash
cd notebooks
python ANALISE_FINAL_CPAD.py
```

### Opção 2: Jupyter Notebook
```bash
cd notebooks
jupyter notebook
# Abra ANALISE_FINAL_CPAD.py e execute célula por célula
```

### Opção 3: Modo Interativo
```bash
cd notebooks
python -i ANALISE_FINAL_CPAD.py
# Permite explorar os dados após a execução
```

## ⏱ Tempo de Execução

- **Modo Teste** (padrão): ~10-15 minutos
  - 50 deputados para análise de despesas
  - 200 proposições por ano
  
- **Modo Completo**: 2-4 horas
  - Todos os deputados
  - Todas as proposições

##  O Que o Script Faz

### PARTE 1: Extração de Dados
- Conecta com API da Câmara dos Deputados
- Extrai deputados da legislatura 56 (2019-2023)
- Extrai proposições de saúde (código temático 56)
- Coleta despesas CEAP, discursos, frentes e órgãos

### PARTE 2: Análise de Proposições
- Volume total e por ano
- Taxa de aprovação
- Distribuição por tipo (PL, PEC, etc.)
- **Gráfico**: Proposições por ano

### PARTE 3: Análise de Gastos CEAP
- Total gasto no período
- Estatísticas descritivas
- Cobertura de dados

### PARTE 4: Índice de Engajamento em Saúde (IES)
- Cálculo do IES para todos os deputados
- Ranking top 20
- Estatísticas descritivas
- **Gráficos**: Distribuição do IES, Top 15 deputados

**Fórmula do IES:**
```
IES = 0.40 × DL + 0.30 × DD + 0.15 × DC + 0.15 × DO
```
- DL: Dimensão Legislativa (proposições + aprovações)
- DD: Dimensão Deliberativa (comissões)
- DC: Dimensão Discursiva (discursos)
- DO: Dimensão Organizacional (frentes)

### PARTE 5: Análise Partidária
- IES médio por partido
- Ranking de partidos (mín. 3 deputados)
- **Gráfico**: Top 12 partidos

### PARTE 6: Correlação
- Matriz de correlação
- IES × Gastos CEAP
- IES × Proposições
- **Gráfico**: Scatter plot com linha de tendência

### PARTE 7: Exportação
- CSVs com rankings
- Relatório textual resumido
- Gráficos em alta resolução (300 DPI)

##  Arquivos Gerados

Todos os arquivos são salvos em `Store/` com timestamp:

### CSVs
- `ranking_deputados_YYYYMMDD_HHMMSS.csv` - Top 20 deputados
- `ranking_partidos_YYYYMMDD_HHMMSS.csv` - Ranking de partidos
- `deputados_engajamento_YYYYMMDD_HHMMSS.csv` - Dados completos
- `proposicoes_saude_YYYYMMDD_HHMMSS.csv` - Todas as proposições

### Gráficos (PNG, 300 DPI)
- `grafico_proposicoes_ano.png` - Volume e taxa de aprovação
- `grafico_distribuicao_ies.png` - Histograma e boxplot do IES
- `grafico_top_deputados.png` - Top 15 deputados
- `grafico_ranking_partidos.png` - Top 12 partidos
- `grafico_correlacao_gastos.png` - Correlação IES × CEAP

### Relatórios
- `relatorio_final_YYYYMMDD_HHMMSS.txt` - Resumo executivo

##  Configurações Avançadas

### Ajustar Modo de Execução

Edite o arquivo `ANALISE_FINAL_CPAD.py` na linha ~60:

**Modo Teste (padrão):**
```python
df_deputados, df_proposicoes = pipeline.executar_pipeline_completo(
    amostra_despesas=50,      # 50 deputados
    limite_proposicoes=200    # 200 proposições/ano
)
```

**Modo Completo:**
```python
df_deputados, df_proposicoes = pipeline.executar_pipeline_completo(
    amostra_despesas=None,    # Todos os deputados
    limite_proposicoes=None   # Todas as proposições
)
```

### Ajustar Período
Linha ~50:
```python
pipeline = DataExtractionPipeline(
    anos=[2020, 2021, 2022],  # Período da pandemia
    id_legislatura=56          # Legislatura 2019-2023
)
```

### Ajustar Critérios de Partido
Linha ~280:
```python
df_partidos = df_partidos[df_partidos['num_deputados'] >= 3]  # Mínimo 3 deputados
```

##  Interpretação dos Resultados

### Níveis de IES
| Faixa | Nível | Descrição |
|-------|-------|-----------|
| 8.0-10.0 | MUITO ALTO | Altamente engajado |
| 6.0-7.9 | ALTO | Engajamento consistente |
| 4.0-5.9 | MÉDIO | Engajamento moderado |
| 2.0-3.9 | BAIXO | Engajamento limitado |
| 0.0-1.9 | MUITO BAIXO | Pouca atividade |

### Correlação
| Valor | Interpretação |
|-------|---------------|
| < 0.3 | FRACA |
| 0.3-0.7 | MODERADA |
| > 0.7 | FORTE |

##  Problemas Comuns

### 1. Erro de Conexão com API
```
 Erro na conectividade com API
```
**Solução**: Verifique sua conexão com internet e tente novamente.

### 2. Módulo não encontrado
```
ModuleNotFoundError: No module named 'X'
```
**Solução**: 
```bash
pip install X
```

### 3. Dados CEAP vazios
```
 Deputados sem despesas: X
```
**Solução**: Normal. Alguns deputados podem não ter dados no período.

### 4. Timeout na API
**Solução**: Reduza os limites de extração ou execute em horário de menor uso.

##  Validação dos Resultados

### Checklist de Qualidade
- [ ] Total de deputados > 500
- [ ] Total de proposições > 100
- [ ] IES médio entre 0 e 10
- [ ] Pelo menos 10% dos deputados com dados CEAP
- [ ] Gráficos gerados sem erros

### Validação Manual Recomendada
1. Selecione 10 proposições aleatórias
2. Verifique manualmente se foram aprovadas
3. Compare com classificação automática
4. Taxa de acerto esperada: > 80%

##  Documentação Adicional

- **Relatório CRISP-DM**: `../Docs/RELATORIO.tex`
- **Fórmula IES**: `../Docs/FORMULA_IES.md`
- **Endpoints API**: `../Docs/endpoint_tables.md`
- **README Geral**: `../README.md`

##  Suporte

### Para dúvidas sobre:
- **Dados**: Consulte documentação da API da Câmara
- **Metodologia**: Veja `../Docs/RELATORIO.tex`
- **Código**: Veja comentários no script

### Contato
- Equipe: Vicente Piltcher, Murilo Scheffel, Gustavo F. L. Machado
- Instituição: PUCRS 2025/2

##  Notas Importantes

1. **Dados Públicos**: Todos os dados são públicos e disponibilizados pela Câmara
2. **Classificação Automática**: Aprovação baseada em keywords (pode ter imprecisão)
3. **Período Específico**: Análise focada em 2020-2022 (pandemia)
4. **IES**: Métrica quantitativa, não avalia qualidade das proposições
5. **CEAP**: Alguns deputados podem não ter dados completos

##  Próximos Passos

Após executar a análise:

1. **Revisar Gráficos**: Abra os PNGs em `Store/`
2. **Ler Relatório**: Abra o TXT gerado
3. **Validar Amostra**: Verifique manualmente algumas proposições
4. **Dashboard**: Importe CSVs no Power BI/Tableau
5. **Relatório Final**: Incorpore resultados no documento CRISP-DM

##  Exemplo de Saída

```
================================================================================
ANÁLISE COMPLETA - ENGAJAMENTO PARLAMENTAR EM SAÚDE (2020-2022)
================================================================================

PARTE 1: EXTRAÇÃO DE DADOS
 DADOS EXTRAÍDOS:
   • Deputados: 613
   • Proposições: 600

PARTE 2: ANÁLISE DE PROPOSIÇÕES
 ESTATÍSTICAS GERAIS:
   Total de proposições: 600
   Proposições aprovadas: 45
   Taxa de aprovação: 7.5%

PARTE 4: IES
 TOP 20 DEPUTADOS POR IES:
   1. Deputado X (PARTIDO-UF) - IES: 8.50
   2. Deputado Y (PARTIDO-UF) - IES: 7.80
   ...

PARTE 5: ANÁLISE PARTIDÁRIA
 RANKING DE PARTIDOS:
   1. PARTIDO A: 5.20 (n=25)
   2. PARTIDO B: 4.80 (n=30)
   ...

CONCLUSÕES:
 Análise concluída com sucesso!
```

---

**Última atualização**: 2025-01-25  
**Versão**: 1.0  
**Status**: Pronto para uso
