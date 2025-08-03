# StudyBoost - App de Reforço de Estudos 🎓

## Descrição
Aplicativo pessoal para reforço de estudos em Engenharia de Computação, focado em melhorar absorção de conhecimento e produtividade. Desenvolvido especificamente para estudantes que querem se tornar melhores desenvolvedores e engenheiros.

## ✨ Funcionalidades

### 📊 Dashboard
- Visão geral das estatísticas de estudo
- Horas totais estudadas
- Flashcards pendentes para revisão
- Sessões de estudo recentes
- Ações rápidas para iniciar estudos

### 📚 Gerenciamento de Matérias
- Criação e organização de matérias
- Cores personalizadas para cada matéria
- Estatísticas por matéria

### 🃏 Sistema de Flashcards Inteligente
- Criação de flashcards por matéria
- **Algoritmo de repetição espaçada**: cards difíceis aparecem mais frequentemente
- Sistema de dificuldade (Fácil, Médio, Difícil)
- Revisão baseada em cronograma otimizado
- Filtros por matéria

### ⏰ Timer Pomodoro Integrado
- Timer configurável para sessões de foco
- Pausas automáticas
- Registro automático de sessões de estudo
- Seleção de matéria para cada sessão
- Configuração personalizada de tempos

### 🤖 Braço Direito da Carol (Assistente IA)
- **Chat inteligente** especializado em desenvolvimento e eletrônica
- **Orientação técnica** sem fazer o trabalho por você
- **Base de conhecimento** em Python, JavaScript, Arduino, ESP32
- **Dicas de mercado** e tecnologias em alta
- **Interface moderna** com formatação rica e botões rápidos

### 📈 Acompanhamento de Progresso
- Gráficos de horas estudadas por matéria
- Estatísticas detalhadas de sessões
- Histórico completo de estudos
- Métricas de produtividade

## 🛠️ Tecnologias Utilizadas

### Backend
- **Python 3.8+**
- **Flask** - Framework web
- **SQLite** - Banco de dados
- **Flask-CORS** - Suporte a CORS

### Frontend
- **HTML5** - Estrutura
- **CSS3** - Estilização moderna e responsiva
- **JavaScript (Vanilla)** - Interatividade
- **Font Awesome** - Ícones

## 🚀 Como Executar

### Pré-requisitos
- Python 3.8 ou superior
- pip3 (gerenciador de pacotes Python)

### Instalação Rápida

1. **Clone ou baixe o projeto**
```bash
cd /home/carolfuentes/study-app
```

2. **Execute o script de configuração de dados de exemplo** (opcional)
```bash
python3 setup_sample_data.py
```

3. **Inicie o aplicativo**
```bash
./start.sh
```

O script irá:
- Instalar as dependências automaticamente
- Iniciar o servidor backend na porta 5000
- Abrir o frontend no seu navegador padrão

### Instalação Manual

1. **Instale as dependências do backend**
```bash
cd backend
pip3 install -r requirements.txt
```

2. **Inicie o servidor backend**
```bash
python3 app.py
```

3. **Abra o frontend**
Abra o arquivo `frontend/index.html` no seu navegador

## 📁 Estrutura do Projeto

```
study-app/
├── README.md                 # Documentação
├── start.sh                 # Script de inicialização
├── setup_sample_data.py     # Dados de exemplo
├── backend/                 # Servidor Python
│   ├── app.py              # Aplicação Flask principal
│   └── requirements.txt    # Dependências Python
├── frontend/               # Interface do usuário
│   ├── index.html         # Página principal
│   ├── css/
│   │   └── style.css      # Estilos
│   └── js/
│       └── app.js         # Lógica JavaScript
└── database/              # Banco de dados SQLite
    └── study_app.db       # Arquivo do banco (criado automaticamente)
```

## 🎯 Como Usar

### 1. Configuração Inicial
- Acesse o aplicativo pelo navegador
- Vá para "Matérias" e crie suas matérias do curso
- Escolha cores para facilitar a identificação

### 2. Criando Flashcards
- Vá para a seção "Flashcards"
- Clique em "Novo Flashcard"
- Selecione a matéria, escreva a pergunta e resposta
- O sistema automaticamente agendará a primeira revisão

### 3. Estudando com Flashcards
- Cards que precisam ser revisados aparecem destacados
- Clique em "Revisar Agora" para iniciar
- Após ver a resposta, classifique a dificuldade:
  - **Fácil**: Próxima revisão em mais tempo
  - **Médio**: Revisão em tempo padrão
  - **Difícil**: Revisão em breve

### 4. Usando o Timer Pomodoro
- Vá para "Pomodoro"
- Selecione a matéria que vai estudar
- Configure os tempos de foco e pausa
- Clique em "Iniciar" e foque nos estudos
- O sistema registra automaticamente suas sessões

### 5. Usando o Assistente IA
- Vá para "Braço Direito da Carol"
- Use os botões de pergunta rápida ou digite sua dúvida
- Pergunte sobre desenvolvimento, eletrônica, projetos
- Exemplos:
  - "Como começar um projeto em Python?"
  - "Diferença entre resistor e capacitor?"
  - "Quais APIs são populares para web?"
  - "Como funciona o ESP32?"

### 6. Acompanhando o Progresso
- O Dashboard mostra um resumo geral
- A seção "Progresso" tem estatísticas detalhadas
- Acompanhe suas horas de estudo por matéria
- Veja sua evolução ao longo do tempo

## 🧠 Algoritmo de Repetição Espaçada

O StudyBoost implementa um algoritmo inteligente para otimizar suas revisões:

- **Cards novos**: Primeira revisão em 1 dia
- **Cards fáceis**: Intervalo dobra a cada revisão (máximo 30 dias)
- **Cards médios**: Intervalo baseado no número de revisões
- **Cards difíceis**: Revisão no dia seguinte

Isso garante que você revise mais frequentemente o que tem dificuldade e menos o que já domina.

## 🎨 Personalização

### Cores das Matérias
- Cada matéria pode ter uma cor personalizada
- Facilita a identificação visual
- Cores são usadas em gráficos e cards

### Tempos do Pomodoro
- Configure tempos de foco (padrão: 25 min)
- Configure tempos de pausa (padrão: 5 min)
- Adapte às suas necessidades de concentração

## 📊 Dados e Estatísticas

O aplicativo coleta e apresenta:
- Total de horas estudadas
- Distribuição de tempo por matéria
- Número de sessões de estudo
- Cards pendentes para revisão
- Histórico de sessões
- Média de tempo por sessão

## 🔧 Desenvolvimento e Extensões

### Possíveis Melhorias Futuras
- [ ] Mapa mental interativo de conceitos
- [ ] Gerador automático de questões
- [ ] Integração com calendário
- [ ] Modo escuro
- [ ] Exportação de dados
- [ ] Sincronização em nuvem
- [ ] Aplicativo mobile
- [ ] Gamificação com pontos e conquistas

### Contribuindo
Este é um projeto pessoal, mas você pode:
1. Fazer fork do projeto
2. Implementar melhorias
3. Adaptar para suas necessidades específicas
4. Compartilhar ideias de funcionalidades

## 🐛 Solução de Problemas

### Backend não inicia
- Verifique se Python 3.8+ está instalado
- Instale as dependências: `pip3 install -r backend/requirements.txt`
- Verifique se a porta 5000 está livre

### Frontend não carrega dados
- Verifique se o backend está rodando em localhost:5000
- Abra o console do navegador para ver erros
- Verifique se há bloqueios de CORS

### Banco de dados corrompido
- Delete o arquivo `database/study_app.db`
- Reinicie o aplicativo (será criado automaticamente)
- Execute `python3 setup_sample_data.py` para dados de exemplo

## 📝 Licença

Este projeto é de uso pessoal e educacional. Sinta-se livre para usar, modificar e adaptar conforme suas necessidades de estudo.

## 🎓 Sobre o Projeto

Desenvolvido especificamente para estudantes de Engenharia de Computação que querem:
- Melhorar a absorção de conhecimento
- Aumentar a produtividade nos estudos
- Ter controle sobre o progresso acadêmico
- Aplicar técnicas científicas de aprendizado (repetição espaçada, Pomodoro)

**Objetivo**: Ser uma ferramenta de apoio que te ajuda a se tornar um(a) desenvolvedor(a) e engenheiro(a) melhor, sem fazer o trabalho por você, mas fornecendo o suporte necessário para otimizar seus estudos.

---

**Bons estudos! 🚀📚**
