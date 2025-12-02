# CPAD - Análise de Engajamento Parlamentar em Saúde

Projeto de Ciência de Dados para análise do engajamento parlamentar em proposições de saúde durante a pandemia de COVID-19 (2020-2022).

##  Descrição do Projeto

Este projeto analisa a relação entre o engajamento parlamentar em temas de saúde e o uso dos recursos públicos (CEAP) durante a pandemia. Utiliza dados abertos da Câmara dos Deputados para:

- Identificar proposições legislativas de saúde aprovadas (2020-2022)
- Mapear deputados mais engajados na pauta de saúde
- Calcular o Índice de Engajamento em Saúde (IES)
- Correlacionar engajamento com gastos parlamentares
- Comparar desempenho por partido político

##  Índice de Engajamento em Saúde (IES)

O IES é calculado através da fórmula:

```
IES = 0.40 × DL + 0.30 × DD + 0.15 × DC + 0.15 × DO
```

Onde:
- **DL** (Dimensão Legislativa): Volume e taxa de aprovação de proposições
- **DD** (Dimensão Deliberativa): Participação em comissões de saúde
- **DC** (Dimensão Discursiva): Discursos sobre saúde
- **DO** (Dimensão Organizacional): Participação em frentes parlamentares

**Escala**: 0-10 (quanto maior, mais engajado)

##  Estrutura do Projeto

```
CPAD-PROJECT/
 Config/              # Configurações (URLs da API, etc)
 Docs/               # Documentação e relatórios
 Model/              # Modelos de dados
    Data/          # Classes de domínio
 Service/            # Serviços de extração e cálculo
    DeputadoService.py
    ProposicaoService.py
    EngajamentoService.py
 Pipeline/           # Pipelines ETL
    DataExtractionPipeline.py
 Utils/              # Utilitários
 Store/              # Dados extraídos (CSVs)
 notebooks/          # Jupyter notebooks para análise
     analise_engajamento_saude.ipynb
```

##  Como Usar

### 1. Instalação de Dependências

```bash
pip install requests pandas numpy matplotlib seaborn jupyter
```

### 2. Configuração

Verifique o arquivo `Config/EnvironmentConfig.py` para confirmar a URL da API:

```python
API_DEFAULT_ENDPOINT = "https://dadosabertos.camara.leg.br/api/v2/"
```

### 3. Execução Rápida (Teste)

```python
from Pipeline.DataExtractionPipeline import DataExtractionPipeline

# Cria pipeline
pipeline = DataExtractionPipeline(anos=[2020, 2021, 2022], id_legislatura=56)

# Extrai dados básicos
pipeline.extrair_deputados()
pipeline.extrair_proposicoes_saude()
pipeline.vincular_proposicoes_deputados()

# Extrai dados complementares (amostra de 10 deputados)
pipeline.extrair_despesas_deputados(amostra=10)
pipeline.extrair_discursos_deputados(amostra=10)
pipeline.extrair_frentes_orgaos_deputados(amostra=10)

# Calcula métricas
pipeline.calcular_metricas_engajamento()

# Exporta resultados
df_deputados, df_proposicoes = pipeline.exportar_resultados()

print(f"Deputados processados: {len(df_deputados)}")
print(f"Proposições de saúde: {len(df_proposicoes)}")
```

### 4. Execução Completa

**ATENÇÃO**: A extração completa pode levar várias horas devido ao rate limiting da API.

```python
pipeline = DataExtractionPipeline(anos=[2020, 2021, 2022], id_legislatura=56)
df_deputados, df_proposicoes = pipeline.executar_pipeline_completo()
```

### 5. Análise com Jupyter Notebook

```bash
cd notebooks
jupyter notebook analise_engajamento_saude.ipynb
```

O notebook contém:
- Extração de dados (teste e completa)
- Análise exploratória
- Visualizações
- Rankings de deputados e partidos
- Análise de correlação com gastos CEAP

##  Principais Funcionalidades

### Serviços Disponíveis

#### DeputadoService
```python
from Service.DeputadoService import DeputadoService

# Obter todos os deputados
deputados = DeputadoService.obter_todos_deputados(id_legislatura=56)

# Obter despesas CEAP
despesas = DeputadoService.obter_despesas_deputado(id_deputado=123, ano=2020)

# Obter discursos
discursos = DeputadoService.obter_discursos_deputado(
    id_deputado=123, 
    data_inicio="2020-01-01", 
    data_fim="2022-12-31"
)
```

#### ProposicaoService
```python
from Service.ProposicaoService import ProposicaoService

# Obter proposições de saúde
proposicoes = ProposicaoService.obter_proposicoes_saude(ano=2020)

# Verificar se foi aprovada
tramitacoes = ProposicaoService.obter_tramitacoes_proposicao(id_proposicao=456)
aprovada = ProposicaoService.verificar_aprovacao(tramitacoes)
```

#### EngajamentoService
```python
from Service.EngajamentoService import EngajamentoService

# Calcular IES
resultado = EngajamentoService.calcular_ies(
    total_proposicoes=10,
    proposicoes_aprovadas=3,
    taxa_aprovacao=0.3,
    orgaos_saude=[...],
    total_orgaos=5,
    total_discursos=20,
    discursos_saude=8,
    frentes_saude=[...],
    total_frentes=2
)

print(f"IES: {resultado['ies']}")
print(f"Dimensão Legislativa: {resultado['dimensao_legislativa']}")
```

##  Outputs Gerados

O pipeline gera os seguintes arquivos CSV em `Store/`:

1. **deputados_engajamento_YYYYMMDD_HHMMSS.csv**
   - ID, nome, partido, UF
   - Total de proposições de saúde
   - Proposições aprovadas
   - Taxa de aprovação
   - Total de despesas CEAP
   - IES score

2. **proposicoes_saude_YYYYMMDD_HHMMSS.csv**
   - ID, tipo, número, ano
   - Ementa
   - Status de aprovação

3. **ranking_deputados_ies_YYYYMMDD_HHMMSS.csv**
   - Top 20 deputados por IES

4. **ranking_partidos_ies_YYYYMMDD_HHMMSS.csv**
   - IES médio por partido

##  Metodologia CRISP-DM

O projeto segue a metodologia CRISP-DM:

1.  **Entendimento do Negócio**: Definição do problema e objetivos
2.  **Entendimento dos Dados**: Exploração da API e validação
3.  **Preparação dos Dados**: Pipeline de extração e limpeza
4.  **Modelagem**: Cálculo do IES e métricas
5. ⏳ **Avaliação**: Validação de resultados
6. ⏳ **Implantação**: Dashboard e documentação

##  Limitações e Considerações

### Dados de Despesas CEAP
- Alguns deputados podem não ter despesas registradas no período
- Validação adicional pode ser necessária via Portal da Transparência

### Classificação de Aprovação
- Baseada em keywords nas tramitações
- Recomenda-se validação manual de amostra

### Rate Limiting
- API tem limite de requisições
- Pipeline implementa delay de 0.5s entre chamadas
- Extração completa pode levar horas

### Discursos
- Filtrados por keywords relacionadas à saúde
- Pode haver falsos positivos/negativos

##  Fontes de Dados

- **API Dados Abertos da Câmara**: https://dadosabertos.camara.leg.br/
- **Documentação**: https://dadosabertos.camara.leg.br/swagger/api.html
- **Código Temático Saúde**: 56

##  Equipe

- Vicente Piltcher
- Murilo Scheffel
- Gustavo F. L. Machado

##  Licença

Projeto acadêmico - PUCRS 2025/2

##  Contribuindo

Para contribuir com o projeto:

1. Valide a qualidade dos dados extraídos
2. Ajuste os parâmetros de normalização do IES
3. Implemente validações adicionais
4. Desenvolva visualizações no Power BI/Tableau

##  Suporte

Para dúvidas sobre o projeto, consulte:
- Documentação em `Docs/RELATORIO.tex`
- Endpoints disponíveis em `Docs/endpoint_tables.md`
- Exemplos no notebook `notebooks/analise_engajamento_saude.ipynb`
