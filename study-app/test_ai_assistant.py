#!/usr/bin/env python3
"""
Script para testar o assistente IA do StudyBoost
"""

import requests
import json
import time
import subprocess
import os

def start_backend():
    """Inicia o backend em background"""
    os.chdir('/home/carolfuentes/study-app/backend')
    return subprocess.Popen(['python3', 'app.py'], 
                          stdout=subprocess.PIPE, 
                          stderr=subprocess.PIPE)

def test_ai_assistant():
    """Testa o assistente IA com diferentes tipos de perguntas"""
    base_url = 'http://127.0.0.1:5000/api'
    
    print("🤖 Testando Assistente IA - Braço Direito da Carol...")
    
    # Aguarda o servidor iniciar
    time.sleep(3)
    
    # Lista de perguntas de teste
    test_questions = [
        {
            'category': 'Python',
            'question': 'Como começar um projeto em Python?',
            'expected_keywords': ['python', 'flask', 'django', 'venv']
        },
        {
            'category': 'JavaScript',
            'question': 'Quais frameworks JavaScript estão em alta?',
            'expected_keywords': ['react', 'vue', 'javascript', 'typescript']
        },
        {
            'category': 'Arduino',
            'question': 'Como funciona um Arduino Uno?',
            'expected_keywords': ['arduino', 'atmega328p', 'pinos', 'microcontrolador']
        },
        {
            'category': 'Componentes',
            'question': 'Qual a diferença entre resistor e capacitor?',
            'expected_keywords': ['resistor', 'capacitor', 'corrente', 'tensão']
        },
        {
            'category': 'APIs',
            'question': 'Quais APIs são populares para desenvolvimento web?',
            'expected_keywords': ['api', 'rest', 'json', 'http']
        },
        {
            'category': 'ESP32',
            'question': 'O que é ESP32 e suas vantagens?',
            'expected_keywords': ['esp32', 'wifi', 'bluetooth', 'iot']
        },
        {
            'category': 'Circuitos',
            'question': 'Como projetar um circuito eletrônico?',
            'expected_keywords': ['circuito', 'ohm', 'componentes', 'simulação']
        },
        {
            'category': 'Linguagens',
            'question': 'Que linguagem de programação devo aprender?',
            'expected_keywords': ['linguagem', 'python', 'javascript', 'mercado']
        }
    ]
    
    successful_tests = 0
    total_tests = len(test_questions)
    
    try:
        for i, test in enumerate(test_questions, 1):
            print(f"\n📝 Teste {i}/{total_tests}: {test['category']}")
            print(f"Pergunta: {test['question']}")
            
            # Envia pergunta para o assistente
            response = requests.post(
                f'{base_url}/ai-assistant', 
                json={'message': test['question']}, 
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                ai_response = data.get('response', '').lower()
                
                # Verifica se a resposta contém palavras-chave esperadas
                found_keywords = [kw for kw in test['expected_keywords'] if kw in ai_response]
                
                if found_keywords:
                    print(f"✅ Resposta relevante! Palavras-chave encontradas: {found_keywords}")
                    print(f"📄 Resposta (primeiras 150 chars): {data['response'][:150]}...")
                    successful_tests += 1
                else:
                    print(f"⚠️  Resposta pode não estar relacionada ao tópico")
                    print(f"📄 Resposta: {data['response'][:100]}...")
            else:
                print(f"❌ Erro HTTP: {response.status_code}")
        
        # Teste de pergunta genérica
        print(f"\n📝 Teste {total_tests + 1}/{total_tests + 1}: Pergunta Genérica")
        print("Pergunta: Olá, o que você pode fazer?")
        
        response = requests.post(
            f'{base_url}/ai-assistant', 
            json={'message': 'Olá, o que você pode fazer?'}, 
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if 'desenvolvimento' in data['response'].lower() and 'eletrônica' in data['response'].lower():
                print("✅ Resposta de apresentação adequada!")
                successful_tests += 1
            else:
                print("⚠️  Resposta de apresentação pode estar incompleta")
        
        total_tests += 1
        
        # Resultado final
        success_rate = (successful_tests / total_tests) * 100
        print(f"\n🎯 Resultado Final:")
        print(f"✅ Testes bem-sucedidos: {successful_tests}/{total_tests}")
        print(f"📊 Taxa de sucesso: {success_rate:.1f}%")
        
        if success_rate >= 80:
            print("🎉 Assistente IA funcionando excelentemente!")
            print("🤖 Carol pode usar com confiança para:")
            print("   • Dicas de desenvolvimento")
            print("   • Conceitos de eletrônica")
            print("   • Orientação sobre projetos")
            print("   • Tecnologias do mercado")
        elif success_rate >= 60:
            print("👍 Assistente IA funcionando bem!")
            print("💡 Algumas respostas podem precisar de ajustes")
        else:
            print("⚠️  Assistente IA precisa de melhorias")
            print("🔧 Verifique a base de conhecimento")
        
        return success_rate >= 60
        
    except requests.exceptions.ConnectionError:
        print("❌ Erro de conexão: Backend não está respondendo")
        return False
    except requests.exceptions.Timeout:
        print("❌ Timeout: Assistente demorou para responder")
        return False
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        return False

def main():
    print("🚀 Iniciando teste do Assistente IA...")
    
    # Inicia o backend
    print("🔧 Iniciando backend...")
    backend_process = start_backend()
    
    try:
        # Testa o assistente
        success = test_ai_assistant()
        
        if success:
            print("\n✅ Assistente IA está funcionando!")
            print("🎯 Próximos passos:")
            print("   1. Execute: ./start.sh")
            print("   2. Vá para 'Braço Direito da Carol'")
            print("   3. Faça perguntas sobre desenvolvimento e eletrônica")
            print("   4. Use os botões de pergunta rápida")
        else:
            print("\n❌ Assistente IA precisa de ajustes")
            
    finally:
        # Para o backend
        print("\n🛑 Parando backend...")
        backend_process.terminate()
        backend_process.wait()

if __name__ == '__main__':
    main()
