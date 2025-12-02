"""
Visualizações para o Relatório CRISP-DM
Gráficos e análises visuais conforme especificado no relatório
"""

import sys
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sys.path.append(os.path.abspath('..'))

# Configurações de visualização
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10

def carregar_dados_mais_recentes():
    """Carrega os CSVs mais recentes da pasta Store"""
    store_dir = "Store"
    
    # Encontra arquivos mais recentes
    import glob
    deps_files = glob.glob(f"{store_dir}/deputados_engajamento_*.csv")
    props_files = glob.glob(f"{store_dir}/proposicoes_saude_*.csv")
    
    if not deps_files or not props_files:
        print(" Arquivos não encontrados. Execute primeiro o pipeline.")
        return None, None
    
    df_deputados = pd.read_csv(sorted(deps_files)[-1])
    df_proposicoes = pd.read_csv(sorted(props_files)[-1])
    
    print(f" Dados carregados:")
    print(f"   - Deputados: {len(df_deputados)}")
    print(f"   - Proposições: {len(df_proposicoes)}")
    
    return df_deputados, df_proposicoes

def plot_distribuicao_ies(df_deputados, save=True):
    """Gráfico 1: Distribuição do IES"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Histograma
    axes[0].hist(df_deputados['ies_score'], bins=30, edgecolor='black', alpha=0.7)
    axes[0].axvline(df_deputados['ies_score'].mean(), color='red', 
                    linestyle='--', linewidth=2, label=f"Média: {df_deputados['ies_score'].mean():.2f}")
    axes[0].axvline(df_deputados['ies_score'].median(), color='green', 
                    linestyle='--', linewidth=2, label=f"Mediana: {df_deputados['ies_score'].median():.2f}")
    axes[0].set_xlabel('IES Score')
    axes[0].set_ylabel('Frequência')
    axes[0].set_title('Distribuição do Índice de Engajamento em Saúde')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Boxplot
    axes[1].boxplot(df_deputados['ies_score'], vert=True)
    axes[1].set_ylabel('IES Score')
    axes[1].set_title('Boxplot do IES')
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    if save:
        plt.savefig('Store/grafico_distribuicao_ies.png', dpi=300, bbox_inches='tight')
    plt.show()

def plot_top_deputados(df_deputados, n=15, save=True):
    """Gráfico 2: Top N deputados por IES"""
    top_n = df_deputados.nlargest(n, 'ies_score')
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    colors = plt.cm.viridis(np.linspace(0, 1, len(top_n)))
    bars = ax.barh(range(len(top_n)), top_n['ies_score'], color=colors)
    
    labels = [f"{row['nome']}\n({row['sigla_partido']}-{row['sigla_uf']})" 
              for _, row in top_n.iterrows()]
    ax.set_yticks(range(len(top_n)))
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlabel('IES Score', fontsize=11)
    ax.set_title(f'Top {n} Deputados por Índice de Engajamento em Saúde', fontsize=13, fontweight='bold')
    ax.invert_yaxis()
    ax.grid(True, axis='x', alpha=0.3)
    
    # Adiciona valores nas barras
    for i, (bar, val) in enumerate(zip(bars, top_n['ies_score'])):
        ax.text(val + 0.1, i, f'{val:.2f}', va='center', fontsize=9)
    
    plt.tight_layout()
    if save:
        plt.savefig('Store/grafico_top_deputados.png', dpi=300, bbox_inches='tight')
    plt.show()

def plot_proposicoes_ano(df_proposicoes, save=True):
    """Gráfico 3: Proposições por ano"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Volume por ano
    ano_counts = df_proposicoes.groupby('ano').size()
    axes[0].bar(ano_counts.index, ano_counts.values, color='steelblue', edgecolor='black')
    axes[0].set_xlabel('Ano')
    axes[0].set_ylabel('Número de Proposições')
    axes[0].set_title('Volume de Proposições de Saúde por Ano')
    axes[0].grid(True, alpha=0.3)
    
    # Adiciona valores nas barras
    for i, v in enumerate(ano_counts.values):
        axes[0].text(ano_counts.index[i], v + 5, str(v), ha='center', fontweight='bold')
    
    # Taxa de aprovação por ano
    ano_aprovacao = df_proposicoes.groupby('ano')['aprovada'].mean()
    axes[1].bar(ano_aprovacao.index, ano_aprovacao.values, color='green', edgecolor='black', alpha=0.7)
    axes[1].set_xlabel('Ano')
    axes[1].set_ylabel('Taxa de Aprovação')
    axes[1].set_title('Taxa de Aprovação de Proposições por Ano')
    axes[1].set_ylim(0, 1)
    axes[1].grid(True, alpha=0.3)
    
    # Adiciona percentuais
    for i, v in enumerate(ano_aprovacao.values):
        axes[1].text(ano_aprovacao.index[i], v + 0.02, f'{v:.1%}', ha='center', fontweight='bold')
    
    plt.tight_layout()
    if save:
        plt.savefig('Store/grafico_proposicoes_ano.png', dpi=300, bbox_inches='tight')
    plt.show()

def plot_ranking_partidos(df_deputados, min_deputados=3, n=12, save=True):
    """Gráfico 4: Ranking de partidos por IES médio"""
    df_partidos = df_deputados.groupby('sigla_partido').agg({
        'id': 'count',
        'ies_score': 'mean'
    }).rename(columns={'id': 'num_deputados'})
    
    df_partidos = df_partidos[df_partidos['num_deputados'] >= min_deputados]
    df_partidos = df_partidos.sort_values('ies_score', ascending=False).head(n)
    
    fig, ax = plt.subplots(figsize=(12, 7))
    
    colors = plt.cm.RdYlGn(np.linspace(0.3, 0.9, len(df_partidos)))
    bars = ax.bar(range(len(df_partidos)), df_partidos['ies_score'], color=colors, edgecolor='black')
    
    ax.set_xticks(range(len(df_partidos)))
    ax.set_xticklabels(df_partidos.index, rotation=45, ha='right')
    ax.set_ylabel('IES Médio', fontsize=11)
    ax.set_title(f'Top {n} Partidos por IES Médio (mín. {min_deputados} deputados)', 
                 fontsize=13, fontweight='bold')
    ax.grid(True, axis='y', alpha=0.3)
    
    # Adiciona valores e número de deputados
    for i, (bar, partido) in enumerate(zip(bars, df_partidos.index)):
        ies = df_partidos.loc[partido, 'ies_score']
        n_deps = df_partidos.loc[partido, 'num_deputados']
        ax.text(i, ies + 0.05, f'{ies:.2f}\n(n={int(n_deps)})', 
                ha='center', va='bottom', fontsize=8)
    
    plt.tight_layout()
    if save:
        plt.savefig('Store/grafico_ranking_partidos.png', dpi=300, bbox_inches='tight')
    plt.show()

def plot_correlacao_gastos(df_deputados, save=True):
    """Gráfico 5: Correlação IES vs Gastos CEAP"""
    df_corr = df_deputados[df_deputados['total_despesas_ceap'] > 0]
    
    if len(df_corr) < 10:
        print(" Dados insuficientes para gráfico de correlação")
        return
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Scatter plot
    axes[0].scatter(df_corr['ies_score'], df_corr['total_despesas_ceap'], 
                    alpha=0.6, s=50, edgecolors='black', linewidth=0.5)
    
    # Linha de tendência
    z = np.polyfit(df_corr['ies_score'], df_corr['total_despesas_ceap'], 1)
    p = np.poly1d(z)
    x_line = np.linspace(df_corr['ies_score'].min(), df_corr['ies_score'].max(), 100)
    axes[0].plot(x_line, p(x_line), "r--", linewidth=2, label='Tendência')
    
    axes[0].set_xlabel('IES Score')
    axes[0].set_ylabel('Total Despesas CEAP (R$)')
    axes[0].set_title('Relação entre Engajamento e Gastos CEAP')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Correlação
    corr = df_corr['ies_score'].corr(df_corr['total_despesas_ceap'])
    axes[0].text(0.05, 0.95, f'Correlação: {corr:.3f}', 
                 transform=axes[0].transAxes, fontsize=11, 
                 verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    # Heatmap de correlação
    corr_matrix = df_corr[['ies_score', 'total_proposicoes_saude', 'total_despesas_ceap']].corr()
    sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='coolwarm', 
                center=0, square=True, linewidths=1, ax=axes[1], 
                cbar_kws={"shrink": 0.8})
    axes[1].set_title('Matriz de Correlação')
    
    plt.tight_layout()
    if save:
        plt.savefig('Store/grafico_correlacao_gastos.png', dpi=300, bbox_inches='tight')
    plt.show()

def plot_proposicoes_tipo(df_proposicoes, n=10, save=True):
    """Gráfico 6: Proposições por tipo"""
    tipo_stats = df_proposicoes.groupby('siglaTipo').agg({
        'id': 'count',
        'aprovada': 'sum'
    }).sort_values('id', ascending=False).head(n)
    tipo_stats.columns = ['Total', 'Aprovadas']
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = np.arange(len(tipo_stats))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, tipo_stats['Total'], width, label='Total', 
                   color='steelblue', edgecolor='black')
    bars2 = ax.bar(x + width/2, tipo_stats['Aprovadas'], width, label='Aprovadas', 
                   color='green', edgecolor='black', alpha=0.7)
    
    ax.set_xlabel('Tipo de Proposição')
    ax.set_ylabel('Quantidade')
    ax.set_title(f'Top {n} Tipos de Proposições de Saúde')
    ax.set_xticks(x)
    ax.set_xticklabels(tipo_stats.index, rotation=45, ha='right')
    ax.legend()
    ax.grid(True, axis='y', alpha=0.3)
    
    # Adiciona valores
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom', fontsize=8)
    
    plt.tight_layout()
    if save:
        plt.savefig('Store/grafico_proposicoes_tipo.png', dpi=300, bbox_inches='tight')
    plt.show()

# ============================================================================
# EXECUÇÃO PRINCIPAL
# ============================================================================

if __name__ == "__main__":
    print("="*70)
    print("GERAÇÃO DE VISUALIZAÇÕES - RELATÓRIO CRISP-DM")
    print("="*70)
    
    # Carrega dados
    df_deputados, df_proposicoes = carregar_dados_mais_recentes()
    
    if df_deputados is None:
        sys.exit(1)
    
    print("\n Gerando gráficos...")
    
    # Gera todos os gráficos
    print("\n[1/6] Distribuição do IES...")
    plot_distribuicao_ies(df_deputados)
    
    print("[2/6] Top deputados...")
    plot_top_deputados(df_deputados, n=15)
    
    print("[3/6] Proposições por ano...")
    plot_proposicoes_ano(df_proposicoes)
    
    print("[4/6] Ranking de partidos...")
    plot_ranking_partidos(df_deputados, min_deputados=3, n=12)
    
    print("[5/6] Correlação com gastos...")
    plot_correlacao_gastos(df_deputados)
    
    print("[6/6] Proposições por tipo...")
    plot_proposicoes_tipo(df_proposicoes, n=10)
    
    print("\n Todos os gráficos foram salvos em Store/")
    print("="*70)
