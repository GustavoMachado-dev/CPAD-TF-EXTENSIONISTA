"""
DataExtractionPipeline

Pipeline completo de extração de dados para o projeto CPAD.
Extrai dados de deputados, proposições, despesas e calcula IES.
"""

import sys
import os
import pandas as pd
from typing import List, Dict
from datetime import datetime
import time

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from Service.DeputadoService import DeputadoService
from Service.ProposicaoService import ProposicaoService
from Service.EngajamentoService import EngajamentoService
from Model.Data.Deputado import Deputado


class DataExtractionPipeline:
    """Pipeline de extração completo"""
    
    def __init__(self, anos: List[int] = [2020, 2021, 2022], id_legislatura: int = 56):
        """
        Inicializa o pipeline.
        
        Args:
            anos: Anos do período de análise (pandemia)
            id_legislatura: ID da legislatura (56 = 2019-2023)
        """
        self.anos = anos
        self.id_legislatura = id_legislatura
        self.deputados: List[Deputado] = []
        self.proposicoes: List[Dict] = []
        self.diagnostico = {}
    
    def diagnosticar_api(self):
        """Testa conectividade e performance da API"""
        print("\n === DIAGNÓSTICO DA API ===")
        
        # Teste 1: Conectividade básica
        start = time.time()
        try:
            test_deps = DeputadoService.obter_todos_deputados(self.id_legislatura, limite=5)
            self.diagnostico['deputados_ok'] = True
            self.diagnostico['tempo_deputados'] = time.time() - start
            print(f" Deputados: {len(test_deps)} em {self.diagnostico['tempo_deputados']:.2f}s")
        except Exception as e:
            self.diagnostico['deputados_ok'] = False
            print(f" Deputados: {e}")
        
        # Teste 2: Proposições
        start = time.time()
        try:
            test_props = ProposicaoService.obter_proposicoes_saude(2020, limite=5)
            self.diagnostico['proposicoes_ok'] = True
            self.diagnostico['tempo_proposicoes'] = time.time() - start
            print(f" Proposições: {len(test_props)} em {self.diagnostico['tempo_proposicoes']:.2f}s")
        except Exception as e:
            self.diagnostico['proposicoes_ok'] = False
            print(f" Proposições: {e}")
        
        # Teste 3: Tramitações (gargalo comum)
        if self.diagnostico.get('proposicoes_ok') and test_props:
            start = time.time()
            try:
                test_tram = ProposicaoService.obter_tramitacoes_proposicao(test_props[0]['id'])
                self.diagnostico['tramitacoes_ok'] = True
                self.diagnostico['tempo_tramitacoes'] = time.time() - start
                print(f" Tramitações: {len(test_tram)} em {self.diagnostico['tempo_tramitacoes']:.2f}s")
            except Exception as e:
                self.diagnostico['tramitacoes_ok'] = False
                print(f" Tramitações: {e}")
        
        return self.diagnostico
        
    def extrair_deputados(self) -> List[Deputado]:
        """Extrai todos os deputados da legislatura"""
        print("\n=== EXTRAÇÃO DE DEPUTADOS ===")
        
        dados_deputados = DeputadoService.obter_todos_deputados(self.id_legislatura)
        
        # Remove duplicatas (mantém último registro por ID)
        df_temp = pd.DataFrame(dados_deputados)
        df_temp = df_temp.drop_duplicates(subset=['id'], keep='last')
        
        self.deputados = [
            Deputado.from_api_response(row.to_dict()) 
            for _, row in df_temp.iterrows()
        ]
        
        print(f"Total de deputados únicos: {len(self.deputados)}")
        return self.deputados
    
    def extrair_proposicoes_saude(self, limite_por_ano: int = 100) -> List[Dict]:
        """Extrai proposições de saúde do período"""
        print("\n=== EXTRAÇÃO DE PROPOSIÇÕES DE SAÚDE ===")
        
        self.proposicoes = []
        
        for ano in self.anos:
            print(f"Processando ano {ano}...")
            start_ano = time.time()
            props_ano = ProposicaoService.obter_proposicoes_saude(ano, limite=limite_por_ano)
            print(f"  Obtidas {len(props_ano)} proposições em {time.time() - start_ano:.2f}s")
            
            # Limita para evitar timeout
            if limite_por_ano and len(props_ano) > limite_por_ano:
                props_ano = props_ano[:limite_por_ano]
                print(f"  Limitado a {limite_por_ano} proposições para teste")
            
            print(f"  Enriquecendo {len(props_ano)} proposições com tramitações...")
            
            # Processa em lotes menores
            for i, prop in enumerate(props_ano, 1):
                if i % 50 == 0:
                    print(f"    Processadas {i}/{len(props_ano)} proposições")
                
                try:
                    tramitacoes = ProposicaoService.obter_tramitacoes_proposicao(prop['id'])
                    prop['tramitacoes'] = tramitacoes
                    prop['aprovada'] = ProposicaoService.verificar_aprovacao(tramitacoes)
                except Exception as e:
                    print(f"    Erro na proposição {prop['id']}: {e}")
                    prop['tramitacoes'] = []
                    prop['aprovada'] = False
                
                prop['ano_consulta'] = ano
                
            self.proposicoes.extend(props_ano)
            print(f"  Ano {ano} concluído: {len(props_ano)} proposições")
            
        print(f"Total de proposições de saúde: {len(self.proposicoes)}")
        return self.proposicoes
    
    def vincular_proposicoes_deputados(self):
        """Vincula proposições aos deputados autores"""
        print("\n=== VINCULANDO PROPOSIÇÕES AOS DEPUTADOS ===")
        
        # Cria índice de deputados por ID
        deputados_dict = {dep.id: dep for dep in self.deputados}
        vinculacoes = 0
        
        print(f"Processando {len(self.proposicoes)} proposições...")
        
        for i, prop in enumerate(self.proposicoes, 1):
            if i % 100 == 0:
                print(f"  Processadas {i}/{len(self.proposicoes)} proposições")
            
            try:
                # Obtém autores
                autores = ProposicaoService.obter_autores_proposicao(prop['id'])
                
                for autor in autores:
                    # Verifica se é deputado pelo tipo ou código
                    if autor.get('tipo') == 'Deputado(a)' or autor.get('codTipo') == 10000:
                        # Usa ID extraído da URI
                        id_deputado = autor.get('idDeputado')
                        
                        if id_deputado and id_deputado in deputados_dict:
                            deputados_dict[id_deputado].proposicoes_saude.append(prop)
                            vinculacoes += 1
            except Exception as e:
                print(f"    Erro ao vincular proposição {prop['id']}: {e}")
        
        print(f" {vinculacoes} vinculações realizadas")
    
    def extrair_despesas_deputados(self, amostra: int = None):
        """
        Extrai despesas CEAP dos deputados.
        
        Args:
            amostra: Se especificado, extrai apenas N deputados (para testes)
        """
        print("\n=== EXTRAÇÃO DE DESPESAS CEAP ===")
        
        deputados_processar = self.deputados[:amostra] if amostra else self.deputados
        total_despesas = 0
        deputados_com_despesas = 0
        
        for i, deputado in enumerate(deputados_processar, 1):
            print(f"Extraindo despesas {i}/{len(deputados_processar)}: {deputado.nome}")
            
            despesas_deputado = 0
            for ano in self.anos:
                despesas = DeputadoService.obter_despesas_deputado(deputado.id, ano)
                deputado.despesas_ceap.extend(despesas)
                despesas_deputado += len(despesas)
            
            if despesas_deputado > 0:
                deputados_com_despesas += 1
            total_despesas += despesas_deputado
        
        print(f" {total_despesas} despesas extraídas de {deputados_com_despesas}/{len(deputados_processar)} deputados")
    
    def extrair_discursos_deputados(self, amostra: int = None):
        """
        Extrai discursos dos deputados.
        
        Args:
            amostra: Se especificado, extrai apenas N deputados (para testes)
        """
        print("\n=== EXTRAÇÃO DE DISCURSOS ===")
        
        deputados_processar = self.deputados[:amostra] if amostra else self.deputados
        
        data_inicio = f"{min(self.anos)}-01-01"
        data_fim = f"{max(self.anos)}-12-31"
        
        for i, deputado in enumerate(deputados_processar, 1):
            print(f"Extraindo discursos {i}/{len(deputados_processar)}: {deputado.nome}")
            
            discursos = DeputadoService.obter_discursos_deputado(
                deputado.id, data_inicio, data_fim
            )
            
            # Filtra discursos sobre saúde
            deputado.discursos = EngajamentoService.filtrar_discursos_saude(discursos)
        
        print("Discursos extraídos e filtrados")
    
    def extrair_frentes_orgaos_deputados(self, amostra: int = None):
        """
        Extrai frentes e órgãos dos deputados.
        
        Args:
            amostra: Se especificado, extrai apenas N deputados (para testes)
        """
        print("\n=== EXTRAÇÃO DE FRENTES E ÓRGÃOS ===")
        
        deputados_processar = self.deputados[:amostra] if amostra else self.deputados
        
        data_inicio = f"{min(self.anos)}-01-01"
        data_fim = f"{max(self.anos)}-12-31"
        
        for i, deputado in enumerate(deputados_processar, 1):
            print(f"Extraindo frentes/órgãos {i}/{len(deputados_processar)}: {deputado.nome}")
            
            # Frentes
            deputado.frentes = DeputadoService.obter_frentes_deputado(deputado.id)
            
            # Órgãos
            deputado.orgaos = DeputadoService.obter_orgaos_deputado(
                deputado.id, data_inicio, data_fim
            )
        
        print("Frentes e órgãos extraídos")
    
    def calcular_metricas_engajamento(self):
        """Calcula métricas de engajamento para todos os deputados"""
        print("\n=== CALCULANDO MÉTRICAS DE ENGAJAMENTO ===")
        
        for deputado in self.deputados:
            # Calcula métricas básicas
            deputado.calcular_metricas()
            
            # Filtra órgãos e frentes de saúde
            orgaos_saude = EngajamentoService.filtrar_orgaos_saude(deputado.orgaos)
            frentes_saude = EngajamentoService.filtrar_frentes_saude(deputado.frentes)
            
            # Calcula IES
            ies_result = EngajamentoService.calcular_ies(
                total_proposicoes=deputado.total_proposicoes_saude,
                proposicoes_aprovadas=deputado.proposicoes_saude_aprovadas,
                taxa_aprovacao=deputado.taxa_aprovacao_saude,
                orgaos_saude=orgaos_saude,
                total_orgaos=len(deputado.orgaos),
                total_discursos=0,  # Total geral não disponível facilmente
                discursos_saude=deputado.total_discursos_saude,
                frentes_saude=frentes_saude,
                total_frentes=len(deputado.frentes)
            )
            
            deputado.ies_score = ies_result['ies']
        
        print("Métricas calculadas")
    
    def exportar_resultados(self, output_dir: str = "Store"):
        """
        Exporta resultados para CSV.
        
        Args:
            output_dir: Diretório de saída
        """
        print("\n=== EXPORTANDO RESULTADOS ===")
        
        # Cria diretório se não existir
        os.makedirs(output_dir, exist_ok=True)
        
        # DataFrame de deputados
        df_deputados = pd.DataFrame([dep.to_dict() for dep in self.deputados])
        
        # DataFrame de proposições
        df_proposicoes = pd.DataFrame([
            {
                'id': p['id'],
                'siglaTipo': p.get('siglaTipo'),
                'numero': p.get('numero'),
                'ano': p.get('ano'),
                'ementa': p.get('ementa'),
                'aprovada': p.get('aprovada', False),
                'ano_consulta': p.get('ano_consulta')
            }
            for p in self.proposicoes
        ])
        
        # Salva CSVs
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Cria rankings para Power BI
        if 'ies_score' in df_deputados.columns and len(df_deputados) > 0:
            ranking_deputados = df_deputados.nlargest(50, 'ies_score')[[
                'nome', 'sigla_partido', 'sigla_uf', 'ies_score', 'total_proposicoes_saude', 
                'proposicoes_saude_aprovadas', 'taxa_aprovacao_saude'
            ]]
            
            ranking_partidos = df_deputados.groupby('sigla_partido').agg({
                'ies_score': 'mean',
                'total_proposicoes_saude': 'sum',
                'nome': 'count'
            }).rename(columns={'nome': 'total_deputados'}).sort_values('ies_score', ascending=False)
        else:
            ranking_deputados = pd.DataFrame()
            ranking_partidos = pd.DataFrame()
        
        # Métricas por ano
        metricas_anuais = df_proposicoes.groupby('ano').agg({
            'id': 'count',
            'aprovada': 'sum'
        }).rename(columns={'id': 'total_proposicoes', 'aprovada': 'proposicoes_aprovadas'})
        metricas_anuais['taxa_aprovacao'] = metricas_anuais['proposicoes_aprovadas'] / metricas_anuais['total_proposicoes']
        
        # Salva CSVs
        path_deputados = os.path.join(output_dir, f"deputados_engajamento_{timestamp}.csv")
        path_proposicoes = os.path.join(output_dir, f"proposicoes_saude_{timestamp}.csv")
        path_ranking_deputados = os.path.join(output_dir, f"ranking_deputados_ies_{timestamp}.csv")
        path_ranking_partidos = os.path.join(output_dir, f"ranking_partidos_ies_{timestamp}.csv")
        path_metricas_anuais = os.path.join(output_dir, f"metricas_anuais_{timestamp}.csv")
        
        df_deputados.to_csv(path_deputados, index=False, encoding='utf-8')
        df_proposicoes.to_csv(path_proposicoes, index=False, encoding='utf-8')
        ranking_deputados.to_csv(path_ranking_deputados, index=False, encoding='utf-8')
        ranking_partidos.to_csv(path_ranking_partidos, index=True, encoding='utf-8')
        metricas_anuais.to_csv(path_metricas_anuais, index=True, encoding='utf-8')
        
        print(f" Deputados exportados: {path_deputados}")
        print(f" Proposições exportadas: {path_proposicoes}")
        print(f" Ranking deputados: {path_ranking_deputados}")
        print(f" Ranking partidos: {path_ranking_partidos}")
        print(f" Métricas anuais: {path_metricas_anuais}")
        print(f"\n ARQUIVOS PRONTOS PARA POWER BI na pasta Store/")
        
        return df_deputados, df_proposicoes
    
    def executar_pipeline_completo(self, amostra_despesas: int = None, limite_proposicoes: int = 100):
        """
        Executa o pipeline completo de extração.
        
        Args:
            amostra_despesas: Limita extração de despesas/discursos (para testes)
            limite_proposicoes: Limita proposições por ano (para testes)
        """
        print("=" * 60)
        print("INICIANDO PIPELINE DE EXTRAÇÃO CPAD")
        print("=" * 60)
        
        try:
            # 1. Extrai deputados
            self.extrair_deputados()
            
            # 2. Extrai proposições de saúde
            self.extrair_proposicoes_saude(limite_por_ano=limite_proposicoes)
            
            # 3. Vincula proposições aos deputados
            self.vincular_proposicoes_deputados()
            
            # 4. Extrai despesas (pode ser limitado para testes)
            self.extrair_despesas_deputados(amostra=amostra_despesas)
            
            # 5. Extrai discursos (pode ser limitado para testes)
            self.extrair_discursos_deputados(amostra=amostra_despesas)
            
            # 6. Extrai frentes e órgãos (pode ser limitado para testes)
            self.extrair_frentes_orgaos_deputados(amostra=amostra_despesas)
            
            # 7. Calcula métricas de engajamento
            self.calcular_metricas_engajamento()
            
            # 8. Exporta resultados
            df_deputados, df_proposicoes = self.exportar_resultados()
            
            print("\n" + "=" * 60)
            print("PIPELINE CONCLUÍDO COM SUCESSO")
            print("=" * 60)
            
            return df_deputados, df_proposicoes
            
        except Exception as e:
            print(f"\n ERRO NO PIPELINE: {e}")
            print("Exportando dados parciais...")
            
            # Tenta exportar o que foi coletado
            try:
                return self.exportar_resultados()
            except:
                return pd.DataFrame(), pd.DataFrame()
