#!/usr/bin/env python3
"""
Script para testar as funcionalidades de CRUD (Create, Read, Update, Delete)
do StudyBoost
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

def test_crud_operations():
    """Testa operações CRUD"""
    base_url = 'http://127.0.0.1:5000/api'
    
    print("🧪 Testando operações CRUD...")
    
    # Aguarda o servidor iniciar
    time.sleep(3)
    
    try:
        # Teste 1: Criar matéria
        print("\n📚 Teste 1: Criando nova matéria...")
        new_subject = {
            'name': 'Teste CRUD',
            'color': '#ff6b6b'
        }
        response = requests.post(f'{base_url}/subjects', json=new_subject, timeout=5)
        if response.status_code == 200:
            subject_data = response.json()
            subject_id = subject_data['id']
            print(f"✅ Matéria criada com ID: {subject_id}")
        else:
            print(f"❌ Erro ao criar matéria: {response.status_code}")
            return False
        
        # Teste 2: Editar matéria
        print("\n✏️ Teste 2: Editando matéria...")
        updated_subject = {
            'name': 'Teste CRUD Editado',
            'color': '#4ecdc4'
        }
        response = requests.put(f'{base_url}/subjects/{subject_id}', json=updated_subject, timeout=5)
        if response.status_code == 200:
            print("✅ Matéria editada com sucesso")
        else:
            print(f"❌ Erro ao editar matéria: {response.status_code}")
            return False
        
        # Teste 3: Criar flashcard
        print("\n🃏 Teste 3: Criando flashcard...")
        new_flashcard = {
            'subject_id': subject_id,
            'question': 'Pergunta de teste CRUD?',
            'answer': 'Resposta de teste CRUD'
        }
        response = requests.post(f'{base_url}/flashcards', json=new_flashcard, timeout=5)
        if response.status_code == 200:
            flashcard_data = response.json()
            flashcard_id = flashcard_data['id']
            print(f"✅ Flashcard criado com ID: {flashcard_id}")
        else:
            print(f"❌ Erro ao criar flashcard: {response.status_code}")
            return False
        
        # Teste 4: Editar flashcard
        print("\n✏️ Teste 4: Editando flashcard...")
        updated_flashcard = {
            'subject_id': subject_id,
            'question': 'Pergunta de teste CRUD editada?',
            'answer': 'Resposta de teste CRUD editada'
        }
        response = requests.put(f'{base_url}/flashcards/{flashcard_id}', json=updated_flashcard, timeout=5)
        if response.status_code == 200:
            print("✅ Flashcard editado com sucesso")
        else:
            print(f"❌ Erro ao editar flashcard: {response.status_code}")
            return False
        
        # Teste 5: Tentar excluir matéria com flashcard (deve falhar)
        print("\n🚫 Teste 5: Tentando excluir matéria com flashcard...")
        response = requests.delete(f'{base_url}/subjects/{subject_id}', timeout=5)
        if response.status_code == 400:
            error_data = response.json()
            print(f"✅ Exclusão bloqueada corretamente: {error_data['error']}")
        else:
            print(f"❌ Deveria ter bloqueado a exclusão: {response.status_code}")
            return False
        
        # Teste 6: Excluir flashcard
        print("\n🗑️ Teste 6: Excluindo flashcard...")
        response = requests.delete(f'{base_url}/flashcards/{flashcard_id}', timeout=5)
        if response.status_code == 200:
            print("✅ Flashcard excluído com sucesso")
        else:
            print(f"❌ Erro ao excluir flashcard: {response.status_code}")
            return False
        
        # Teste 7: Excluir matéria (agora deve funcionar)
        print("\n🗑️ Teste 7: Excluindo matéria...")
        response = requests.delete(f'{base_url}/subjects/{subject_id}', timeout=5)
        if response.status_code == 200:
            print("✅ Matéria excluída com sucesso")
        else:
            print(f"❌ Erro ao excluir matéria: {response.status_code}")
            return False
        
        # Teste 8: Verificar se foi realmente excluída
        print("\n🔍 Teste 8: Verificando exclusão...")
        response = requests.get(f'{base_url}/subjects', timeout=5)
        if response.status_code == 200:
            subjects = response.json()
            test_subjects = [s for s in subjects if s['name'].startswith('Teste CRUD')]
            if len(test_subjects) == 0:
                print("✅ Matéria realmente excluída")
            else:
                print(f"❌ Matéria ainda existe: {test_subjects}")
                return False
        
        print("\n🎉 Todos os testes CRUD passaram!")
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Erro de conexão: Não foi possível conectar ao servidor")
        return False
    except requests.exceptions.Timeout:
        print("❌ Timeout: O servidor não respondeu a tempo")
        return False
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        return False

def main():
    print("🚀 Iniciando teste CRUD do StudyBoost...")
    
    # Inicia o backend
    print("🔧 Iniciando backend...")
    backend_process = start_backend()
    
    try:
        # Testa as operações CRUD
        success = test_crud_operations()
        
        if success:
            print("\n✅ Todas as funcionalidades CRUD estão funcionando!")
            print("🎯 Você pode usar o app com confiança:")
            print("   • Criar, editar e excluir matérias")
            print("   • Criar, editar e excluir flashcards")
            print("   • Proteção contra exclusão acidental")
        else:
            print("\n❌ Alguns testes falharam. Verifique os logs acima.")
            
    finally:
        # Para o backend
        print("\n🛑 Parando backend...")
        backend_process.terminate()
        backend_process.wait()

if __name__ == '__main__':
    main()
