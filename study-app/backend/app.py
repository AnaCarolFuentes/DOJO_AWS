from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime, timedelta
import sqlite3
import json
import os

app = Flask(__name__)
CORS(app)  # Permite requisições do frontend

# Configuração do banco de dados
DATABASE = '../database/study_app.db'

def init_db():
    """Inicializa o banco de dados com as tabelas necessárias"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Tabela de matérias
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            color TEXT DEFAULT '#3498db',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de flashcards
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS flashcards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_id INTEGER,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            difficulty INTEGER DEFAULT 1,
            last_reviewed TIMESTAMP,
            next_review TIMESTAMP,
            review_count INTEGER DEFAULT 0,
            FOREIGN KEY (subject_id) REFERENCES subjects (id)
        )
    ''')
    
    # Tabela de sessões de estudo
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_id INTEGER,
            duration INTEGER,
            session_type TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (subject_id) REFERENCES subjects (id)
        )
    ''')
    
    # Tabela de conceitos (para mapa mental)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS concepts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_id INTEGER,
            name TEXT NOT NULL,
            description TEXT,
            parent_id INTEGER,
            position_x REAL DEFAULT 0,
            position_y REAL DEFAULT 0,
            FOREIGN KEY (subject_id) REFERENCES subjects (id),
            FOREIGN KEY (parent_id) REFERENCES concepts (id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Rotas da API

@app.route('/api/subjects', methods=['GET', 'POST'])
def handle_subjects():
    if request.method == 'GET':
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM subjects ORDER BY name')
        subjects = [{'id': row[0], 'name': row[1], 'color': row[2]} for row in cursor.fetchall()]
        conn.close()
        return jsonify(subjects)
    
    elif request.method == 'POST':
        data = request.json
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO subjects (name, color) VALUES (?, ?)', 
                      (data['name'], data.get('color', '#3498db')))
        conn.commit()
        subject_id = cursor.lastrowid
        conn.close()
        return jsonify({'id': subject_id, 'message': 'Matéria criada com sucesso'})

@app.route('/api/flashcards', methods=['GET', 'POST'])
def handle_flashcards():
    if request.method == 'GET':
        subject_id = request.args.get('subject_id')
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        if subject_id:
            cursor.execute('''
                SELECT f.*, s.name as subject_name 
                FROM flashcards f 
                JOIN subjects s ON f.subject_id = s.id 
                WHERE f.subject_id = ?
                ORDER BY f.next_review ASC
            ''', (subject_id,))
        else:
            cursor.execute('''
                SELECT f.*, s.name as subject_name 
                FROM flashcards f 
                JOIN subjects s ON f.subject_id = s.id 
                ORDER BY f.next_review ASC
            ''')
        
        flashcards = []
        for row in cursor.fetchall():
            flashcards.append({
                'id': row[0],
                'subject_id': row[1],
                'question': row[2],
                'answer': row[3],
                'difficulty': row[4],
                'last_reviewed': row[5],
                'next_review': row[6],
                'review_count': row[7],
                'subject_name': row[8]
            })
        
        conn.close()
        return jsonify(flashcards)
    
    elif request.method == 'POST':
        data = request.json
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Próxima revisão em 1 dia para novos cards
        next_review = datetime.now() + timedelta(days=1)
        
        cursor.execute('''
            INSERT INTO flashcards (subject_id, question, answer, next_review) 
            VALUES (?, ?, ?, ?)
        ''', (data['subject_id'], data['question'], data['answer'], next_review))
        
        conn.commit()
        flashcard_id = cursor.lastrowid
        conn.close()
        return jsonify({'id': flashcard_id, 'message': 'Flashcard criado com sucesso'})

@app.route('/api/flashcards/<int:card_id>/review', methods=['POST'])
def review_flashcard(card_id):
    """Atualiza flashcard após revisão com algoritmo de repetição espaçada"""
    data = request.json
    difficulty = data.get('difficulty', 1)  # 1=fácil, 2=médio, 3=difícil
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Busca o card atual
    cursor.execute('SELECT review_count FROM flashcards WHERE id = ?', (card_id,))
    result = cursor.fetchone()
    
    if not result:
        return jsonify({'error': 'Flashcard não encontrado'}), 404
    
    review_count = result[0] + 1
    
    # Algoritmo simples de repetição espaçada
    if difficulty == 1:  # Fácil
        days_to_next = min(review_count * 2, 30)
    elif difficulty == 2:  # Médio
        days_to_next = max(1, review_count)
    else:  # Difícil
        days_to_next = 1
    
    next_review = datetime.now() + timedelta(days=days_to_next)
    
    cursor.execute('''
        UPDATE flashcards 
        SET last_reviewed = ?, next_review = ?, review_count = ?, difficulty = ?
        WHERE id = ?
    ''', (datetime.now(), next_review, review_count, difficulty, card_id))
    
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Revisão registrada com sucesso'})

@app.route('/api/study-sessions', methods=['GET', 'POST'])
def handle_study_sessions():
    if request.method == 'GET':
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT ss.*, s.name as subject_name 
            FROM study_sessions ss 
            JOIN subjects s ON ss.subject_id = s.id 
            ORDER BY ss.created_at DESC
        ''')
        
        sessions = []
        for row in cursor.fetchall():
            sessions.append({
                'id': row[0],
                'subject_id': row[1],
                'duration': row[2],
                'session_type': row[3],
                'notes': row[4],
                'created_at': row[5],
                'subject_name': row[6]
            })
        
        conn.close()
        return jsonify(sessions)
    
    elif request.method == 'POST':
        data = request.json
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO study_sessions (subject_id, duration, session_type, notes) 
            VALUES (?, ?, ?, ?)
        ''', (data['subject_id'], data['duration'], data['session_type'], data.get('notes', '')))
        
        conn.commit()
        session_id = cursor.lastrowid
        conn.close()
        return jsonify({'id': session_id, 'message': 'Sessão de estudo registrada'})

@app.route('/api/subjects/<int:subject_id>', methods=['PUT', 'DELETE'])
def handle_subject_by_id(subject_id):
    if request.method == 'PUT':
        data = request.json
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('UPDATE subjects SET name = ?, color = ? WHERE id = ?', 
                      (data['name'], data.get('color', '#3498db'), subject_id))
        
        if cursor.rowcount == 0:
            conn.close()
            return jsonify({'error': 'Matéria não encontrada'}), 404
        
        conn.commit()
        conn.close()
        return jsonify({'message': 'Matéria atualizada com sucesso'})
    
    elif request.method == 'DELETE':
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Verifica se a matéria existe
        cursor.execute('SELECT COUNT(*) FROM subjects WHERE id = ?', (subject_id,))
        if cursor.fetchone()[0] == 0:
            conn.close()
            return jsonify({'error': 'Matéria não encontrada'}), 404
        
        # Verifica se há flashcards ou sessões associadas
        cursor.execute('SELECT COUNT(*) FROM flashcards WHERE subject_id = ?', (subject_id,))
        flashcard_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM study_sessions WHERE subject_id = ?', (subject_id,))
        session_count = cursor.fetchone()[0]
        
        if flashcard_count > 0 or session_count > 0:
            conn.close()
            return jsonify({
                'error': f'Não é possível excluir. Esta matéria possui {flashcard_count} flashcards e {session_count} sessões de estudo.',
                'suggestion': 'Exclua primeiro os flashcards e sessões associadas.'
            }), 400
        
        # Exclui a matéria
        cursor.execute('DELETE FROM subjects WHERE id = ?', (subject_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Matéria excluída com sucesso'})

@app.route('/api/flashcards/<int:card_id>', methods=['PUT', 'DELETE'])
def handle_flashcard_by_id(card_id):
    if request.method == 'PUT':
        data = request.json
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE flashcards 
            SET subject_id = ?, question = ?, answer = ? 
            WHERE id = ?
        ''', (data['subject_id'], data['question'], data['answer'], card_id))
        
        if cursor.rowcount == 0:
            conn.close()
            return jsonify({'error': 'Flashcard não encontrado'}), 404
        
        conn.commit()
        conn.close()
        return jsonify({'message': 'Flashcard atualizado com sucesso'})
    
    elif request.method == 'DELETE':
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM flashcards WHERE id = ?', (card_id,))
        
        if cursor.rowcount == 0:
            conn.close()
            return jsonify({'error': 'Flashcard não encontrado'}), 404
        
        conn.commit()
        conn.close()
        return jsonify({'message': 'Flashcard excluído com sucesso'})

@app.route('/api/study-sessions/<int:session_id>', methods=['DELETE'])
def delete_study_session(session_id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM study_sessions WHERE id = ?', (session_id,))
    
    if cursor.rowcount == 0:
        conn.close()
        return jsonify({'error': 'Sessão não encontrada'}), 404
    
    conn.commit()
    conn.close()
    return jsonify({'message': 'Sessão excluída com sucesso'})

@app.route('/api/ai-assistant', methods=['POST'])
def ai_assistant():
    """Assistente IA especializado para Carol"""
    data = request.json
    user_message = data.get('message', '').lower()
    
    # Base de conhecimento do assistente
    responses = {
        # Desenvolvimento - Python
        'python': {
            'keywords': ['python', 'py', 'django', 'flask', 'pandas', 'numpy'],
            'response': """🐍 **Python - Dicas para começar:**

**Para projetos web:**
• **Flask**: Ideal para APIs simples e aprendizado
• **Django**: Framework completo para aplicações robustas
• **FastAPI**: Moderno, rápido, com documentação automática

**APIs populares para integrar:**
• **REST APIs**: requests, httpx
• **GraphQL**: graphene-python
• **Banco de dados**: SQLAlchemy, Django ORM

**Ferramentas essenciais:**
• **Ambiente virtual**: venv, conda
• **Gerenciamento**: pip, poetry
• **Testes**: pytest, unittest

**Dica de mercado:** FastAPI está em alta para APIs modernas! 🚀"""
        },
        
        # Desenvolvimento - JavaScript
        'javascript': {
            'keywords': ['javascript', 'js', 'node', 'react', 'vue', 'angular'],
            'response': """⚡ **JavaScript - Ecossistema atual:**

**Frontend frameworks em alta:**
• **React**: Mais usado no mercado, boa para SPAs
• **Vue.js**: Curva de aprendizado suave
• **Svelte**: Performance excelente, crescendo

**Backend (Node.js):**
• **Express**: Clássico e confiável
• **Fastify**: Mais rápido que Express
• **NestJS**: Estruturado, inspirado no Angular

**APIs e ferramentas:**
• **Axios/Fetch**: Para requisições HTTP
• **Socket.io**: WebSockets em tempo real
• **JWT**: Autenticação moderna

**Tendência:** TypeScript está dominando o mercado JS! 📈"""
        },
        
        # Eletrônica - Arduino
        'arduino': {
            'keywords': ['arduino', 'uno', 'nano', 'esp32', 'esp8266', 'microcontrolador'],
            'response': """🔧 **Arduino - Fundamentos:**

**Arduino Uno - Especificações:**
• **Microcontrolador**: ATmega328P
• **Tensão**: 5V (entrada 7-12V)
• **Pinos digitais**: 14 (6 PWM)
• **Pinos analógicos**: 6 (ADC 10-bit)
• **Memória**: 32KB Flash, 2KB SRAM

**Projetos para começar:**
1. **LED piscante** (Hello World)
2. **Sensor de temperatura** (LM35/DHT22)
3. **Controle de servo motor**
4. **Display LCD 16x2**

**Dicas importantes:**
• Use resistores limitadores com LEDs (220Ω)
• Pull-up/pull-down em botões
• Cuidado com corrente máxima (40mA por pino)

**Evolução:** ESP32 tem WiFi/Bluetooth integrado! 📡"""
        },
        
        # Eletrônica - Componentes
        'componentes': {
            'keywords': ['resistor', 'capacitor', 'transistor', 'diodo', 'led', 'componente'],
            'response': """⚡ **Componentes Eletrônicos Básicos:**

**Resistor:**
• **Função**: Limita corrente, divide tensão
• **Lei de Ohm**: V = R × I
• **Código de cores**: Para identificar valor
• **Uso comum**: Proteção de LEDs, pull-up/down

**Capacitor:**
• **Função**: Armazena energia, filtra ruído
• **Tipos**: Cerâmico (pequenos valores), eletrolítico (grandes)
• **Polaridade**: Eletrolíticos têm polo positivo/negativo
• **Uso comum**: Filtros de fonte, acoplamento AC

**Transistor (BJT):**
• **Função**: Amplifica corrente, chave eletrônica
• **Tipos**: NPN (mais comum), PNP
• **Terminais**: Base, Coletor, Emissor
• **Uso comum**: Controlar cargas maiores

**Dica prática:** Sempre calcule a corrente antes de conectar! ⚠️"""
        },
        
        # Desenvolvimento - APIs
        'api': {
            'keywords': ['api', 'rest', 'graphql', 'endpoint', 'json', 'http'],
            'response': """🌐 **APIs Populares no Mercado:**

**APIs para aprender:**
• **JSONPlaceholder**: Testes e protótipos
• **OpenWeatherMap**: Dados meteorológicos
• **GitHub API**: Dados de repositórios
• **ViaCEP**: CEPs brasileiros (gratuita!)

**Padrões modernos:**
• **REST**: Ainda dominante, fácil de entender
• **GraphQL**: Flexível, uma query para tudo
• **gRPC**: Alta performance, microserviços

**Autenticação:**
• **JWT**: Tokens stateless
• **OAuth 2.0**: Login social (Google, GitHub)
• **API Keys**: Simples para APIs públicas

**Ferramentas essenciais:**
• **Postman/Insomnia**: Testar APIs
• **Swagger/OpenAPI**: Documentação
• **Rate limiting**: Controlar uso

**Tendência:** APIs GraphQL crescendo 30% ao ano! 📊"""
        },
        
        # Microcontroladores avançados
        'esp32': {
            'keywords': ['esp32', 'esp8266', 'wifi', 'bluetooth', 'iot'],
            'response': """📡 **ESP32 - Microcontrolador IoT:**

**Vantagens sobre Arduino:**
• **WiFi/Bluetooth** integrado
• **Dual-core** (240MHz cada)
• **Mais memória**: 520KB SRAM
• **Mais pinos**: GPIO, ADC, DAC, PWM

**Protocolos de comunicação:**
• **WiFi**: Cliente/Access Point
• **Bluetooth**: Classic e BLE
• **SPI/I2C**: Sensores e displays
• **UART**: Comunicação serial

**Projetos IoT populares:**
1. **Estação meteorológica** com envio para nuvem
2. **Controle remoto** via app mobile
3. **Sensor de presença** com notificação
4. **Display web** para monitoramento

**Plataformas de desenvolvimento:**
• **Arduino IDE**: Familiar e simples
• **PlatformIO**: Mais profissional
• **ESP-IDF**: Framework oficial Espressif

**Dica:** Use deep sleep para economizar bateria! 🔋"""
        },
        
        # Linguagens de programação
        'linguagem': {
            'keywords': ['linguagem', 'programação', 'aprender', 'começar', 'qual'],
            'response': """💻 **Linguagens em Alta no Mercado 2024:**

**Para iniciantes:**
• **Python**: Sintaxe simples, versatil
• **JavaScript**: Essencial para web
• **Java**: Corporativo, Android

**Tendências crescentes:**
• **Rust**: Segurança de memória, performance
• **Go**: Simplicidade, concorrência
• **TypeScript**: JavaScript tipado

**Por área:**
• **Web Frontend**: JavaScript/TypeScript
• **Web Backend**: Python, Node.js, Java
• **Mobile**: Kotlin, Swift, Flutter (Dart)
• **Data Science**: Python, R
• **Sistemas**: C++, Rust, Go

**Dica estratégica:**
1. **Domine uma linguagem** completamente
2. **Aprenda conceitos** (algoritmos, padrões)
3. **Pratique projetos** reais
4. **Contribua open source**

**Mercado:** Full-stack com Python/JS está em alta! 🚀"""
        }
    }
    
    # Procura por palavras-chave na mensagem
    best_match = None
    max_matches = 0
    
    for category, data in responses.items():
        matches = sum(1 for keyword in data['keywords'] if keyword in user_message)
        if matches > max_matches:
            max_matches = matches
            best_match = data['response']
    
    # Respostas específicas para perguntas comuns
    if any(word in user_message for word in ['como', 'começar', 'iniciar']):
        if 'projeto' in user_message:
            best_match = """🚀 **Como Iniciar um Projeto - Metodologia:**

**1. Planejamento (20% do tempo):**
• Defina o **objetivo** claramente
• Liste **funcionalidades** essenciais
• Escolha **tecnologias** adequadas
• Estime **tempo** realisticamente

**2. Setup do Ambiente:**
• Configure **controle de versão** (Git)
• Prepare **ambiente de desenvolvimento**
• Documente **dependências**
• Crie **estrutura de pastas**

**3. MVP (Minimum Viable Product):**
• Comece com **funcionalidade básica**
• Teste **cedo e frequentemente**
• Colete **feedback** de usuários
• Itere **rapidamente**

**4. Boas Práticas:**
• **Commits** pequenos e frequentes
• **Testes** desde o início
• **Documentação** clara
• **Code review** quando possível

**Dica de ouro:** Comece simples, evolua gradualmente! 📈"""
    
    elif any(word in user_message for word in ['circuito', 'esquema', 'eletrônico']):
        best_match = """🔌 **Projetando Circuitos - Passo a Passo:**

**1. Análise do Problema:**
• Qual a **função** do circuito?
• Quais **especificações** (tensão, corrente)?
• Que **componentes** são necessários?

**2. Cálculos Básicos:**
• **Lei de Ohm**: V = R × I
• **Potência**: P = V × I
• **Divisor de tensão**: Vout = Vin × (R2/(R1+R2))
• **Corrente máxima** dos componentes

**3. Simulação:**
• **Tinkercad**: Gratuito, fácil para iniciantes
• **LTSpice**: Profissional, análise avançada
• **Proteus**: Microcontroladores

**4. Prototipagem:**
• **Protoboard**: Testes rápidos
• **Perfboard**: Protótipos permanentes
• **PCB**: Versão final profissional

**⚠️ Cuidados importantes:**
• Verifique **polaridade** (LEDs, capacitores)
• Calcule **resistores limitadores**
• Use **fusíveis** para proteção
• Meça **antes de energizar**

**Ferramenta recomendada:** Multímetro é essencial! 🔧"""
    
    # Resposta padrão se não encontrar match específico
    if not best_match:
        best_match = """🤖 **Olá! Sou seu Braço Direito especializado em:**

• **Desenvolvimento**: Python, JavaScript, APIs, frameworks
• **Eletrônica**: Arduino, ESP32, componentes, circuitos
• **Orientação**: Como iniciar projetos, boas práticas
• **Mercado**: Tecnologias em alta, ferramentas populares

**Exemplos de perguntas:**
• "Como começar um projeto em Python?"
• "Qual a diferença entre resistor e capacitor?"
• "Quais APIs são populares para web?"
• "Como funciona o Arduino ESP32?"

**Lembre-se:** Não vou fazer seu código, mas vou te guiar para que você se torne uma desenvolvedora ainda melhor! 💪

**O que você gostaria de saber?** 🤔"""
    
    return jsonify({
        'response': best_match,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Retorna estatísticas de estudo"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Total de horas estudadas
    cursor.execute('SELECT SUM(duration) FROM study_sessions')
    total_minutes = cursor.fetchone()[0] or 0
    
    # Sessões por matéria
    cursor.execute('''
        SELECT s.name, COUNT(ss.id), SUM(ss.duration)
        FROM subjects s
        LEFT JOIN study_sessions ss ON s.id = ss.subject_id
        GROUP BY s.id, s.name
    ''')
    
    subjects_stats = []
    for row in cursor.fetchall():
        subjects_stats.append({
            'subject': row[0],
            'sessions': row[1],
            'total_minutes': row[2] or 0
        })
    
    # Cards para revisar hoje
    cursor.execute('SELECT COUNT(*) FROM flashcards WHERE date(next_review) <= date("now")')
    cards_due = cursor.fetchone()[0]
    
    conn.close()
    
    return jsonify({
        'total_hours': round(total_minutes / 60, 1),
        'subjects_stats': subjects_stats,
        'cards_due_today': cards_due
    })

if __name__ == '__main__':
    # Cria diretório do banco se não existir
    os.makedirs('../database', exist_ok=True)
    init_db()
    app.run(debug=True, port=5000)
