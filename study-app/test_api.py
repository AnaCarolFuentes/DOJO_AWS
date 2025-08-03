#!/usr/bin/env python3
"""
Script para testar se a API está funcionando corretamente
"""

import requests
import json
import time
import subprocess
import signal
import os
from threading import Thread

def start_backend():
    """Inicia o backend em background"""
    os.chdir('/home/carolfuentes/study-app/backend')
    return subprocess.Popen(['python3', 'app.py'], 
                          stdout=subprocess.PIPE, 
                          stderr=subprocess.PIPE)

def test_api_endpoints():
    """Testa os endpoints da API"""
    base_url = 'http://127.0.0.1:5000/api'
    
    print("🧪 Testando endpoints da API...")
    
    # Aguarda o servidor iniciar
    time.sleep(3)
    
    try:
        # Teste 1: Listar matérias
        print("📚 Testando /subjects...")
        response = requests.get(f'{base_url}/subjects', timeout=5)
        if response.status_code == 200:
            subjects = response.json()
            print(f"✅ Encontradas {len(subjects)} matérias")
        else:
            print(f"❌ Erro ao buscar matérias: {response.status_code}")
            return False
        
        # Teste 2: Listar flashcards
        print("🃏 Testando /flashcards...")
        response = requests.get(f'{base_url}/flashcards', timeout=5)
        if response.status_code == 200:
            flashcards = response.json()
            print(f"✅ Encontrados {len(flashcards)} flashcards")
        else:
            print(f"❌ Erro ao buscar flashcards: {response.status_code}")
            return False
        
        # Teste 3: Estatísticas
        print("📊 Testando /stats...")
        response = requests.get(f'{base_url}/stats', timeout=5)
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ Estatísticas: {stats['total_hours']}h estudadas")
        else:
            print(f"❌ Erro ao buscar estatísticas: {response.status_code}")
            return False
        
        # Teste 4: Sessões de estudo
        print("⏱️ Testando /study-sessions...")
        response = requests.get(f'{base_url}/study-sessions', timeout=5)
        if response.status_code == 200:
            sessions = response.json()
            print(f"✅ Encontradas {len(sessions)} sessões de estudo")
        else:
            print(f"❌ Erro ao buscar sessões: {response.status_code}")
            return False
        
        print("\n🎉 Todos os testes passaram! A API está funcionando corretamente.")
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Erro de conexão: Não foi possível conectar ao servidor")
        print("💡 Verifique se o backend está rodando na porta 5000")
        return False
    except requests.exceptions.Timeout:
        print("❌ Timeout: O servidor não respondeu a tempo")
        return False
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        return False

def main():
    print("🚀 Iniciando teste completo do StudyBoost...")
    
    # Inicia o backend
    print("🔧 Iniciando backend...")
    backend_process = start_backend()
    
    try:
        # Testa a API
        success = test_api_endpoints()
        
        if success:
            print("\n✅ Sistema funcionando perfeitamente!")
            print("🌐 Você pode abrir o frontend em: file:///home/carolfuentes/study-app/frontend/index.html")
            print("🔗 Backend rodando em: http://127.0.0.1:5000")
        else:
            print("\n❌ Alguns testes falharam. Verifique os logs acima.")
            
    finally:
        # Para o backend
        print("\n🛑 Parando backend...")
        backend_process.terminate()
        backend_process.wait()

if __name__ == '__main__':
    main()
