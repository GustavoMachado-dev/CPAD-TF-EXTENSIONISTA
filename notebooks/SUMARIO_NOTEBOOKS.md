#  Sumário de Notebooks e Scripts - Projeto CPAD

##  Arquivo Principal (RECOMENDADO)

###  **ANALISE_FINAL_CPAD.py**
**Status**:  Pronto para uso  
**Descrição**: Script completo que implementa TODAS as análises do relatório CRISP-DM  
**Execução**: `python ANALISE_FINAL_CPAD.py`  
**Tempo**: ~10-15 minutos (modo teste)

**O que faz:**
-  Extrai dados da API da Câmara
-  Analisa proposições de saúde (2020-2022)
-  Calcula IES para todos os deputados
-  Analisa gastos CEAP
-  Compara partidos políticos
-  Calcula correlações
-  Gera 5 gráficos profissionais
-  Exporta rankings e relatórios

**Documentação**: `GUIA_EXECUCAO.md`

---

##  Scripts de Análise Modular

### 1. **analise_relatorio.py**
**Descrição**: Análise estatística focada (sem visualizações)  
**Uso**: Quando você quer apenas os números e rankings  
**Saídas**: CSVs e relatório TXT

### 2. **visualizacoes_relatorio.py**
**Descrição**: Geração de gráficos a partir de dados existentes  
**Uso**: Quando você já tem os CSVs e quer apenas os gráficos  
**Pré-requisito**: Execute `analise_relatorio.py` primeiro

### 3. **validacao_dados.py**
**Descrição**: Validação de qualidade dos dados extraídos  
**Uso**: Para verificar completude, consistência e acurácia  
**Saídas**: Relatório de validação TXT

### 4. **executar_analise_completa.py**
**Descrição**: Orquestrador que executa tudo em sequência  
**Uso**: Análise completa automatizada com menu interativo  
**Execução**: `python executar_analise_completa.py`

---

##  Notebooks Jupyter (Legados)

### **analise_engajamento_saude.ipynb**
**Status**:  Requer dependência `tqdm`  
**Descrição**: Versão original com logging avançado  
**Uso**: Para análise exploratória interativa

### **analise_simples.ipynb**
**Status**:  Funcional  
**Descrição**: Versão simplificada sem dependências extras  
**Uso**: Teste rápido do pipeline

### **analise_otimizada.ipynb**
**Status**:  Experimental  
**Descrição**: Versão com otimizações de performance

### **analise_engajamento_saude_v2.ipynb**
**Status**:  Versão intermediária  
**Descrição**: Segunda iteração do notebook original

---

##  Documentação

### **README_ANALISES.md**
Guia completo de todas as análises disponíveis, fluxos de trabalho e interpretação de resultados.

### **GUIA_EXECUCAO.md**
Guia passo a passo para executar o script principal (`ANALISE_FINAL_CPAD.py`).

### **SUMARIO_NOTEBOOKS.md** (este arquivo)
Índice de todos os notebooks e scripts disponíveis.

---

##  Fluxo de Trabalho Recomendado

### Para Iniciantes
```bash
# 1. Execute o script principal
python ANALISE_FINAL_CPAD.py

# 2. Revise os resultados em Store/
ls -lh Store/

# 3. Abra os gráficos
open Store/grafico_*.png
```

### Para Análise Detalhada
```bash
# 1. Análise estatística
python analise_relatorio.py

# 2. Validação de dados
python validacao_dados.py

# 3. Gerar visualizações
python visualizacoes_relatorio.py
```

### Para Análise Interativa
```bash
# Use Jupyter Notebook
jupyter notebook analise_simples.ipynb
```

---

##  Comparação de Arquivos

| Arquivo | Tipo | Tempo | Gráficos | Validação | Recomendado |
|---------|------|-------|----------|-----------|-------------|
| **ANALISE_FINAL_CPAD.py** | Script | 10-15min |  5 |  |  |
| analise_relatorio.py | Script | 8-12min |  |  |  |
| visualizacoes_relatorio.py | Script | 2-3min |  6 |  |  |
| validacao_dados.py | Script | 1-2min |  |  |  |
| executar_analise_completa.py | Script | 15-20min |  |  |  |
| analise_simples.ipynb | Notebook | 5-8min |  |  |  |
| analise_engajamento_saude.ipynb | Notebook | 10-15min |  |  |  |

---

##  Qual Arquivo Usar?

### Você quer...

**...executar tudo de uma vez?**  
→ Use `ANALISE_FINAL_CPAD.py` 

**...apenas números e rankings?**  
→ Use `analise_relatorio.py`

**...apenas gráficos bonitos?**  
→ Use `visualizacoes_relatorio.py`

**...validar qualidade dos dados?**  
→ Use `validacao_dados.py`

**...análise interativa célula por célula?**  
→ Use `analise_simples.ipynb`

**...menu interativo com opções?**  
→ Use `executar_analise_completa.py`

---

##  Estrutura de Saídas

Todos os arquivos geram saídas em `Store/`:

```
Store/
 deputados_engajamento_TIMESTAMP.csv      # Dados completos
 proposicoes_saude_TIMESTAMP.csv          # Todas as proposições
 ranking_deputados_TIMESTAMP.csv          # Top 20 deputados
 ranking_partidos_TIMESTAMP.csv           # Ranking de partidos
 relatorio_final_TIMESTAMP.txt            # Resumo executivo
 validacao_dados_TIMESTAMP.txt            # Relatório de validação
 grafico_proposicoes_ano.png              # Volume por ano
 grafico_distribuicao_ies.png             # Distribuição do IES
 grafico_top_deputados.png                # Top 15 deputados
 grafico_ranking_partidos.png             # Top 12 partidos
 grafico_correlacao_gastos.png            # IES × CEAP
 grafico_proposicoes_tipo.png             # Tipos de proposições
```

---

##  Requisitos

### Dependências Básicas (todos os scripts)
```bash
pip install requests pandas numpy matplotlib seaborn
```

### Dependências Extras (notebooks avançados)
```bash
pip install jupyter tqdm
```

---

##  Notas Importantes

1. **ANALISE_FINAL_CPAD.py é o arquivo mais completo e recomendado**
2. Scripts modulares são úteis para análises específicas
3. Notebooks Jupyter são melhores para exploração interativa
4. Todos os arquivos usam o mesmo pipeline de extração
5. Resultados são compatíveis entre todos os scripts

---

##  Métricas do Projeto

### Cobertura de Análises
-  Proposições de saúde (volume, aprovação, tipos)
-  Índice de Engajamento em Saúde (IES)
-  Gastos CEAP
-  Análise partidária
-  Correlações estatísticas
-  Rankings e visualizações

### Conformidade com Relatório CRISP-DM
-  Fase 1: Entendimento do Negócio
-  Fase 2: Entendimento dos Dados
-  Fase 3: Preparação dos Dados
-  Fase 4: Modelagem (IES)
-  Fase 5: Avaliação (em andamento)
- ⏳ Fase 6: Implantação (dashboard pendente)

---

##  Para o Relatório Final

### Arquivos a Incluir
1. `ANALISE_FINAL_CPAD.py` - Código principal
2. Gráficos PNG de `Store/` - Visualizações
3. `relatorio_final_TIMESTAMP.txt` - Resultados
4. `ranking_deputados_TIMESTAMP.csv` - Top 20
5. `ranking_partidos_TIMESTAMP.csv` - Ranking partidário

### Seções do Relatório
- **Metodologia**: Descrever pipeline de extração
- **Resultados**: Usar gráficos e tabelas geradas
- **Discussão**: Interpretar correlações e rankings
- **Conclusões**: Principais achados do IES

---

##  Contribuindo

Para adicionar novos notebooks/scripts:
1. Siga o padrão de nomenclatura
2. Documente no cabeçalho do arquivo
3. Atualize este SUMARIO
4. Adicione ao README_ANALISES.md

---

##  Suporte

**Dúvidas sobre qual arquivo usar?**
- Iniciante: `ANALISE_FINAL_CPAD.py`
- Intermediário: Scripts modulares
- Avançado: Notebooks Jupyter

**Problemas de execução?**
- Veja `GUIA_EXECUCAO.md`
- Verifique dependências
- Consulte `README_ANALISES.md`

---

**Última atualização**: 2025-01-25  
**Versão**: 1.0  
**Equipe**: Vicente Piltcher, Murilo Scheffel, Gustavo F. L. Machado  
**Instituição**: PUCRS 2025/2
