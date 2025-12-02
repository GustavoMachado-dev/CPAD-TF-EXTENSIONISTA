"""
Validação de Dados - Conforme Relatório CRISP-DM
Verifica qualidade e completude dos dados extraídos
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime

sys.path.append(os.path.abspath('..'))

def validar_deputados(df):
    """Valida base de deputados"""
    print("\n" + "="*70)
    print("VALIDAÇÃO: DEPUTADOS")
    print("="*70)
    
    total = len(df)
    print(f"\n Total de registros: {total}")
    
    # Completude
    print(f"\n Completude:")
    for col in ['id', 'nome', 'sigla_partido', 'sigla_uf']:
        nulos = df[col].isna().sum()
        pct = (1 - nulos/total) * 100
        status = "" if pct >= 95 else "" if pct >= 80 else ""
        print(f"  {status} {col}: {pct:.1f}% completo ({nulos} nulos)")
    
    # Unicidade
    print(f"\n Unicidade:")
    duplicados = df['id'].duplicated().sum()
    pct_unicos = (1 - duplicados/total) * 100
    status = "" if duplicados == 0 else ""
    print(f"  {status} IDs únicos: {pct_unicos:.1f}% ({duplicados} duplicados)")
    
    # Consistência
    print(f"\n Consistência:")
    partidos_validos = df['sigla_partido'].notna().sum()
    ufs_validas = df['sigla_uf'].str.len().eq(2).sum()
    print(f"   Partidos válidos: {partidos_validos}/{total}")
    print(f"   UFs válidas (2 letras): {ufs_validas}/{total}")
    
    # IES
    if 'ies_score' in df.columns:
        print(f"\n IES Score:")
        ies_validos = df['ies_score'].between(0, 10).sum()
        ies_nulos = df['ies_score'].isna().sum()
        print(f"   Scores válidos (0-10): {ies_validos}/{total}")
        print(f"  {'' if ies_nulos == 0 else ''} Scores nulos: {ies_nulos}")
        print(f"   IES médio: {df['ies_score'].mean():.3f}")
        print(f"   IES mediano: {df['ies_score'].median():.3f}")
    
    return {
        'total': total,
        'duplicados': duplicados,
        'ies_medio': df['ies_score'].mean() if 'ies_score' in df.columns else None
    }

def validar_proposicoes(df):
    """Valida base de proposições"""
    print("\n" + "="*70)
    print("VALIDAÇÃO: PROPOSIÇÕES")
    print("="*70)
    
    total = len(df)
    print(f"\n Total de registros: {total}")
    
    # Completude
    print(f"\n Completude:")
    for col in ['id', 'siglaTipo', 'ano', 'ementa']:
        nulos = df[col].isna().sum()
        pct = (1 - nulos/total) * 100
        status = "" if pct >= 95 else ""
        print(f"  {status} {col}: {pct:.1f}% completo ({nulos} nulos)")
    
    # Atualidade (período correto)
    print(f"\n Atualidade:")
    if 'ano' in df.columns:
        anos_validos = df['ano'].between(2020, 2022).sum()
        pct_validos = (anos_validos/total) * 100
        status = "" if pct_validos == 100 else ""
        print(f"  {status} Anos no período 2020-2022: {pct_validos:.1f}%")
        print(f"   Distribuição por ano:")
        for ano, count in df['ano'].value_counts().sort_index().items():
            print(f"      {ano}: {count} proposições")
    
    # Aprovação
    if 'aprovada' in df.columns:
        print(f"\n Status de Aprovação:")
        aprovadas = df['aprovada'].sum()
        taxa = aprovadas / total
        print(f"   Aprovadas: {aprovadas}/{total} ({taxa:.1%})")
        print(f"   Não aprovadas: {total - aprovadas}/{total} ({1-taxa:.1%})")
    
    # Tipos
    print(f"\n Tipos de Proposições:")
    top_tipos = df['siglaTipo'].value_counts().head(5)
    for tipo, count in top_tipos.items():
        print(f"  • {tipo}: {count} ({count/total:.1%})")
    
    return {
        'total': total,
        'aprovadas': df['aprovada'].sum() if 'aprovada' in df.columns else 0,
        'taxa_aprovacao': df['aprovada'].mean() if 'aprovada' in df.columns else 0
    }

def validar_despesas(df):
    """Valida dados de despesas CEAP"""
    print("\n" + "="*70)
    print("VALIDAÇÃO: DESPESAS CEAP")
    print("="*70)
    
    total = len(df)
    com_despesas = (df['total_despesas_ceap'] > 0).sum()
    sem_despesas = total - com_despesas
    
    print(f"\n Cobertura de Dados:")
    print(f"   Deputados com despesas: {com_despesas}/{total} ({com_despesas/total:.1%})")
    print(f"    Deputados sem despesas: {sem_despesas}/{total} ({sem_despesas/total:.1%})")
    
    if com_despesas > 0:
        df_com = df[df['total_despesas_ceap'] > 0]
        print(f"\n Estatísticas de Gastos:")
        print(f"  Total gasto: R$ {df_com['total_despesas_ceap'].sum():,.2f}")
        print(f"  Média: R$ {df_com['total_despesas_ceap'].mean():,.2f}")
        print(f"  Mediana: R$ {df_com['total_despesas_ceap'].median():,.2f}")
        print(f"  Mínimo: R$ {df_com['total_despesas_ceap'].min():,.2f}")
        print(f"  Máximo: R$ {df_com['total_despesas_ceap'].max():,.2f}")
        
        # Outliers
        q1 = df_com['total_despesas_ceap'].quantile(0.25)
        q3 = df_com['total_despesas_ceap'].quantile(0.75)
        iqr = q3 - q1
        outliers = ((df_com['total_despesas_ceap'] < q1 - 1.5*iqr) | 
                    (df_com['total_despesas_ceap'] > q3 + 1.5*iqr)).sum()
        print(f"\n    Outliers detectados: {outliers} ({outliers/com_despesas:.1%})")
    
    return {
        'com_despesas': com_despesas,
        'sem_despesas': sem_despesas,
        'cobertura': com_despesas/total if total > 0 else 0
    }

def validar_correlacao(df):
    """Valida correlação entre variáveis"""
    print("\n" + "="*70)
    print("VALIDAÇÃO: CORRELAÇÃO")
    print("="*70)
    
    df_corr = df[df['total_despesas_ceap'] > 0]
    
    if len(df_corr) < 10:
        print("\n  Dados insuficientes para análise de correlação")
        return {'valido': False}
    
    print(f"\n Amostra para correlação: {len(df_corr)} deputados")
    
    # Calcula correlações
    corr_ies_despesas = df_corr['ies_score'].corr(df_corr['total_despesas_ceap'])
    corr_props_despesas = df_corr['total_proposicoes_saude'].corr(df_corr['total_despesas_ceap'])
    corr_ies_props = df_corr['ies_score'].corr(df_corr['total_proposicoes_saude'])
    
    print(f"\n Correlações:")
    print(f"  IES × Despesas CEAP: {corr_ies_despesas:.3f}", end="")
    if abs(corr_ies_despesas) < 0.3:
        print(" (FRACA)")
    elif abs(corr_ies_despesas) < 0.7:
        print(" (MODERADA)")
    else:
        print(" (FORTE)")
    
    print(f"  Proposições × Despesas: {corr_props_despesas:.3f}")
    print(f"  IES × Proposições: {corr_ies_props:.3f}")
    
    return {
        'valido': True,
        'corr_ies_despesas': corr_ies_despesas,
        'n_amostra': len(df_corr)
    }

def gerar_relatorio_validacao(resultados):
    """Gera relatório consolidado de validação"""
    print("\n" + "="*70)
    print("RELATÓRIO DE VALIDAÇÃO - RESUMO")
    print("="*70)
    
    print(f"\n DADOS VALIDADOS:")
    print(f"  • Deputados: {resultados['deputados']['total']}")
    print(f"  • Proposições: {resultados['proposicoes']['total']}")
    print(f"  • Cobertura CEAP: {resultados['despesas']['cobertura']:.1%}")
    
    print(f"\n MÉTRICAS PRINCIPAIS:")
    print(f"  • IES médio: {resultados['deputados']['ies_medio']:.3f}")
    print(f"  • Taxa de aprovação: {resultados['proposicoes']['taxa_aprovacao']:.1%}")
    print(f"  • Proposições aprovadas: {resultados['proposicoes']['aprovadas']}")
    
    print(f"\n QUALIDADE DOS DADOS:")
    
    # Critérios de qualidade
    criterios = []
    
    # Completude
    if resultados['deputados']['duplicados'] == 0:
        criterios.append(" Sem duplicatas em deputados")
    else:
        criterios.append(f"  {resultados['deputados']['duplicados']} duplicatas em deputados")
    
    # Cobertura CEAP
    if resultados['despesas']['cobertura'] >= 0.1:
        criterios.append(f" Cobertura CEAP adequada ({resultados['despesas']['cobertura']:.1%})")
    else:
        criterios.append(f"  Cobertura CEAP baixa ({resultados['despesas']['cobertura']:.1%})")
    
    # Correlação
    if resultados['correlacao']['valido']:
        criterios.append(" Correlação calculada com sucesso")
    else:
        criterios.append("  Dados insuficientes para correlação")
    
    for criterio in criterios:
        print(f"  {criterio}")
    
    print(f"\n  LIMITAÇÕES IDENTIFICADAS:")
    print(f"  • Deputados sem dados CEAP: {resultados['despesas']['sem_despesas']}")
    print(f"  • Classificação de aprovação baseada em keywords")
    print(f"  • Período limitado: 2020-2022")
    
    print(f"\n RECOMENDAÇÕES:")
    print(f"  1. Validar manualmente amostra de 50 proposições")
    print(f"  2. Expandir coleta de despesas CEAP")
    print(f"  3. Verificar outliers em gastos")
    print(f"  4. Considerar fonte alternativa para despesas")

def main():
    """Execução principal"""
    print("="*70)
    print("VALIDAÇÃO DE DADOS - RELATÓRIO CRISP-DM")
    print("="*70)
    print(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    
    # Carrega dados mais recentes
    import glob
    
    deps_files = glob.glob("Store/deputados_engajamento_*.csv")
    props_files = glob.glob("Store/proposicoes_saude_*.csv")
    
    if not deps_files or not props_files:
        print("\n Arquivos não encontrados.")
        print("Execute primeiro: python analise_relatorio.py")
        return
    
    df_deputados = pd.read_csv(sorted(deps_files)[-1])
    df_proposicoes = pd.read_csv(sorted(props_files)[-1])
    
    print(f"\n Dados carregados:")
    print(f"  • {sorted(deps_files)[-1]}")
    print(f"  • {sorted(props_files)[-1]}")
    
    # Executa validações
    resultados = {
        'deputados': validar_deputados(df_deputados),
        'proposicoes': validar_proposicoes(df_proposicoes),
        'despesas': validar_despesas(df_deputados),
        'correlacao': validar_correlacao(df_deputados)
    }
    
    # Relatório consolidado
    gerar_relatorio_validacao(resultados)
    
    # Salva relatório
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    with open(f'Store/validacao_dados_{timestamp}.txt', 'w', encoding='utf-8') as f:
        f.write("RELATÓRIO DE VALIDAÇÃO DE DADOS\n")
        f.write("="*70 + "\n\n")
        f.write(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n")
        f.write(f"RESUMO:\n")
        f.write(f"  Deputados: {resultados['deputados']['total']}\n")
        f.write(f"  Proposições: {resultados['proposicoes']['total']}\n")
        f.write(f"  IES médio: {resultados['deputados']['ies_medio']:.3f}\n")
        f.write(f"  Taxa aprovação: {resultados['proposicoes']['taxa_aprovacao']:.1%}\n")
        f.write(f"  Cobertura CEAP: {resultados['despesas']['cobertura']:.1%}\n")
    
    print(f"\n Relatório salvo: Store/validacao_dados_{timestamp}.txt")
    print("\n" + "="*70)

if __name__ == "__main__":
    main()
