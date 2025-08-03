#!/usr/bin/env python3
"""
Script para popular o banco de dados com dados de exemplo
para testar o StudyBoost
"""

import sqlite3
from datetime import datetime, timedelta
import os

# Caminho do banco de dados
DATABASE = 'database/study_app.db'

def setup_sample_data():
    """Cria dados de exemplo para testar o aplicativo"""
    
    # Cria diretório se não existir
    os.makedirs('database', exist_ok=True)
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Limpa dados existentes (opcional)
    cursor.execute('DELETE FROM study_sessions')
    cursor.execute('DELETE FROM flashcards')
    cursor.execute('DELETE FROM concepts')
    cursor.execute('DELETE FROM subjects')
    
    print("🗑️  Dados anteriores removidos")
    
    # Insere matérias de exemplo
    subjects_data = [
        ('Algoritmos e Estruturas de Dados', '#e74c3c'),
        ('Sistemas Operacionais', '#3498db'),
        ('Redes de Computadores', '#2ecc71'),
        ('Banco de Dados', '#f39c12'),
        ('Engenharia de Software', '#9b59b6'),
        ('Arquitetura de Computadores', '#1abc9c')
    ]
    
    cursor.executemany('INSERT INTO subjects (name, color) VALUES (?, ?)', subjects_data)
    print("📚 Matérias de exemplo criadas")
    
    # Busca IDs das matérias criadas
    cursor.execute('SELECT id, name FROM subjects')
    subjects = dict(cursor.fetchall())
    subject_ids = list(subjects.keys())
    
    # Insere flashcards de exemplo
    flashcards_data = [
        # Algoritmos e Estruturas de Dados
        (subject_ids[0], 'O que é complexidade de tempo Big O?', 
         'Big O é uma notação que descreve o comportamento assintótico de algoritmos, representando o pior caso de tempo de execução em função do tamanho da entrada.'),
        
        (subject_ids[0], 'Qual a diferença entre pilha e fila?', 
         'Pilha (Stack) segue LIFO (Last In, First Out) - último a entrar é o primeiro a sair. Fila (Queue) segue FIFO (First In, First Out) - primeiro a entrar é o primeiro a sair.'),
        
        (subject_ids[0], 'O que é uma árvore binária de busca?', 
         'É uma árvore binária onde para cada nó: todos os valores na subárvore esquerda são menores, e todos os valores na subárvore direita são maiores que o valor do nó.'),
        
        # Sistemas Operacionais
        (subject_ids[1], 'O que é um processo?', 
         'Um processo é um programa em execução, incluindo o código do programa, dados, pilha, contador de programa e registradores.'),
        
        (subject_ids[1], 'Explique o conceito de deadlock', 
         'Deadlock ocorre quando dois ou mais processos ficam bloqueados indefinidamente, cada um esperando por um recurso que está sendo usado pelo outro.'),
        
        # Redes de Computadores
        (subject_ids[2], 'O que é o modelo OSI?', 
         'O modelo OSI (Open Systems Interconnection) é um modelo conceitual de 7 camadas que padroniza as funções de comunicação em redes: Física, Enlace, Rede, Transporte, Sessão, Apresentação e Aplicação.'),
        
        (subject_ids[2], 'Diferença entre TCP e UDP?', 
         'TCP é confiável, orientado à conexão, garante entrega e ordem. UDP é não-confiável, sem conexão, mais rápido mas não garante entrega nem ordem.'),
        
        # Banco de Dados
        (subject_ids[3], 'O que é normalização?', 
         'Normalização é o processo de organizar dados em um banco para reduzir redundância e dependências, dividindo tabelas grandes em menores e definindo relacionamentos.'),
        
        (subject_ids[3], 'Explique ACID em bancos de dados', 
         'ACID: Atomicidade (tudo ou nada), Consistência (regras mantidas), Isolamento (transações independentes), Durabilidade (dados persistem após commit).'),
        
        # Engenharia de Software
        (subject_ids[4], 'O que é metodologia ágil?', 
         'Metodologias ágeis são abordagens de desenvolvimento que enfatizam colaboração, flexibilidade, entrega contínua e resposta rápida a mudanças.'),
        
        (subject_ids[4], 'Explique o padrão MVC', 
         'MVC (Model-View-Controller) separa aplicação em 3 componentes: Model (dados/lógica), View (interface), Controller (controla interação entre Model e View).')
    ]
    
    # Calcula datas de revisão (alguns para hoje, outros para o futuro)
    now = datetime.now()
    for i, (subject_id, question, answer) in enumerate(flashcards_data):
        # Alguns cards para revisar hoje, outros no futuro
        if i % 3 == 0:
            next_review = now - timedelta(hours=1)  # Atrasado
        elif i % 3 == 1:
            next_review = now + timedelta(hours=2)  # Para hoje
        else:
            next_review = now + timedelta(days=i % 7 + 1)  # Futuro
            
        cursor.execute('''
            INSERT INTO flashcards (subject_id, question, answer, next_review, review_count) 
            VALUES (?, ?, ?, ?, ?)
        ''', (subject_id, question, answer, next_review, i % 5))
    
    print("🃏 Flashcards de exemplo criados")
    
    # Insere sessões de estudo de exemplo
    sessions_data = []
    for i in range(15):  # 15 sessões nos últimos dias
        subject_id = subject_ids[i % len(subject_ids)]
        duration = [25, 30, 45, 50][i % 4]  # Variação de duração
        session_type = ['pomodoro', 'revisao', 'exercicios'][i % 3]
        created_at = now - timedelta(days=i // 3, hours=i % 24)
        
        sessions_data.append((subject_id, duration, session_type, f'Sessão de {session_type}', created_at))
    
    cursor.executemany('''
        INSERT INTO study_sessions (subject_id, duration, session_type, notes, created_at) 
        VALUES (?, ?, ?, ?, ?)
    ''', sessions_data)
    
    print("⏱️  Sessões de estudo de exemplo criadas")
    
    # Insere alguns conceitos para mapa mental
    concepts_data = [
        (subject_ids[0], 'Estruturas de Dados', 'Formas de organizar e armazenar dados', None, 0, 0),
        (subject_ids[0], 'Arrays', 'Estrutura linear de elementos do mesmo tipo', 1, -100, 50),
        (subject_ids[0], 'Listas Ligadas', 'Estrutura dinâmica com nós conectados', 1, 100, 50),
        (subject_ids[0], 'Árvores', 'Estrutura hierárquica com nós pai e filhos', 1, 0, 100),
        (subject_ids[0], 'Grafos', 'Estrutura com vértices e arestas', 1, 0, -50),
    ]
    
    cursor.executemany('''
        INSERT INTO concepts (subject_id, name, description, parent_id, position_x, position_y) 
        VALUES (?, ?, ?, ?, ?, ?)
    ''', concepts_data)
    
    print("🧠 Conceitos de exemplo criados")
    
    conn.commit()
    conn.close()
    
    print("✅ Dados de exemplo configurados com sucesso!")
    print("📊 Resumo:")
    print(f"   • {len(subjects_data)} matérias")
    print(f"   • {len(flashcards_data)} flashcards")
    print(f"   • {len(sessions_data)} sessões de estudo")
    print(f"   • {len(concepts_data)} conceitos")
    print("\n🚀 Agora você pode executar: ./start.sh")

if __name__ == '__main__':
    setup_sample_data()
