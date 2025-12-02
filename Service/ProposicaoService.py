"""
ProposicaoService

Serviço para extração de proposições legislativas da API da Câmara.
Foco em proposições relacionadas à saúde (código temático 56).
"""

import sys
import os
import time
from typing import List, Dict, Optional

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from Utils import RequestUtils

class ProposicaoService:
    """Serviço para operações relacionadas a proposições"""
    
    CODIGO_TEMA_SAUDE = 56
    
    @staticmethod
    def obter_proposicoes_saude(ano: int, delay: float = 0.5, limite: int = None) -> List[Dict]:
        """
        Obtém proposições de saúde de um ano específico.
        
        Args:
            ano: Ano das proposições
            delay: Tempo de espera entre requisições
            
        Returns:
            Lista de proposições
        """
        proposicoes = []
        pagina = 1
        
        while True:
            print(f"Extraindo proposições de saúde {ano} - página {pagina}...")
            params = f"?ano={ano}&codTema={ProposicaoService.CODIGO_TEMA_SAUDE}&pagina={pagina}&itens=100&ordem=ASC&ordenarPor=id"
            response = RequestUtils.get(f"proposicoes{params}")
            
            if "error" in response:
                print(f"Erro na página {pagina}: {response['error']}")
                break
                
            dados = response.get("dados", [])
            if not dados:
                break
                
            proposicoes.extend(dados)
            
            # Verifica limite
            if limite and len(proposicoes) >= limite:
                proposicoes = proposicoes[:limite]
                print(f"Limite de {limite} proposições atingido para {ano}")
                break
                
            pagina += 1
            time.sleep(delay)
            
        print(f"Total de proposições {ano}: {len(proposicoes)}")
        return proposicoes
    
    @staticmethod
    def obter_detalhes_proposicao(id_proposicao: int) -> Optional[Dict]:
        """Obtém detalhes completos de uma proposição"""
        response = RequestUtils.get(f"proposicoes/{id_proposicao}")
        return response.get("dados") if "error" not in response else None
    
    @staticmethod
    def obter_autores_proposicao(id_proposicao: int) -> List[Dict]:
        """Obtém autores de uma proposição com ID extraído da URI"""
        response = RequestUtils.get(f"proposicoes/{id_proposicao}/autores")
        autores = response.get("dados", []) if "error" not in response else []
        
        # Extrai ID do deputado da URI
        for autor in autores:
            if autor.get('uri'):
                try:
                    autor['idDeputado'] = int(autor['uri'].split('/')[-1])
                except (ValueError, IndexError):
                    pass
        
        return autores
    
    @staticmethod
    def obter_tramitacoes_proposicao(id_proposicao: int) -> List[Dict]:
        """Obtém histórico de tramitações de uma proposição"""
        response = RequestUtils.get(f"proposicoes/{id_proposicao}/tramitacoes")
        return response.get("dados", []) if "error" not in response else []
    
    @staticmethod
    def verificar_aprovacao(tramitacoes: List[Dict]) -> bool:
        """
        Verifica se uma proposição foi aprovada baseado nas tramitações.
        Usa códigos de situação + keywords para maior precisão.
        
        Args:
            tramitacoes: Lista de tramitações da proposição
            
        Returns:
            True se aprovada, False caso contrário
        """
        if not tramitacoes:
            return False
        
        # Códigos de situação que indicam aprovação
        codigos_aprovacao = [1140, 1160, 1180]
        
        # Keywords positivas
        keywords_positivas = [
            'transformad', 'convertid', 'sancionad', 'promulgad',
            'publicad', 'virou lei', 'aprovad', 'lei n°', 'lei nº'
        ]
        
        # Keywords negativas (indicam rejeição)
        keywords_negativas = [
            'rejeitad', 'arquivad', 'retirad', 'não aprovad',
            'indeferid', 'prejudicad'
        ]
        
        for tram in tramitacoes:
            if not tram:
                continue
            
            # Verifica código de situação
            cod_situacao = tram.get('codSituacao')
            if cod_situacao in codigos_aprovacao:
                return True
            
            descricao = str(tram.get('descricaoTramitacao') or '')
            despacho = str(tram.get('despacho') or '')
            texto_completo = f"{descricao} {despacho}".lower()
            
            # Verifica keywords negativas primeiro
            if any(kw in texto_completo for kw in keywords_negativas):
                return False
            
            # Verifica keywords positivas
            if any(kw in texto_completo for kw in keywords_positivas):
                return True
        
        return False
    
    @staticmethod
    def obter_temas() -> List[Dict]:
        """Obtém lista de todos os temas de proposições"""
        response = RequestUtils.get("referencias/proposicoes/codTema")
        return response.get("dados", []) if "error" not in response else []
