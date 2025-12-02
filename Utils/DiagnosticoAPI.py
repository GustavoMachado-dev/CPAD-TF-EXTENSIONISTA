"""
DiagnosticoAPI

Script para diagnosticar problemas com a API da Câmara.
Testa endpoints críticos e identifica bloqueadores.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from Service.DeputadoService import DeputadoService
from Service.ProposicaoService import ProposicaoService

class DiagnosticoAPI:
    """Diagnóstico de endpoints da API"""
    
    # Deputados conhecidos (líderes partidários com mandato ativo)
    DEPUTADOS_TESTE = [
        {'id': 141428, 'nome': 'Arthur Lira', 'partido': 'PP-AL'},
        {'id': 178957, 'nome': 'Marcelo Ramos', 'partido': 'PSD-AM'},
        {'id': 74693, 'nome': 'Rodrigo Maia', 'partido': 'DEM-RJ'},
        {'id': 204554, 'nome': 'Abílio Santana', 'partido': 'PL-BA'},
        {'id': 220000, 'nome': 'Nikolas Ferreira', 'partido': 'PL-MG'}
    ]
    
    @staticmethod
    def diagnosticar_ceap():
        """Testa endpoint de despesas CEAP"""
        print("\n === DIAGNÓSTICO CEAP ===\n")
        
        anos = [2020, 2021, 2022]
        resultados = []
        
        for dep in DiagnosticoAPI.DEPUTADOS_TESTE:
            print(f"Testando {dep['nome']} ({dep['partido']}) - ID: {dep['id']}")
            
            total_despesas = 0
            for ano in anos:
                despesas = DeputadoService.obter_despesas_deputado(dep['id'], ano)
                total_despesas += len(despesas)
                
                if despesas:
                    print(f"   {ano}: {len(despesas)} despesas")
                    # Mostra primeira despesa como exemplo
                    if len(despesas) > 0:
                        primeira = despesas[0]
                        print(f"     Exemplo: {primeira.get('tipoDespesa')} - R$ {primeira.get('valorLiquido', 0):.2f}")
                else:
                    print(f"   {ano}: 0 despesas")
            
            resultados.append({
                'id': dep['id'],
                'nome': dep['nome'],
                'total': total_despesas
            })
            print()
        
        # Resumo
        print("\n === RESUMO ===")
        deputados_com_dados = sum(1 for r in resultados if r['total'] > 0)
        print(f"Deputados com despesas: {deputados_com_dados}/{len(resultados)}")
        
        if deputados_com_dados == 0:
            print("\n BLOQUEADOR: Nenhum deputado retornou despesas CEAP")
            print("   Possíveis causas:")
            print("   1. Problema na API")
            print("   2. Parâmetros incorretos")
            print("   3. Deputados sem mandato no período")
        else:
            print(f"\n Endpoint CEAP funcional ({deputados_com_dados}/{len(resultados)} deputados)")
        
        return resultados
    
    @staticmethod
    def diagnosticar_vinculacao():
        """Testa vinculação proposições-deputados"""
        print("\n === DIAGNÓSTICO VINCULAÇÃO ===\n")
        
        # Testa com uma proposição conhecida
        id_proposicao = 2332037  # PEC 18/2022
        
        print(f"Testando proposição ID: {id_proposicao}")
        autores = ProposicaoService.obter_autores_proposicao(id_proposicao)
        
        if not autores:
            print(" Nenhum autor encontrado")
            return False
        
        print(f" {len(autores)} autor(es) encontrado(s)\n")
        
        for i, autor in enumerate(autores, 1):
            print(f"Autor {i}:")
            print(f"  Nome: {autor.get('nome')}")
            print(f"  Tipo: {autor.get('tipo')}")
            print(f"  codTipo: {autor.get('codTipo')}")
            print(f"  URI: {autor.get('uri')}")
            print(f"  idDeputado (extraído): {autor.get('idDeputado')}")
            print()
        
        # Verifica se extração de ID funcionou
        ids_extraidos = [a.get('idDeputado') for a in autores if a.get('idDeputado')]
        
        if ids_extraidos:
            print(f" Extração de ID funcionando: {len(ids_extraidos)} IDs extraídos")
            return True
        else:
            print(" BLOQUEADOR: Extração de ID da URI falhou")
            return False
    
    @staticmethod
    def diagnosticar_classificacao_aprovacao():
        """Testa classificação de aprovação"""
        print("\n === DIAGNÓSTICO CLASSIFICAÇÃO DE APROVAÇÃO ===\n")
        
        # Proposições de teste (conhecidas)
        proposicoes_teste = [
            {'id': 2332037, 'esperado': False, 'descricao': 'PEC 18/2022 (não aprovada)'},
            # Adicionar mais proposições conhecidas aqui
        ]
        
        acertos = 0
        for prop in proposicoes_teste:
            print(f"Testando: {prop['descricao']}")
            tramitacoes = ProposicaoService.obter_tramitacoes_proposicao(prop['id'])
            aprovada = ProposicaoService.verificar_aprovacao(tramitacoes)
            
            if aprovada == prop['esperado']:
                print(f"   Classificação correta: {aprovada}")
                acertos += 1
            else:
                print(f"   Classificação incorreta: {aprovada} (esperado: {prop['esperado']})")
            print()
        
        precisao = (acertos / len(proposicoes_teste)) * 100 if proposicoes_teste else 0
        print(f" Precisão: {precisao:.1f}% ({acertos}/{len(proposicoes_teste)})")
        
        if precisao < 85:
            print("  Precisão abaixo do ideal (< 85%)")
        else:
            print(" Precisão adequada")
        
        return precisao
    
    @staticmethod
    def executar_diagnostico_completo():
        """Executa todos os diagnósticos"""
        print("=" * 60)
        print("DIAGNÓSTICO COMPLETO DA API")
        print("=" * 60)
        
        # 1. CEAP
        resultados_ceap = DiagnosticoAPI.diagnosticar_ceap()
        
        # 2. Vinculação
        vinculacao_ok = DiagnosticoAPI.diagnosticar_vinculacao()
        
        # 3. Classificação
        precisao = DiagnosticoAPI.diagnosticar_classificacao_aprovacao()
        
        # Resumo final
        print("\n" + "=" * 60)
        print("RESUMO FINAL")
        print("=" * 60)
        
        bloqueadores = []
        
        # Verifica CEAP
        deputados_com_ceap = sum(1 for r in resultados_ceap if r['total'] > 0)
        if deputados_com_ceap == 0:
            bloqueadores.append(" CEAP não retorna dados")
        else:
            print(f" CEAP: {deputados_com_ceap}/{len(resultados_ceap)} deputados com dados")
        
        # Verifica vinculação
        if not vinculacao_ok:
            bloqueadores.append(" Vinculação proposições-deputados falha")
        else:
            print(" Vinculação: Extração de ID funcionando")
        
        # Verifica classificação
        if precisao < 85:
            bloqueadores.append(f"  Classificação de aprovação: {precisao:.1f}% (< 85%)")
        else:
            print(f" Classificação: {precisao:.1f}% de precisão")
        
        # Resultado final
        print("\n" + "=" * 60)
        if bloqueadores:
            print("  BLOQUEADORES IDENTIFICADOS:")
            for bloq in bloqueadores:
                print(f"   {bloq}")
        else:
            print(" TODOS OS TESTES PASSARAM!")
        print("=" * 60)


if __name__ == "__main__":
    DiagnosticoAPI.executar_diagnostico_completo()
