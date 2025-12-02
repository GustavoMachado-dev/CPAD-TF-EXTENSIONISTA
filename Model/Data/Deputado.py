"""
Deputado Model

Modelo de dados para representar um deputado e suas atividades.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime

@dataclass
class Deputado:
    """Modelo de dados de um deputado"""
    id: int
    nome: str
    sigla_partido: str
    sigla_uf: str
    id_legislatura: int
    uri: str = ""
    url_foto: str = ""
    email: Optional[str] = None
    
    # Dados agregados
    proposicoes_saude: List[Dict] = field(default_factory=list)
    despesas_ceap: List[Dict] = field(default_factory=list)
    discursos: List[Dict] = field(default_factory=list)
    frentes: List[Dict] = field(default_factory=list)
    orgaos: List[Dict] = field(default_factory=list)
    
    # Métricas calculadas
    total_proposicoes_saude: int = 0
    proposicoes_saude_aprovadas: int = 0
    taxa_aprovacao_saude: float = 0.0
    total_despesas_ceap: float = 0.0
    total_discursos_saude: int = 0
    ies_score: float = 0.0  # Índice de Engajamento em Saúde
    
    @classmethod
    def from_api_response(cls, data: Dict) -> 'Deputado':
        """Cria instância a partir da resposta da API"""
        return cls(
            id=data.get('id'),
            nome=data.get('nome', ''),
            sigla_partido=data.get('siglaPartido', ''),
            sigla_uf=data.get('siglaUf', ''),
            id_legislatura=data.get('idLegislatura', 56),
            uri=data.get('uri', ''),
            url_foto=data.get('urlFoto', ''),
            email=data.get('email')
        )
    
    def calcular_metricas(self):
        """Calcula métricas agregadas do deputado"""
        self.total_proposicoes_saude = len(self.proposicoes_saude)
        self.proposicoes_saude_aprovadas = sum(
            1 for p in self.proposicoes_saude if p.get('aprovada', False)
        )
        
        if self.total_proposicoes_saude > 0:
            self.taxa_aprovacao_saude = (
                self.proposicoes_saude_aprovadas / self.total_proposicoes_saude
            )
        
        self.total_despesas_ceap = sum(
            d.get('valorLiquido', 0) for d in self.despesas_ceap
        )
        
        self.total_discursos_saude = len(self.discursos)
    
    def to_dict(self) -> Dict:
        """Converte para dicionário"""
        return {
            'id': self.id,
            'nome': self.nome,
            'sigla_partido': self.sigla_partido,
            'sigla_uf': self.sigla_uf,
            'id_legislatura': self.id_legislatura,
            'total_proposicoes_saude': self.total_proposicoes_saude,
            'proposicoes_saude_aprovadas': self.proposicoes_saude_aprovadas,
            'taxa_aprovacao_saude': self.taxa_aprovacao_saude,
            'total_despesas_ceap': self.total_despesas_ceap,
            'total_discursos_saude': self.total_discursos_saude,
            'ies_score': self.ies_score
        }
