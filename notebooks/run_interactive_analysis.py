#!/usr/bin/env python3
"""
Runner for the interactive analysis notebook. Executes core steps using Store CSVs
"""
import os
import sys
from datetime import datetime
import pandas as pd
import numpy as np

ROOT = os.path.dirname(os.path.dirname(__file__))
STORE = os.path.join(ROOT, 'Store')
DEP_PATH = os.path.join(STORE, 'deputados_engajamento_20251125_183805.csv')
PROP_PATH = os.path.join(STORE, 'proposicoes_saude_20251125_183805.csv')


def main():
    print('Runner: Analise Interativa - Iniciando')
    df_deputados = pd.read_csv(DEP_PATH, encoding='utf-8')
    df_proposicoes = pd.read_csv(PROP_PATH, encoding='utf-8')

    # Deduplicate
    df_deputados = df_deputados.sort_values(by=['id']).drop_duplicates(subset=['id'], keep='last').reset_index(drop=True)

    # Ensure columns
    for col in ['total_proposicoes_saude','proposicoes_saude_aprovadas','taxa_aprovacao_saude','total_despesas_ceap','total_discursos_saude']:
        if col not in df_deputados.columns:
            df_deputados[col] = 0

    # DL
    max_props = max(1, df_deputados['total_proposicoes_saude'].max())
    max_taxa = max(1e-6, df_deputados['taxa_aprovacao_saude'].max())
    df_deputados['dl_norm'] = (df_deputados['total_proposicoes_saude'] / max_props)*0.7 + (df_deputados['taxa_aprovacao_saude'] / max_taxa)*0.3
    df_deputados['DL'] = df_deputados['dl_norm'] * 10

    max_disc = max(1, df_deputados['total_discursos_saude'].max())
    df_deputados['DC'] = (df_deputados['total_discursos_saude'] / max_disc) * 10
    df_deputados['DD'] = 0.0
    df_deputados['DO'] = 0.0
    df_deputados['ies_calc'] = 0.40*df_deputados['DL'] + 0.30*df_deputados['DD'] + 0.15*df_deputados['DC'] + 0.15*df_deputados['DO']

    # party agg
    party_agg = df_deputados.groupby('sigla_partido').agg({
        'id':'count',
        'ies_calc':'mean',
        'total_proposicoes_saude':'sum',
        'proposicoes_saude_aprovadas':'sum',
        'taxa_aprovacao_saude':'mean',
        'total_despesas_ceap':'mean'
    }).rename(columns={'id':'num_deputados','ies_calc':'ies_medio','total_despesas_ceap':'gasto_medio_ceap'})

    party_agg = party_agg.sort_values('ies_medio',ascending=False)

    # correlation
    corr_df = df_deputados[['ies_calc','total_despesas_ceap']].replace([np.inf,-np.inf], np.nan).dropna()
    corr = corr_df.corr().loc['ies_calc','total_despesas_ceap'] if not corr_df.empty else np.nan

    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    out_dep = os.path.join(STORE, f'ranking_deputados_ies_{ts}.csv')
    out_part = os.path.join(STORE, f'ranking_partidos_ies_{ts}.csv')

    df_deputados.sort_values('ies_calc', ascending=False)[['id','nome','sigla_partido','sigla_uf','ies_calc','total_proposicoes_saude','proposicoes_saude_aprovadas','taxa_aprovacao_saude','total_despesas_ceap']].to_csv(out_dep, index=False, encoding='utf-8')
    party_agg.to_csv(out_part, encoding='utf-8')

    print('\nResumo:')
    print(f'  Deputados processados: {len(df_deputados)}')
    print(f'  Proposicoes carregadas: {len(df_proposicoes)}')
    print(f'  Correlacao IES x Gasto CEAP: {corr}')
    print(f'  Exportados: {out_dep}, {out_part}')


if __name__ == '__main__':
    main()
