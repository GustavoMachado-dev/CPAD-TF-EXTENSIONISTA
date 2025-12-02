"""
CEAPAlternativoService

Serviço alternativo para obter dados CEAP quando a API não retorna dados.
Usa scraping do Portal da Transparência da Câmara.
"""

import requests
import pandas as pd
from typing import List, Dict
import time
from bs4 import BeautifulSoup
import urllib3

# Desabilita warnings SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class CEAPAlternativoService:
    """Serviço alternativo para dados CEAP"""
    
    BASE_URL = "https://www.camara.leg.br/transparencia/gastos-parlamentares"
    
    @staticmethod
    def obter_despesas_deputado_alternativo(nome_deputado: str, ano: int) -> List[Dict]:
        """
        Obtém despesas CEAP via scraping do portal.
        
        Args:
            nome_deputado: Nome do deputado
            ano: Ano das despesas
            
        Returns:
            Lista de despesas
        """
        try:
            # Constrói URL de busca
            url = f"{CEAPAlternativoService.BASE_URL}?ano={ano}&deputado={nome_deputado}"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10, verify=False)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extrai dados da tabela (implementação específica do site)
            despesas = []
            tabela = soup.find('table', class_='table-gastos')
            
            if tabela:
                for linha in tabela.find_all('tr')[1:]:  # Pula cabeçalho
                    colunas = linha.find_all('td')
                    if len(colunas) >= 4:
                        despesa = {
                            'data': colunas[0].text.strip(),
                            'fornecedor': colunas[1].text.strip(),
                            'descricao': colunas[2].text.strip(),
                            'valor': float(colunas[3].text.strip().replace('R$', '').replace('.', '').replace(',', '.'))
                        }
                        despesas.append(despesa)
            
            time.sleep(0.5)  # Rate limiting
            return despesas
            
        except Exception as e:
            print(f"Erro ao obter CEAP alternativo para {nome_deputado}: {e}")
            return []
    
    @staticmethod
    def baixar_csv_ceap(ano: int, output_path: str = None) -> str:
        """
        Baixa CSV completo do CEAP.
        
        Args:
            ano: Ano dos dados
            output_path: Caminho de saída
            
        Returns:
            Caminho do arquivo baixado
        """
        if not output_path:
            output_path = f"Store/ceap_{ano}.csv"
        
        try:
            url = f"{CEAPAlternativoService.BASE_URL}/download?ano={ano}&formato=csv"
            
            response = requests.get(url, stream=True, timeout=30, verify=False)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f" CEAP {ano} baixado: {output_path}")
            return output_path
            
        except Exception as e:
            print(f" Erro ao baixar CEAP {ano}: {e}")
            return None
    
    @staticmethod
    def processar_csv_ceap(csv_path: str) -> pd.DataFrame:
        """
        Processa CSV do CEAP baixado.
        
        Args:
            csv_path: Caminho do CSV
            
        Returns:
            DataFrame processado
        """
        try:
            # Tenta diferentes encodings
            for encoding in ['utf-8', 'latin1', 'cp1252']:
                try:
                    df = pd.read_csv(csv_path, encoding=encoding, sep=';')
                    break
                except UnicodeDecodeError:
                    continue
            else:
                raise ValueError("Não foi possível decodificar o arquivo")
            
            # Padroniza colunas
            df.columns = df.columns.str.lower().str.replace(' ', '_')
            
            # Converte valores
            if 'valor_liquido' in df.columns:
                df['valor_liquido'] = pd.to_numeric(
                    df['valor_liquido'].astype(str).str.replace(',', '.'), 
                    errors='coerce'
                )
            
            print(f" CSV processado: {len(df)} registros")
            return df
            
        except Exception as e:
            print(f" Erro ao processar CSV: {e}")
            return pd.DataFrame()