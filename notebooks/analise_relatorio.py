"""
Análise Completa - Relatório CRISP-DM
Proposições de Saúde vs Gastos CEAP (2020-2022)

Objetivos do Relatório:
1. Mapear proposições de saúde aprovadas
2. Identificar deputados mais engajados
3. Calcular IES por deputado e partido
4. Correlacionar engajamento com gastos CEAP
5. Comparação partidária
"""

import sys
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

sys.path.append(os.path.abspath('..'))
from Pipeline.DataExtractionPipeline import DataExtractionPipeline

# Configurações
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

print("="*70)
print("ANÁLISE DE ENGAJAMENTO PARLAMENTAR EM SAÚDE (2020-2022)")
print("="*70)

# ============================================================================
# 1. EXTRAÇÃO DE DADOS
# ============================================================================

print("\n[1/6] EXTRAÇÃO DE DADOS")
print("-"*70)

pipeline = DataExtractionPipeline(anos=[2020, 2021, 2022], id_legislatura=56)

# Diagnóstico da API
print("\n Diagnóstico da API...")
diag = pipeline.diagnosticar_api()

if not diag.get('deputados_ok'):
    print(" Erro na API. Abortando.")
    sys.exit(1)

# Extração com limites para teste
print("\n Extraindo dados (modo teste)...")
df_deputados, df_proposicoes = pipeline.executar_pipeline_completo(
    amostra_despesas=50,  # 50 deputados para análise de despesas
    limite_proposicoes=200  # 200 proposições por ano
)

print(f"\n Dados extraídos:")
print(f"   - Deputados: {len(df_deputados)}")
print(f"   - Proposições: {len(df_proposicoes)}")

# ============================================================================
# 2. ANÁLISE DE PROPOSIÇÕES
# ============================================================================

print("\n[2/6] ANÁLISE DE PROPOSIÇÕES DE SAÚDE")
print("-"*70)

# Estatísticas gerais
total_props = len(df_proposicoes)
props_aprovadas = df_proposicoes['aprovada'].sum()
taxa_aprovacao = props_aprovadas / total_props if total_props > 0 else 0

print(f"\n Estatísticas Gerais:")
print(f"   Total de proposições: {total_props}")
print(f"   Proposições aprovadas: {props_aprovadas}")
print(f"   Taxa de aprovação: {taxa_aprovacao:.1%}")

# Por ano
print(f"\n Distribuição por Ano:")
ano_stats = df_proposicoes.groupby('ano').agg({
    'id': 'count',
    'aprovada': ['sum', 'mean']
}).round(3)
ano_stats.columns = ['Total', 'Aprovadas', 'Taxa']
print(ano_stats)

# Por tipo
print(f"\n Distribuição por Tipo:")
tipo_stats = df_proposicoes.groupby('siglaTipo').agg({
    'id': 'count',
    'aprovada': 'sum'
}).sort_values('id', ascending=False).head(10)
tipo_stats.columns = ['Total', 'Aprovadas']
print(tipo_stats)

# ============================================================================
# 3. ANÁLISE DE GASTOS CEAP
# ============================================================================

print("\n[3/6] ANÁLISE DE GASTOS CEAP")
print("-"*70)

# Filtrar deputados com dados de despesas
df_com_despesas = df_deputados[df_deputados['total_despesas_ceap'] > 0]

print(f"\n Estatísticas de Gastos:")
print(f"   Deputados com despesas: {len(df_com_despesas)}")
print(f"   Total gasto: R$ {df_com_despesas['total_despesas_ceap'].sum():,.2f}")
print(f"   Média por deputado: R$ {df_com_despesas['total_despesas_ceap'].mean():,.2f}")
print(f"   Mediana: R$ {df_com_despesas['total_despesas_ceap'].median():,.2f}")
print(f"   Máximo: R$ {df_com_despesas['total_despesas_ceap'].max():,.2f}")

# ============================================================================
# 4. ÍNDICE DE ENGAJAMENTO EM SAÚDE (IES)
# ============================================================================

print("\n[4/6] ÍNDICE DE ENGAJAMENTO EM SAÚDE (IES)")
print("-"*70)

# Estatísticas do IES
print(f"\n Estatísticas do IES:")
print(f"   IES médio: {df_deputados['ies_score'].mean():.3f}")
print(f"   IES mediano: {df_deputados['ies_score'].median():.3f}")
print(f"   IES máximo: {df_deputados['ies_score'].max():.3f}")
print(f"   Desvio padrão: {df_deputados['ies_score'].std():.3f}")

# Top 20 deputados
print(f"\n TOP 20 DEPUTADOS POR IES:")
top_20 = df_deputados.nlargest(20, 'ies_score')[[
    'nome', 'sigla_partido', 'sigla_uf', 'ies_score',
    'total_proposicoes_saude', 'proposicoes_saude_aprovadas'
]]
print(top_20.to_string(index=False))

# ============================================================================
# 5. ANÁLISE PARTIDÁRIA
# ============================================================================

print("\n[5/6] ANÁLISE POR PARTIDO POLÍTICO")
print("-"*70)

# Agregação por partido (mínimo 3 deputados)
df_partidos = df_deputados.groupby('sigla_partido').agg({
    'id': 'count',
    'ies_score': 'mean',
    'total_proposicoes_saude': 'sum',
    'proposicoes_saude_aprovadas': 'sum',
    'taxa_aprovacao_saude': 'mean',
    'total_despesas_ceap': 'mean'
}).rename(columns={'id': 'num_deputados'})

df_partidos = df_partidos[df_partidos['num_deputados'] >= 3]
df_partidos = df_partidos.sort_values('ies_score', ascending=False)

print(f"\n RANKING DE PARTIDOS (mín. 3 deputados):")
print(df_partidos.head(15).round(3).to_string())

# ============================================================================
# 6. CORRELAÇÃO: ENGAJAMENTO VS GASTOS
# ============================================================================

print("\n[6/6] CORRELAÇÃO: ENGAJAMENTO VS GASTOS CEAP")
print("-"*70)

# Correlação
df_corr = df_deputados[df_deputados['total_despesas_ceap'] > 0]

if len(df_corr) > 0:
    corr_matrix = df_corr[[
        'ies_score', 
        'total_proposicoes_saude',
        'total_despesas_ceap'
    ]].corr()
    
    print(f"\n Matriz de Correlação:")
    print(corr_matrix.round(3))
    
    corr_ies_despesas = corr_matrix.loc['ies_score', 'total_despesas_ceap']
    print(f"\n Correlação IES x Despesas CEAP: {corr_ies_despesas:.3f}")
    
    if abs(corr_ies_despesas) < 0.3:
        print("   → Correlação FRACA")
    elif abs(corr_ies_despesas) < 0.7:
        print("   → Correlação MODERADA")
    else:
        print("   → Correlação FORTE")
else:
    print(" Dados insuficientes para análise de correlação")

# ============================================================================
# 7. EXPORTAÇÃO DE RESULTADOS
# ============================================================================

print("\n" + "="*70)
print("EXPORTANDO RESULTADOS")
print("="*70)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_dir = "Store"

# Rankings
top_20.to_csv(f'{output_dir}/ranking_deputados_{timestamp}.csv', index=False, encoding='utf-8')
df_partidos.to_csv(f'{output_dir}/ranking_partidos_{timestamp}.csv', encoding='utf-8')

# Relatório resumido
with open(f'{output_dir}/relatorio_resumo_{timestamp}.txt', 'w', encoding='utf-8') as f:
    f.write("RELATÓRIO DE ANÁLISE - ENGAJAMENTO PARLAMENTAR EM SAÚDE\n")
    f.write("="*70 + "\n\n")
    f.write(f"Período: 2020-2022\n")
    f.write(f"Data da análise: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n")
    f.write(f"PROPOSIÇÕES:\n")
    f.write(f"  - Total: {total_props}\n")
    f.write(f"  - Aprovadas: {props_aprovadas} ({taxa_aprovacao:.1%})\n\n")
    f.write(f"DEPUTADOS:\n")
    f.write(f"  - Total analisados: {len(df_deputados)}\n")
    f.write(f"  - IES médio: {df_deputados['ies_score'].mean():.3f}\n\n")
    f.write(f"GASTOS CEAP:\n")
    f.write(f"  - Deputados com dados: {len(df_com_despesas)}\n")
    f.write(f"  - Total gasto: R$ {df_com_despesas['total_despesas_ceap'].sum():,.2f}\n\n")
    f.write(f"TOP 5 DEPUTADOS:\n")
    for i, row in top_20.head(5).iterrows():
        f.write(f"  {row['nome']} ({row['sigla_partido']}) - IES: {row['ies_score']:.3f}\n")

print(f"\n Arquivos exportados:")
print(f"   - {output_dir}/ranking_deputados_{timestamp}.csv")
print(f"   - {output_dir}/ranking_partidos_{timestamp}.csv")
print(f"   - {output_dir}/relatorio_resumo_{timestamp}.txt")

print("\n" + "="*70)
print("ANÁLISE CONCLUÍDA")
print("="*70)
