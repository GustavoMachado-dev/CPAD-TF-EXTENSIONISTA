"""
DeputadoService

Serviço para extração de dados de deputados da API da Câmara.
Implementa paginação automática e rate limiting.
"""

import sys
import os
import time
from typing import List, Dict, Optional

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from Utils import RequestUtils

class DeputadoService:
    """Serviço para operações relacionadas a deputados"""
    
    @staticmethod
    def obter_todos_deputados(id_legislatura: int = 56, delay: float = 0.5, limite: int = None) -> List[Dict]:
        """
        Obtém todos os deputados de uma legislatura com paginação automática.
        
        Args:
            id_legislatura: ID da legislatura (56 = 2019-2023)
            delay: Tempo de espera entre requisições (rate limiting)
            
        Returns:
            Lista de deputados
        """
        deputados = []
        pagina = 1
        
        while True:
            print(f"Extraindo deputados - página {pagina}...")
            params = f"?idLegislatura={id_legislatura}&pagina={pagina}&itens=100&ordem=ASC&ordenarPor=nome"
            response = RequestUtils.get(f"deputados{params}")
            
            if "error" in response:
                print(f"Erro na página {pagina}: {response['error']}")
                break
                
            dados = response.get("dados", [])
            if not dados:
                break
                
            deputados.extend(dados)
            
            # Verifica limite
            if limite and len(deputados) >= limite:
                deputados = deputados[:limite]
                print(f"Limite de {limite} deputados atingido")
                break
                
            pagina += 1
            time.sleep(delay)
            
        print(f"Total de deputados extraídos: {len(deputados)}")
        return deputados
    
    @staticmethod
    def obter_detalhes_deputado(id_deputado: int) -> Optional[Dict]:
        """Obtém detalhes completos de um deputado"""
        response = RequestUtils.get(f"deputados/{id_deputado}")
        return response.get("dados") if "error" not in response else None
    
    @staticmethod
    def obter_despesas_deputado(id_deputado: int, ano: int, mes: Optional[int] = None, delay: float = 0.5) -> List[Dict]:
        """
        Obtém despesas CEAP de um deputado.
        
        Args:
            id_deputado: ID do deputado
            ano: Ano das despesas
            mes: Mês específico (opcional)
            delay: Tempo de espera entre requisições
            
        Returns:
            Lista de despesas
        """
        despesas = []
        pagina = 1
        
        while True:
            params = f"?ano={ano}&pagina={pagina}&itens=100&ordem=ASC&ordenarPor=ano"
            if mes:
                params += f"&mes={mes}"
                
            response = RequestUtils.get(f"deputados/{id_deputado}/despesas{params}")
            
            if "error" in response:
                break
                
            dados = response.get("dados", [])
            if not dados:
                break
                
            despesas.extend(dados)
            pagina += 1
            time.sleep(delay)
            
        return despesas
    
    @staticmethod
    def obter_discursos_deputado(id_deputado: int, data_inicio: str, data_fim: str, delay: float = 0.5) -> List[Dict]:
        """
        Obtém discursos de um deputado em um período.
        
        Args:
            id_deputado: ID do deputado
            data_inicio: Data inicial (YYYY-MM-DD)
            data_fim: Data final (YYYY-MM-DD)
            delay: Tempo de espera entre requisições
            
        Returns:
            Lista de discursos
        """
        discursos = []
        pagina = 1
        
        while True:
            params = f"?dataInicio={data_inicio}&dataFim={data_fim}&pagina={pagina}&itens=100"
            response = RequestUtils.get(f"deputados/{id_deputado}/discursos{params}")
            
            if "error" in response:
                break
                
            dados = response.get("dados", [])
            if not dados:
                break
                
            discursos.extend(dados)
            pagina += 1
            time.sleep(delay)
            
        return discursos
    
    @staticmethod
    def obter_frentes_deputado(id_deputado: int) -> List[Dict]:
        """Obtém frentes parlamentares de um deputado"""
        response = RequestUtils.get(f"deputados/{id_deputado}/frentes")
        return response.get("dados", []) if "error" not in response else []
    
    @staticmethod
    def obter_orgaos_deputado(id_deputado: int, data_inicio: str, data_fim: str) -> List[Dict]:
        """Obtém órgãos dos quais o deputado participa"""
        params = f"?dataInicio={data_inicio}&dataFim={data_fim}"
        response = RequestUtils.get(f"deputados/{id_deputado}/orgaos{params}")
        return response.get("dados", []) if "error" not in response else []
