#!/usr/bin/env python3
"""
Script para diagnosticar problemas com o assistente IA
"""

import requests
import json
import time
import subprocess
import os
from datetime import datetime

def start_backend():
    """Inicia o backend em background"""
    os.chdir('/home/carolfuentes/study-app/backend')
    return subprocess.Popen(['python3', 'app.py'], 
                          stdout=subprocess.PIPE, 
                          stderr=subprocess.PIPE)

def test_ai_endpoint():
    """Testa especificamente o endpoint do assistente IA"""
    base_url = 'http://127.0.0.1:5000/api'
    
    print("🔍 Diagnosticando Assistente IA...")
    print(f"⏰ Timestamp: {datetime.now()}")
    
    # Aguarda o servidor iniciar
    time.sleep(3)
    
    # Teste 1: Verificar se o endpoint existe
    print("\n1️⃣ Testando se o endpoint /ai-assistant existe...")
    try:
        response = requests.options(f'{base_url}/ai-assistant', timeout=5)
        print(f"   Status OPTIONS: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Endpoint existe e aceita requisições")
        else:
            print("   ❌ Endpoint pode não estar configurado corretamente")
    except Exception as e:
        print(f"   ❌ Erro ao testar OPTIONS: {e}")
    
    # Teste 2: Enviar mensagem simples
    print("\n2️⃣ Testando mensagem simples...")
    test_message = "olá"
    try:
        response = requests.post(
            f'{base_url}/ai-assistant',
            json={'message': test_message},
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        print(f"   Status Code: {response.status_code}")
        print(f"   Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print("   ✅ Resposta recebida com sucesso!")
            print(f"   📝 Resposta: {data.get('response', 'Sem resposta')[:100]}...")
            print(f"   🕐 Timestamp: {data.get('timestamp', 'Sem timestamp')}")
        else:
            print(f"   ❌ Erro HTTP: {response.status_code}")
            print(f"   📄 Conteúdo: {response.text}")
            
    except requests.exceptions.Timeout:
        print("   ❌ TIMEOUT: Servidor demorou mais de 10s para responder")
    except requests.exceptions.ConnectionError:
        print("   ❌ CONEXÃO: Não foi possível conectar ao servidor")
    except Exception as e:
        print(f"   ❌ Erro inesperado: {e}")
    
    # Teste 3: Mensagem com palavra-chave específica
    print("\n3️⃣ Testando mensagem com palavra-chave (Python)...")
    test_message = "como usar python"
    try:
        response = requests.post(
            f'{base_url}/ai-assistant',
            json={'message': test_message},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            response_text = data.get('response', '').lower()
            if 'python' in response_text:
                print("   ✅ Resposta contém palavra-chave esperada")
            else:
                print("   ⚠️  Resposta pode não estar relacionada à pergunta")
            print(f"   📝 Resposta: {data.get('response', '')[:150]}...")
        else:
            print(f"   ❌ Erro: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    # Teste 4: Verificar estrutura da resposta
    print("\n4️⃣ Testando estrutura da resposta JSON...")
    try:
        response = requests.post(
            f'{base_url}/ai-assistant',
            json={'message': 'teste'},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            required_fields = ['response', 'timestamp']
            missing_fields = [field for field in required_fields if field not in data]
            
            if not missing_fields:
                print("   ✅ Estrutura JSON correta")
                print(f"   📋 Campos presentes: {list(data.keys())}")
            else:
                print(f"   ❌ Campos faltando: {missing_fields}")
                print(f"   📋 Campos presentes: {list(data.keys())}")
        else:
            print(f"   ❌ Não foi possível testar estrutura: {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Erro ao testar estrutura: {e}")
    
    # Teste 5: Verificar logs do backend
    print("\n5️⃣ Verificando se há erros no backend...")
    print("   💡 Verifique o terminal onde o backend está rodando para ver logs de erro")
    
    return True

def check_frontend_js():
    """Verifica se há problemas no JavaScript do frontend"""
    print("\n🌐 Verificando JavaScript do frontend...")
    
    js_file = '/home/carolfuentes/study-app/frontend/js/app.js'
    
    # Verifica se as funções do chat existem
    try:
        with open(js_file, 'r') as f:
            content = f.read()
            
        required_functions = [
            'sendMessage',
            'addMessage',
            'initializeChat',
            'showTypingIndicator'
        ]
        
        missing_functions = []
        for func in required_functions:
            if f'function {func}' not in content:
                missing_functions.append(func)
        
        if not missing_functions:
            print("   ✅ Todas as funções JavaScript necessárias estão presentes")
        else:
            print(f"   ❌ Funções faltando: {missing_functions}")
            
        # Verifica URL da API
        if 'http://127.0.0.1:5000/api' in content:
            print("   ✅ URL da API está correta")
        elif 'http://localhost:5000/api' in content:
            print("   ⚠️  URL da API usa localhost (pode causar problemas)")
        else:
            print("   ❌ URL da API não encontrada ou incorreta")
            
    except Exception as e:
        print(f"   ❌ Erro ao verificar JavaScript: {e}")

def main():
    print("🚀 Iniciando diagnóstico do Assistente IA...")
    
    # Verifica JavaScript primeiro
    check_frontend_js()
    
    # Inicia o backend
    print("\n🔧 Iniciando backend para testes...")
    backend_process = start_backend()
    
    try:
        # Testa o assistente
        test_ai_endpoint()
        
        print("\n🎯 Possíveis soluções se ainda houver problemas:")
        print("   1. Verifique o console do navegador (F12) para erros JavaScript")
        print("   2. Certifique-se de que o backend está rodando na porta 5000")
        print("   3. Teste fazer uma pergunta simples como 'olá'")
        print("   4. Verifique se há bloqueadores de popup/JavaScript")
        print("   5. Tente recarregar a página do frontend")
        
        print("\n🔧 Para debug avançado:")
        print("   • Abra as ferramentas de desenvolvedor (F12)")
        print("   • Vá na aba Network/Rede")
        print("   • Faça uma pergunta e veja se aparece a requisição para /ai-assistant")
        print("   • Verifique se há erros na aba Console")
        
    finally:
        # Para o backend
        print("\n🛑 Parando backend...")
        backend_process.terminate()
        backend_process.wait()

if __name__ == '__main__':
    main()
