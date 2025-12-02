"""
RequestUtils Module

Este módulo fornece utilitários para realizar requisições HTTP (GET e POST) a uma API externa.
Ele utiliza configurações de ambiente definidas no módulo EnvironmentConfig para obter a URL base da API.
As funções lidam com erros de requisição e retornam dados JSON ou mensagens de erro estruturadas.

Dependências:
- requests: Para realizar requisições HTTP.
- EnvironmentConfig: Módulo de configuração contendo a URL base da API.
"""

import sys
import os
import requests as req
import urllib3

# Desabilita warnings de SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Adiciona o diretório Config ao caminho de busca de módulos para permitir importação de EnvironmentConfig
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'Config'))
import EnvironmentConfig as env

BASE_API_URL = env.API_DEFAULT_ENDPOINT

# Realiza uma requisição HTTP GET para o endpoint especificado.
#     * Args:
#         + endpoint_url (str): Caminho relativo do endpoint (ex.: "/deputados").
#         + headers (dict, opcional): Dicionário de cabeçalhos HTTP.
#         + body (dict, opcional): Dados JSON a serem enviados no corpo da requisição (embora GET normalmente não use corpo).
#     * Returns:
#         -> dict: Dados JSON da resposta se bem-sucedida, ou um dicionário com chave "error" contendo a mensagem de erro.
#     * Raises:
#         Nenhum: Erros são capturados e retornados como dicionário para evitar interrupções no fluxo.
def get(endpoint_url, headers=None, body=None):
    FINAL_URL = f"{BASE_API_URL}{endpoint_url}"

    try:
        response = req.get(FINAL_URL, headers=headers, json=body, verify=False)
        response.raise_for_status()  # Levanta exceção para códigos de status HTTP de erro (4xx/5xx)
        return response.json()
    except req.RequestException as e:
        print(f"Error fetching API data: {e}")
        return {"error": str(e)}

# Realiza uma requisição HTTP POST para o endpoint especificado.
#     * Args:
#         + endpoint_url (str): Caminho relativo do endpoint (ex.: "/deputados").
#         + headers (dict, opcional): Dicionário de cabeçalhos HTTP.
#         + body (dict, opcional): Dados JSON a serem enviados no corpo da requisição.
#     * Returns:
#         -> dict: Dados JSON da resposta se bem-sucedida, ou um dicionário com chave "error" contendo a mensagem de erro.
#     * Raises:
#         Nenhum: Erros são capturados e retornados como dicionário para evitar interrupções no fluxo.
def post(endpoint_url, headers=None, body=None):
    FINAL_URL = f"{BASE_API_URL}{endpoint_url}"

    try:
        response = req.post(FINAL_URL, headers=headers, json=body, verify=False)
        response.raise_for_status()  # Levanta exceção para códigos de status HTTP de erro (4xx/5xx)
        return response.json()
    except req.RequestException as e:
        print(f"Error fetching API data: {e}")
        return {"error": str(e)}

#  Verifica se a configuração da URL base da API está definida.
#     * Returns:
#         + bool: True se BASE_API_URL estiver configurada (não vazia), False caso contrário.
def check_health():
    if not BASE_API_URL:
        print("Base API URL is not configured.")
        return False
    return True