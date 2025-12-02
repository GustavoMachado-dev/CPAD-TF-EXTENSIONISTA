#!/usr/bin/env python3
"""
Script Principal - Análise Completa do Relatório CRISP-DM
Executa todo o fluxo de análise de forma automatizada
"""

import sys
import os
import time
from datetime import datetime

def print_header(titulo):
    """Imprime cabeçalho formatado"""
    print("\n" + "="*70)
    print(titulo.center(70))
    print("="*70)

def print_step(numero, total, descricao):
    """Imprime passo da execução"""
    print(f"\n[{numero}/{total}] {descricao}")
    print("-"*70)

def executar_com_tempo(funcao, *args, **kwargs):
    """Executa função e mede tempo"""
    inicio = time.time()
    resultado = funcao(*args, **kwargs)
    duracao = time.time() - inicio
    print(f"\n⏱  Tempo: {duracao:.2f}s")
    return resultado, duracao

def main():
    """Execução principal"""
    print_header("ANÁLISE COMPLETA - RELATÓRIO CRISP-DM")
    print(f"Início: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    
    tempo_total_inicio = time.time()
    
    # ========================================================================
    # CONFIGURAÇÃO
    # ========================================================================
    
    print_step(0, 4, "CONFIGURAÇÃO")
    
    print("\n Opções de execução:")
    print("  1. Análise RÁPIDA (teste com amostra)")
    print("  2. Análise COMPLETA (todos os dados)")
    print("  3. Apenas VISUALIZAÇÕES (usar dados existentes)")
    print("  4. Apenas VALIDAÇÃO (usar dados existentes)")
    
    try:
        opcao = input("\nEscolha uma opção (1-4): ").strip()
    except:
        print("\n  Usando opção padrão: 1 (Análise Rápida)")
        opcao = "1"
    
    # ========================================================================
    # PASSO 1: EXTRAÇÃO E ANÁLISE
    # ========================================================================
    
    if opcao in ["1", "2"]:
        print_step(1, 4, "EXTRAÇÃO E ANÁLISE DE DADOS")
        
        # Configura parâmetros
        if opcao == "1":
            print("\n Modo: ANÁLISE RÁPIDA")
            amostra_despesas = 20
            limite_proposicoes = 100
        else:
            print("\n Modo: ANÁLISE COMPLETA")
            print("  ATENÇÃO: Pode levar várias horas!")
            confirma = input("Deseja continuar? (s/n): ").strip().lower()
            if confirma != 's':
                print(" Análise cancelada.")
                return
            amostra_despesas = None
            limite_proposicoes = None
        
        # Executa análise
        print("\n Executando pipeline de extração...")
        
        # Importa e executa
        sys.path.append(os.path.abspath('..'))
        from Pipeline.DataExtractionPipeline import DataExtractionPipeline
        
        pipeline = DataExtractionPipeline(anos=[2020, 2021, 2022], id_legislatura=56)
        
        # Diagnóstico
        print("\n Diagnóstico da API...")
        diag = pipeline.diagnosticar_api()
        
        if not diag.get('deputados_ok'):
            print(" Erro na API. Abortando.")
            return
        
        # Extração
        df_deputados, df_proposicoes = executar_com_tempo(
            pipeline.executar_pipeline_completo,
            amostra_despesas=amostra_despesas,
            limite_proposicoes=limite_proposicoes
        )[0]
        
        print(f"\n Dados extraídos:")
        print(f"   - Deputados: {len(df_deputados)}")
        print(f"   - Proposições: {len(df_proposicoes)}")
        
        # Análises estatísticas
        print("\n Executando análises estatísticas...")
        
        # Proposições
        total_props = len(df_proposicoes)
        props_aprovadas = df_proposicoes['aprovada'].sum()
        taxa_aprovacao = props_aprovadas / total_props if total_props > 0 else 0
        
        print(f"\n Proposições:")
        print(f"   Total: {total_props}")
        print(f"   Aprovadas: {props_aprovadas} ({taxa_aprovacao:.1%})")
        
        # IES
        ies_medio = df_deputados['ies_score'].mean()
        ies_max = df_deputados['ies_score'].max()
        
        print(f"\n IES:")
        print(f"   Médio: {ies_medio:.3f}")
        print(f"   Máximo: {ies_max:.3f}")
        
        # Top 5
        print(f"\n Top 5 Deputados:")
        top_5 = df_deputados.nlargest(5, 'ies_score')
        for i, row in top_5.iterrows():
            print(f"   {row['nome']} ({row['sigla_partido']}) - {row['ies_score']:.3f}")
    
    # ========================================================================
    # PASSO 2: VALIDAÇÃO
    # ========================================================================
    
    if opcao in ["1", "2", "4"]:
        print_step(2, 4, "VALIDAÇÃO DE DADOS")
        
        print("\n Executando validação...")
        os.system("python validacao_dados.py")
    
    # ========================================================================
    # PASSO 3: VISUALIZAÇÕES
    # ========================================================================
    
    if opcao in ["1", "2", "3"]:
        print_step(3, 4, "GERAÇÃO DE VISUALIZAÇÕES")
        
        print("\n Gerando gráficos...")
        os.system("python visualizacoes_relatorio.py")
    
    # ========================================================================
    # PASSO 4: RELATÓRIO FINAL
    # ========================================================================
    
    print_step(4, 4, "RELATÓRIO FINAL")
    
    tempo_total = time.time() - tempo_total_inicio
    
    print(f"\n ANÁLISE CONCLUÍDA COM SUCESSO!")
    print(f"\n⏱  Tempo total: {tempo_total:.2f}s ({tempo_total/60:.1f} minutos)")
    
    print(f"\n Arquivos gerados em Store/:")
    print(f"   • deputados_engajamento_*.csv")
    print(f"   • proposicoes_saude_*.csv")
    print(f"   • ranking_deputados_*.csv")
    print(f"   • ranking_partidos_*.csv")
    print(f"   • relatorio_resumo_*.txt")
    print(f"   • validacao_dados_*.txt")
    print(f"   • grafico_*.png (6 gráficos)")
    
    print(f"\n Próximos passos:")
    print(f"   1. Revisar gráficos em Store/")
    print(f"   2. Validar manualmente amostra de proposições")
    print(f"   3. Incorporar resultados no relatório CRISP-DM")
    print(f"   4. Desenvolver dashboard (Power BI/Tableau)")
    
    print_header("FIM DA ANÁLISE")
    print(f"Término: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  Análise interrompida pelo usuário.")
    except Exception as e:
        print(f"\n\n Erro durante execução: {e}")
        import traceback
        traceback.print_exc()
