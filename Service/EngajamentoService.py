"""
EngajamentoService

Serviço para cálculo do Índice de Engajamento em Saúde (IES).

Fórmula IES:
IES = 0.40 * DL + 0.30 * DD + 0.15 * DC + 0.15 * DO

Onde:
- DL: Dimensão Legislativa (proposições e aprovações)
- DD: Dimensão Deliberativa (participação em comissões)
- DC: Dimensão Discursiva (discursos sobre saúde)
- DO: Dimensão Organizacional (frentes parlamentares)

Escala: 0-10
"""

import math
from typing import Dict, List

class EngajamentoService:
    """Serviço para cálculo de métricas de engajamento"""
    
    # Pesos das dimensões
    PESO_LEGISLATIVA = 0.40
    PESO_DELIBERATIVA = 0.30
    PESO_DISCURSIVA = 0.15
    PESO_ORGANIZACIONAL = 0.15
    
    # Parâmetros de normalização (ajustáveis após análise exploratória)
    MAX_PROPOSICOES = 20  # Máximo esperado de proposições por deputado
    MAX_DISCURSOS = 50    # Máximo esperado de discursos
    MAX_ORGAOS = 10       # Máximo esperado de órgãos
    MAX_FRENTES = 5       # Máximo esperado de frentes
    
    @staticmethod
    def calcular_dimensao_legislativa(
        total_proposicoes: int,
        proposicoes_aprovadas: int,
        taxa_aprovacao: float
    ) -> float:
        """
        Calcula a Dimensão Legislativa (DL).
        
        DL = (volume_normalizado * 0.6) + (taxa_aprovacao * 0.4)
        
        Args:
            total_proposicoes: Total de proposições de saúde
            proposicoes_aprovadas: Proposições aprovadas
            taxa_aprovacao: Taxa de aprovação (0-1)
            
        Returns:
            Score 0-10
        """
        # Normaliza volume (0-10)
        volume_norm = min(total_proposicoes / EngajamentoService.MAX_PROPOSICOES, 1.0) * 10
        
        # Taxa de aprovação já está em 0-1, multiplica por 10
        taxa_norm = taxa_aprovacao * 10
        
        # Combina volume e qualidade
        dl = (volume_norm * 0.6) + (taxa_norm * 0.4)
        
        return round(dl, 2)
    
    @staticmethod
    def calcular_dimensao_deliberativa(
        orgaos_saude: List[Dict],
        total_orgaos: int
    ) -> float:
        """
        Calcula a Dimensão Deliberativa (DD).
        
        Considera participação em comissões, especialmente de saúde.
        
        Args:
            orgaos_saude: Órgãos relacionados à saúde
            total_orgaos: Total de órgãos
            
        Returns:
            Score 0-10
        """
        # Peso maior para órgãos de saúde
        score_saude = len(orgaos_saude) * 2
        score_outros = (total_orgaos - len(orgaos_saude))
        
        score_total = score_saude + score_outros
        
        # Normaliza
        dd = min(score_total / EngajamentoService.MAX_ORGAOS, 1.0) * 10
        
        return round(dd, 2)
    
    @staticmethod
    def calcular_dimensao_discursiva(
        total_discursos: int,
        discursos_saude: int
    ) -> float:
        """
        Calcula a Dimensão Discursiva (DC).
        
        Args:
            total_discursos: Total de discursos
            discursos_saude: Discursos sobre saúde
            
        Returns:
            Score 0-10
        """
        # Normaliza quantidade de discursos sobre saúde
        dc = min(discursos_saude / EngajamentoService.MAX_DISCURSOS, 1.0) * 10
        
        return round(dc, 2)
    
    @staticmethod
    def calcular_dimensao_organizacional(
        frentes_saude: List[Dict],
        total_frentes: int
    ) -> float:
        """
        Calcula a Dimensão Organizacional (DO).
        
        Args:
            frentes_saude: Frentes relacionadas à saúde
            total_frentes: Total de frentes
            
        Returns:
            Score 0-10
        """
        # Peso maior para frentes de saúde
        score_saude = len(frentes_saude) * 2
        score_outras = (total_frentes - len(frentes_saude))
        
        score_total = score_saude + score_outras
        
        # Normaliza
        do = min(score_total / EngajamentoService.MAX_FRENTES, 1.0) * 10
        
        return round(do, 2)
    
    @staticmethod
    def calcular_ies(
        total_proposicoes: int,
        proposicoes_aprovadas: int,
        taxa_aprovacao: float,
        orgaos_saude: List[Dict],
        total_orgaos: int,
        total_discursos: int,
        discursos_saude: int,
        frentes_saude: List[Dict],
        total_frentes: int
    ) -> Dict[str, float]:
        """
        Calcula o Índice de Engajamento em Saúde (IES) completo.
        
        Returns:
            Dicionário com IES e dimensões individuais
        """
        dl = EngajamentoService.calcular_dimensao_legislativa(
            total_proposicoes, proposicoes_aprovadas, taxa_aprovacao
        )
        
        dd = EngajamentoService.calcular_dimensao_deliberativa(
            orgaos_saude, total_orgaos
        )
        
        dc = EngajamentoService.calcular_dimensao_discursiva(
            total_discursos, discursos_saude
        )
        
        do = EngajamentoService.calcular_dimensao_organizacional(
            frentes_saude, total_frentes
        )
        
        # Calcula IES final
        ies = (
            EngajamentoService.PESO_LEGISLATIVA * dl +
            EngajamentoService.PESO_DELIBERATIVA * dd +
            EngajamentoService.PESO_DISCURSIVA * dc +
            EngajamentoService.PESO_ORGANIZACIONAL * do
        )
        
        return {
            'ies': round(ies, 2),
            'dimensao_legislativa': dl,
            'dimensao_deliberativa': dd,
            'dimensao_discursiva': dc,
            'dimensao_organizacional': do
        }
    
    @staticmethod
    def filtrar_orgaos_saude(orgaos: List[Dict]) -> List[Dict]:
        """Filtra órgãos relacionados à saúde"""
        keywords = ['saúde', 'saude', 'sanitár', 'sanitar', 'médic', 'medic']
        
        orgaos_saude = []
        for orgao in orgaos:
            nome = (orgao.get('nome') or '').lower()
            sigla = (orgao.get('sigla') or '').lower()
            
            if any(kw in nome or kw in sigla for kw in keywords):
                orgaos_saude.append(orgao)
                
        return orgaos_saude
    
    @staticmethod
    def filtrar_frentes_saude(frentes: List[Dict]) -> List[Dict]:
        """Filtra frentes relacionadas à saúde"""
        keywords = ['saúde', 'saude', 'sanitár', 'sanitar', 'médic', 'medic', 'hospital']
        
        frentes_saude = []
        for frente in frentes:
            titulo = (frente.get('titulo') or '').lower()
            
            if any(kw in titulo for kw in keywords):
                frentes_saude.append(frente)
                
        return frentes_saude
    
    @staticmethod
    def filtrar_discursos_saude(discursos: List[Dict]) -> List[Dict]:
        """Filtra discursos relacionados à saúde"""
        keywords = [
            'saúde', 'saude', 'sus', 'hospital', 'médic', 'medic',
            'enferm', 'vacina', 'pandemia', 'covid', 'sanitár', 'sanitar'
        ]
        
        discursos_saude = []
        for discurso in discursos:
            transcricao = (discurso.get('transcricao') or '').lower()
            sumario = (discurso.get('sumario') or '').lower()
            keywords_disc = (discurso.get('keywords') or '').lower()
            
            texto_completo = f"{transcricao} {sumario} {keywords_disc}"
            
            if any(kw in texto_completo for kw in keywords):
                discursos_saude.append(discurso)
                
        return discursos_saude
