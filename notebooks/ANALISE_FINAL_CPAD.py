#!/usr/bin/env python3
"""
ANÁLISE FINAL - PROJETO CPAD
Proposições de Saúde vs Gastos CEAP durante Pandemia (2020-2022)

OBJETIVOS DO PROJETO:
1. Mapear proposições de saúde aprovadas (2020-2022)
2. Identificar deputados mais engajados na pauta de saúde
3. Calcular IES (Índice de Engajamento em Saúde)
4. Correlacionar engajamento com gastos CEAP
5. Comparar desempenho por partido político

METODOLOGIA: CRISP-DM
"""

import sys
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuração
sys.path.append(os.path.abspath('..'))
from Pipeline.DataExtractionPipeline import DataExtractionPipeline

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")
pd.set_option('display.max_columns', None)

print("="*80)
print("ANÁLISE COMPLETA - ENGAJAMENTO PARLAMENTAR EM SAÚDE (2020-2022)".center(80))
print("="*80)
print(f"Início: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")

# ==============================================================================
# PARTE 1: EXTRAÇÃO DE DADOS
# ==============================================================================

print("\n" + "="*80)
print("PARTE 1: EXTRAÇÃO DE DADOS DA API DA CÂMARA")
print("="*80)

pipeline = DataExtractionPipeline(anos=[2020, 2021, 2022], id_legislatura=56)

print("\n Diagnóstico da API...")
diag = pipeline.diagnosticar_api()

if not diag.get('deputados_ok'):
    print(" Erro na conectividade com API. Abortando.")
    sys.exit(1)

print("\n API operacional. Iniciando extração...")
print("\n  MODO: Análise com amostra (50 deputados para despesas, 200 props/ano)")
print("    Para análise completa, ajuste os parâmetros no código.\n")

df_deputados, df_proposicoes = pipeline.executar_pipeline_completo(
    amostra_despesas=50,
    limite_proposicoes=200
)

print(f"\n DADOS EXTRAÍDOS:")
print(f"   • Deputados: {len(df_deputados)}")
print(f"   • Proposições: {len(df_proposicoes)}")

# ==============================================================================
# PARTE 2: ANÁLISE DE PROPOSIÇÕES DE SAÚDE
# ==============================================================================

print("\n" + "="*80)
print("PARTE 2: ANÁLISE DE PROPOSIÇÕES DE SAÚDE")
print("="*80)

# Estatísticas gerais
total_props = len(df_proposicoes)
props_aprovadas = df_proposicoes['aprovada'].sum()
taxa_aprovacao = props_aprovadas / total_props if total_props > 0 else 0

print(f"\n ESTATÍSTICAS GERAIS:")
print(f"   Total de proposições: {total_props}")
print(f"   Proposições aprovadas: {props_aprovadas}")
print(f"   Taxa de aprovação: {taxa_aprovacao:.1%}")

# Por ano
print(f"\n DISTRIBUIÇÃO POR ANO:")
ano_stats = df_proposicoes.groupby('ano').agg({
    'id': 'count',
    'aprovada': ['sum', lambda x: x.mean()]
})
ano_stats.columns = ['Total', 'Aprovadas', 'Taxa']
ano_stats['Taxa'] = ano_stats['Taxa'].apply(lambda x: f"{x:.1%}")
print(ano_stats.to_string())

# Por tipo
print(f"\n TOP 10 TIPOS DE PROPOSIÇÕES:")
tipo_stats = df_proposicoes.groupby('siglaTipo').agg({
    'id': 'count',
    'aprovada': 'sum'
}).sort_values('id', ascending=False).head(10)
tipo_stats.columns = ['Total', 'Aprovadas']
print(tipo_stats.to_string())

# Visualização 1: Proposições por ano
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

ano_counts = df_proposicoes.groupby('ano').size()
axes[0].bar(ano_counts.index, ano_counts.values, color='steelblue', edgecolor='black')
axes[0].set_xlabel('Ano', fontsize=11)
axes[0].set_ylabel('Número de Proposições', fontsize=11)
axes[0].set_title('Volume de Proposições de Saúde por Ano', fontsize=12, fontweight='bold')
axes[0].grid(True, alpha=0.3)
for i, v in enumerate(ano_counts.values):
    axes[0].text(ano_counts.index[i], v + 2, str(v), ha='center', fontweight='bold')

ano_aprovacao = df_proposicoes.groupby('ano')['aprovada'].mean()
axes[1].bar(ano_aprovacao.index, ano_aprovacao.values, color='green', edgecolor='black', alpha=0.7)
axes[1].set_xlabel('Ano', fontsize=11)
axes[1].set_ylabel('Taxa de Aprovação', fontsize=11)
axes[1].set_title('Taxa de Aprovação por Ano', fontsize=12, fontweight='bold')
axes[1].set_ylim(0, max(ano_aprovacao.values) * 1.2)
axes[1].grid(True, alpha=0.3)
for i, v in enumerate(ano_aprovacao.values):
    axes[1].text(ano_aprovacao.index[i], v + 0.01, f'{v:.1%}', ha='center', fontweight='bold')

plt.tight_layout()
plt.savefig('Store/grafico_proposicoes_ano.png', dpi=300, bbox_inches='tight')
print("\n Gráfico salvo: Store/grafico_proposicoes_ano.png")
plt.show()

# ==============================================================================
# PARTE 3: ANÁLISE DE GASTOS CEAP
# ==============================================================================

print("\n" + "="*80)
print("PARTE 3: ANÁLISE DE GASTOS CEAP")
print("="*80)

df_com_despesas = df_deputados[df_deputados['total_despesas_ceap'] > 0]

print(f"\n ESTATÍSTICAS DE GASTOS:")
print(f"   Deputados com despesas: {len(df_com_despesas)}/{len(df_deputados)} ({len(df_com_despesas)/len(df_deputados):.1%})")
print(f"   Total gasto: R$ {df_com_despesas['total_despesas_ceap'].sum():,.2f}")
print(f"   Média por deputado: R$ {df_com_despesas['total_despesas_ceap'].mean():,.2f}")
print(f"   Mediana: R$ {df_com_despesas['total_despesas_ceap'].median():,.2f}")
print(f"   Mínimo: R$ {df_com_despesas['total_despesas_ceap'].min():,.2f}")
print(f"   Máximo: R$ {df_com_despesas['total_despesas_ceap'].max():,.2f}")

# ==============================================================================
# PARTE 4: ÍNDICE DE ENGAJAMENTO EM SAÚDE (IES)
# ==============================================================================

print("\n" + "="*80)
print("PARTE 4: ÍNDICE DE ENGAJAMENTO EM SAÚDE (IES)")
print("="*80)

print(f"\n ESTATÍSTICAS DO IES:")
print(f"   IES médio: {df_deputados['ies_score'].mean():.3f}")
print(f"   IES mediano: {df_deputados['ies_score'].median():.3f}")
print(f"   IES máximo: {df_deputados['ies_score'].max():.3f}")
print(f"   IES mínimo: {df_deputados['ies_score'].min():.3f}")
print(f"   Desvio padrão: {df_deputados['ies_score'].std():.3f}")

# Top 20 deputados
print(f"\n TOP 20 DEPUTADOS POR IES:")
top_20 = df_deputados.nlargest(20, 'ies_score')[[
    'nome', 'sigla_partido', 'sigla_uf', 'ies_score',
    'total_proposicoes_saude', 'proposicoes_saude_aprovadas', 'taxa_aprovacao_saude'
]]
print(top_20.to_string(index=False))

# Visualização 2: Distribuição do IES
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

axes[0].hist(df_deputados['ies_score'], bins=30, edgecolor='black', alpha=0.7, color='skyblue')
axes[0].axvline(df_deputados['ies_score'].mean(), color='red', linestyle='--', linewidth=2, 
                label=f"Média: {df_deputados['ies_score'].mean():.2f}")
axes[0].axvline(df_deputados['ies_score'].median(), color='green', linestyle='--', linewidth=2,
                label=f"Mediana: {df_deputados['ies_score'].median():.2f}")
axes[0].set_xlabel('IES Score', fontsize=11)
axes[0].set_ylabel('Frequência', fontsize=11)
axes[0].set_title('Distribuição do IES', fontsize=12, fontweight='bold')
axes[0].legend()
axes[0].grid(True, alpha=0.3)

axes[1].boxplot(df_deputados['ies_score'], vert=True)
axes[1].set_ylabel('IES Score', fontsize=11)
axes[1].set_title('Boxplot do IES', fontsize=12, fontweight='bold')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('Store/grafico_distribuicao_ies.png', dpi=300, bbox_inches='tight')
print("\n Gráfico salvo: Store/grafico_distribuicao_ies.png")
plt.show()

# Visualização 3: Top 15 deputados
top_15 = df_deputados.nlargest(15, 'ies_score')

fig, ax = plt.subplots(figsize=(12, 8))
colors = plt.cm.viridis(np.linspace(0, 1, len(top_15)))
bars = ax.barh(range(len(top_15)), top_15['ies_score'], color=colors, edgecolor='black')

labels = [f"{row['nome']}\n({row['sigla_partido']}-{row['sigla_uf']})" 
          for _, row in top_15.iterrows()]
ax.set_yticks(range(len(top_15)))
ax.set_yticklabels(labels, fontsize=9)
ax.set_xlabel('IES Score', fontsize=11)
ax.set_title('Top 15 Deputados por IES', fontsize=13, fontweight='bold')
ax.invert_yaxis()
ax.grid(True, axis='x', alpha=0.3)

for i, (bar, val) in enumerate(zip(bars, top_15['ies_score'])):
    ax.text(val + 0.1, i, f'{val:.2f}', va='center', fontsize=9)

plt.tight_layout()
plt.savefig('Store/grafico_top_deputados.png', dpi=300, bbox_inches='tight')
print(" Gráfico salvo: Store/grafico_top_deputados.png")
plt.show()

# ==============================================================================
# PARTE 5: ANÁLISE POR PARTIDO POLÍTICO
# ==============================================================================

print("\n" + "="*80)
print("PARTE 5: ANÁLISE POR PARTIDO POLÍTICO")
print("="*80)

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

# Visualização 4: Ranking de partidos
top_partidos = df_partidos.head(12)

fig, ax = plt.subplots(figsize=(12, 7))
colors = plt.cm.RdYlGn(np.linspace(0.3, 0.9, len(top_partidos)))
bars = ax.bar(range(len(top_partidos)), top_partidos['ies_score'], 
              color=colors, edgecolor='black')

ax.set_xticks(range(len(top_partidos)))
ax.set_xticklabels(top_partidos.index, rotation=45, ha='right')
ax.set_ylabel('IES Médio', fontsize=11)
ax.set_title('Top 12 Partidos por IES Médio (mín. 3 deputados)', 
             fontsize=13, fontweight='bold')
ax.grid(True, axis='y', alpha=0.3)

for i, (bar, partido) in enumerate(zip(bars, top_partidos.index)):
    ies = top_partidos.loc[partido, 'ies_score']
    n_deps = top_partidos.loc[partido, 'num_deputados']
    ax.text(i, ies + 0.05, f'{ies:.2f}\n(n={int(n_deps)})', 
            ha='center', va='bottom', fontsize=8)

plt.tight_layout()
plt.savefig('Store/grafico_ranking_partidos.png', dpi=300, bbox_inches='tight')
print("\n Gráfico salvo: Store/grafico_ranking_partidos.png")
plt.show()

# ==============================================================================
# PARTE 6: CORRELAÇÃO ENGAJAMENTO VS GASTOS CEAP
# ==============================================================================

print("\n" + "="*80)
print("PARTE 6: CORRELAÇÃO ENGAJAMENTO VS GASTOS CEAP")
print("="*80)

df_corr = df_deputados[df_deputados['total_despesas_ceap'] > 0]

if len(df_corr) >= 10:
    corr_matrix = df_corr[['ies_score', 'total_proposicoes_saude', 'total_despesas_ceap']].corr()
    
    print(f"\n MATRIZ DE CORRELAÇÃO:")
    print(corr_matrix.round(3).to_string())
    
    corr_ies_despesas = corr_matrix.loc['ies_score', 'total_despesas_ceap']
    print(f"\n Correlação IES × Despesas CEAP: {corr_ies_despesas:.3f}")
    
    if abs(corr_ies_despesas) < 0.3:
        print("   → Correlação FRACA")
    elif abs(corr_ies_despesas) < 0.7:
        print("   → Correlação MODERADA")
    else:
        print("   → Correlação FORTE")
    
    # Visualização 5: Correlação
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    axes[0].scatter(df_corr['ies_score'], df_corr['total_despesas_ceap'], 
                    alpha=0.6, s=50, edgecolors='black', linewidth=0.5)
    
    z = np.polyfit(df_corr['ies_score'], df_corr['total_despesas_ceap'], 1)
    p = np.poly1d(z)
    x_line = np.linspace(df_corr['ies_score'].min(), df_corr['ies_score'].max(), 100)
    axes[0].plot(x_line, p(x_line), "r--", linewidth=2, label='Tendência')
    
    axes[0].set_xlabel('IES Score', fontsize=11)
    axes[0].set_ylabel('Total Despesas CEAP (R$)', fontsize=11)
    axes[0].set_title('Relação IES × Gastos CEAP', fontsize=12, fontweight='bold')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    axes[0].text(0.05, 0.95, f'Correlação: {corr_ies_despesas:.3f}', 
                 transform=axes[0].transAxes, fontsize=11, verticalalignment='top',
                 bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='coolwarm', 
                center=0, square=True, linewidths=1, ax=axes[1], 
                cbar_kws={"shrink": 0.8})
    axes[1].set_title('Matriz de Correlação', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('Store/grafico_correlacao_gastos.png', dpi=300, bbox_inches='tight')
    print("\n Gráfico salvo: Store/grafico_correlacao_gastos.png")
    plt.show()
else:
    print("\n  Dados insuficientes para análise de correlação")

# ==============================================================================
# PARTE 7: EXPORTAÇÃO DE RESULTADOS
# ==============================================================================

print("\n" + "="*80)
print("PARTE 7: EXPORTAÇÃO DE RESULTADOS")
print("="*80)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# Rankings
top_20.to_csv(f'Store/ranking_deputados_{timestamp}.csv', index=False, encoding='utf-8')
df_partidos.to_csv(f'Store/ranking_partidos_{timestamp}.csv', encoding='utf-8')

# Relatório resumido
with open(f'Store/relatorio_final_{timestamp}.txt', 'w', encoding='utf-8') as f:
    f.write("="*80 + "\n")
    f.write("RELATÓRIO FINAL - ENGAJAMENTO PARLAMENTAR EM SAÚDE (2020-2022)\n")
    f.write("="*80 + "\n\n")
    f.write(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
    f.write(f"Período analisado: 2020-2022 (Pandemia COVID-19)\n\n")
    
    f.write("1. PROPOSIÇÕES DE SAÚDE\n")
    f.write("-"*80 + "\n")
    f.write(f"   Total: {total_props}\n")
    f.write(f"   Aprovadas: {props_aprovadas} ({taxa_aprovacao:.1%})\n")
    f.write(f"   Por ano:\n")
    for ano, row in ano_stats.iterrows():
        f.write(f"      {ano}: {row['Total']} proposições, {row['Aprovadas']} aprovadas\n")
    
    f.write("\n2. DEPUTADOS\n")
    f.write("-"*80 + "\n")
    f.write(f"   Total analisados: {len(df_deputados)}\n")
    f.write(f"   IES médio: {df_deputados['ies_score'].mean():.3f}\n")
    f.write(f"   IES máximo: {df_deputados['ies_score'].max():.3f}\n")
    
    f.write("\n3. GASTOS CEAP\n")
    f.write("-"*80 + "\n")
    f.write(f"   Deputados com dados: {len(df_com_despesas)}\n")
    f.write(f"   Total gasto: R$ {df_com_despesas['total_despesas_ceap'].sum():,.2f}\n")
    f.write(f"   Média: R$ {df_com_despesas['total_despesas_ceap'].mean():,.2f}\n")
    
    f.write("\n4. TOP 10 DEPUTADOS POR IES\n")
    f.write("-"*80 + "\n")
    for i, row in top_20.head(10).iterrows():
        f.write(f"   {row['nome']} ({row['sigla_partido']}-{row['sigla_uf']}) - IES: {row['ies_score']:.3f}\n")
    
    f.write("\n5. TOP 10 PARTIDOS POR IES MÉDIO\n")
    f.write("-"*80 + "\n")
    for partido, row in df_partidos.head(10).iterrows():
        f.write(f"   {partido}: {row['ies_score']:.3f} (n={int(row['num_deputados'])})\n")
    
    if len(df_corr) >= 10:
        f.write("\n6. CORRELAÇÃO IES × GASTOS CEAP\n")
        f.write("-"*80 + "\n")
        f.write(f"   Correlação: {corr_ies_despesas:.3f}\n")
        if abs(corr_ies_despesas) < 0.3:
            f.write("   Interpretação: FRACA\n")
        elif abs(corr_ies_despesas) < 0.7:
            f.write("   Interpretação: MODERADA\n")
        else:
            f.write("   Interpretação: FORTE\n")

print(f"\n Arquivos exportados:")
print(f"   • Store/ranking_deputados_{timestamp}.csv")
print(f"   • Store/ranking_partidos_{timestamp}.csv")
print(f"   • Store/relatorio_final_{timestamp}.txt")
print(f"   • Store/grafico_*.png (5 gráficos)")

# ==============================================================================
# CONCLUSÕES
# ==============================================================================

print("\n" + "="*80)
print("CONCLUSÕES E INSIGHTS")
print("="*80)

print(f"\n PRINCIPAIS ACHADOS:")
print(f"\n1. PROPOSIÇÕES:")
print(f"   • {total_props} proposições de saúde no período")
print(f"   • Taxa de aprovação: {taxa_aprovacao:.1%}")
print(f"   • Ano com mais proposições: {ano_counts.idxmax()} ({ano_counts.max()} proposições)")

print(f"\n2. ENGAJAMENTO:")
print(f"   • IES médio: {df_deputados['ies_score'].mean():.3f}/10")
print(f"   • Deputado mais engajado: {top_20.iloc[0]['nome']} (IES: {top_20.iloc[0]['ies_score']:.3f})")
print(f"   • Partido mais engajado: {df_partidos.index[0]} (IES médio: {df_partidos.iloc[0]['ies_score']:.3f})")

print(f"\n3. GASTOS:")
print(f"   • Cobertura de dados CEAP: {len(df_com_despesas)/len(df_deputados):.1%}")
print(f"   • Gasto médio: R$ {df_com_despesas['total_despesas_ceap'].mean():,.2f}")

if len(df_corr) >= 10:
    print(f"\n4. CORRELAÇÃO:")
    print(f"   • IES × Gastos CEAP: {corr_ies_despesas:.3f} (", end="")
    if abs(corr_ies_despesas) < 0.3:
        print("FRACA)")
    elif abs(corr_ies_despesas) < 0.7:
        print("MODERADA)")
    else:
        print("FORTE)")

print(f"\n PRÓXIMOS PASSOS:")
print(f"   1. Validar manualmente amostra de 50 proposições")
print(f"   2. Expandir coleta de despesas CEAP")
print(f"   3. Desenvolver dashboard interativo")
print(f"   4. Análise temporal detalhada (trimestral)")
print(f"   5. Análise de redes de coautoria")

print("\n" + "="*80)
print("ANÁLISE CONCLUÍDA COM SUCESSO")
print("="*80)
print(f"Término: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
print("="*80)
