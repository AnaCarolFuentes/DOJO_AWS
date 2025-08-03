// Configuração da API
const API_BASE_URL = 'http://127.0.0.1:5000/api';

// Estado global da aplicação
let currentSection = 'dashboard';
let subjects = [];
let flashcards = [];
let currentFlashcard = null;
let editingSubject = null;
let editingFlashcard = null;
let chatHistory = []; // Renomeado para evitar conflito
let timerInterval = null;
let timerState = {
    minutes: 25,
    seconds: 0,
    isRunning: false,
    isBreak: false,
    currentSubject: null
};

// Inicialização da aplicação
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
});

function initializeApp() {
    loadSubjects();
    loadStats();
    loadFlashcards();
    showSection('dashboard');
}

function setupEventListeners() {
    // Navegação
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const section = this.dataset.section;
            showSection(section);
        });
    });

    // Formulários
    document.getElementById('add-subject-form').addEventListener('submit', handleAddSubject);
    document.getElementById('add-flashcard-form').addEventListener('submit', handleAddFlashcard);

    // Filtro de matérias nos flashcards
    document.getElementById('subject-filter').addEventListener('change', filterFlashcards);
}

// Navegação entre seções
function showSection(sectionName) {
    // Remove active de todas as seções
    document.querySelectorAll('.content-section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Remove active de todos os links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });

    // Ativa a seção atual
    document.getElementById(sectionName).classList.add('active');
    document.querySelector(`[data-section="${sectionName}"]`).classList.add('active');
    
    currentSection = sectionName;

    // Carrega dados específicos da seção
    switch(sectionName) {
        case 'dashboard':
            loadStats();
            loadRecentSessions();
            break;
        case 'subjects':
            loadSubjects();
            break;
        case 'flashcards':
            loadFlashcards();
            break;
        case 'progress':
            loadProgressData();
            break;
        case 'ai-assistant':
            initializeChat();
            break;
    }
}

// Funções da API
async function apiCall(endpoint, method = 'GET', data = null, showErrorNotification = true) {
    try {
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json',
            }
        };

        if (data) {
            options.body = JSON.stringify(data);
        }

        const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        if (showErrorNotification) {
            showNotification('Erro na comunicação com o servidor', 'error');
        }
        throw error; // Re-throw para que a função chamadora possa tratar
    }
}

// Gerenciamento de matérias
async function loadSubjects() {
    const data = await apiCall('/subjects');
    if (data) {
        subjects = data;
        renderSubjects();
        updateSubjectSelects();
    }
}

function renderSubjects() {
    const grid = document.getElementById('subjects-grid');
    grid.innerHTML = '';

    subjects.forEach(subject => {
        // Calcula estatísticas da matéria
        const subjectFlashcards = flashcards.filter(card => card.subject_id === subject.id);
        const flashcardCount = subjectFlashcards.length;
        
        const card = document.createElement('div');
        card.className = 'subject-card';
        card.style.borderLeftColor = subject.color;
        
        card.innerHTML = `
            <h3>${subject.name}</h3>
            <div class="subject-stats">
                <span>${flashcardCount} flashcards</span>
                <span>0h estudadas</span>
            </div>
            <div class="subject-actions">
                <button onclick="editSubject(${subject.id})" class="btn-secondary">
                    <i class="fas fa-edit"></i> Editar
                </button>
                <button onclick="deleteSubject(${subject.id})" class="btn-danger">
                    <i class="fas fa-trash"></i> Excluir
                </button>
            </div>
        `;
        
        grid.appendChild(card);
    });
}

function updateSubjectSelects() {
    const selects = [
        document.getElementById('subject-filter'),
        document.getElementById('flashcard-subject'),
        document.getElementById('pomodoro-subject')
    ];

    selects.forEach(select => {
        // Mantém a primeira opção
        const firstOption = select.firstElementChild;
        select.innerHTML = '';
        select.appendChild(firstOption);

        subjects.forEach(subject => {
            const option = document.createElement('option');
            option.value = subject.id;
            option.textContent = subject.name;
            select.appendChild(option);
        });
    });
}

async function handleAddSubject(e) {
    e.preventDefault();
    
    const name = document.getElementById('subject-name').value;
    const color = document.getElementById('subject-color').value;

    if (editingSubject) {
        // Modo edição
        const result = await apiCall(`/subjects/${editingSubject.id}`, 'PUT', { name, color });
        
        if (result) {
            showNotification('Matéria atualizada com sucesso!', 'success');
            editingSubject = null;
            closeModal('add-subject-modal');
            document.getElementById('add-subject-form').reset();
            loadSubjects();
        }
    } else {
        // Modo criação
        const result = await apiCall('/subjects', 'POST', { name, color });
        
        if (result) {
            showNotification('Matéria criada com sucesso!', 'success');
            closeModal('add-subject-modal');
            document.getElementById('add-subject-form').reset();
            loadSubjects();
        }
    }
}

function editSubject(subjectId) {
    const subject = subjects.find(s => s.id === subjectId);
    if (!subject) return;

    editingSubject = subject;
    
    // Preenche o formulário com os dados atuais
    document.getElementById('subject-name').value = subject.name;
    document.getElementById('subject-color').value = subject.color;
    
    // Muda o título do modal
    document.querySelector('#add-subject-modal h2').textContent = 'Editar Matéria';
    document.querySelector('#add-subject-form button[type="submit"]').textContent = 'Atualizar Matéria';
    
    showAddSubjectModal();
}

async function deleteSubject(subjectId) {
    const subject = subjects.find(s => s.id === subjectId);
    if (!subject) return;

    const confirmed = await showConfirmDialog(
        'Excluir Matéria',
        `Tem certeza que deseja excluir a matéria "${subject.name}"?`,
        'Esta ação não pode ser desfeita e todos os flashcards e sessões associadas também serão perdidos.'
    );

    if (!confirmed) return;

    const result = await apiCall(`/subjects/${subjectId}`, 'DELETE');
    
    if (result) {
        if (result.error) {
            showNotification(result.error, 'error');
            if (result.suggestion) {
                setTimeout(() => {
                    showNotification(result.suggestion, 'info');
                }, 3000);
            }
        } else {
            showNotification('Matéria excluída com sucesso!', 'success');
            loadSubjects();
        }
    }
}

// Gerenciamento de flashcards
async function loadFlashcards() {
    const subjectId = document.getElementById('subject-filter').value;
    const endpoint = subjectId ? `/flashcards?subject_id=${subjectId}` : '/flashcards';
    
    const data = await apiCall(endpoint);
    if (data) {
        flashcards = data;
        renderFlashcards();
    }
}

function renderFlashcards() {
    const container = document.getElementById('flashcards-list');
    container.innerHTML = '';

    if (flashcards.length === 0) {
        container.innerHTML = '<p>Nenhum flashcard encontrado. Crie seu primeiro flashcard!</p>';
        return;
    }

    flashcards.forEach(card => {
        const cardElement = document.createElement('div');
        cardElement.className = 'flashcard-item';
        
        const dueDate = new Date(card.next_review);
        const isDue = dueDate <= new Date();
        
        cardElement.innerHTML = `
            <div class="flashcard-preview ${isDue ? 'due' : ''}">
                <div class="flashcard-subject">${card.subject_name}</div>
                <div class="flashcard-question-preview">${card.question.substring(0, 100)}...</div>
                <div class="flashcard-meta">
                    <span>Revisões: ${card.review_count}</span>
                    <span>Próxima: ${formatDate(dueDate)}</span>
                </div>
                <div class="flashcard-actions">
                    <button onclick="startReview(${card.id})" class="btn-primary">
                        ${isDue ? 'Revisar Agora' : 'Visualizar'}
                    </button>
                    <button onclick="editFlashcard(${card.id})" class="btn-secondary">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button onclick="deleteFlashcard(${card.id})" class="btn-danger">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `;
        
        container.appendChild(cardElement);
    });
}

async function handleAddFlashcard(e) {
    e.preventDefault();
    
    const subjectId = document.getElementById('flashcard-subject').value;
    const question = document.getElementById('flashcard-question').value;
    const answer = document.getElementById('flashcard-answer').value;

    if (!subjectId) {
        showNotification('Selecione uma matéria', 'error');
        return;
    }

    if (editingFlashcard) {
        // Modo edição
        const result = await apiCall(`/flashcards/${editingFlashcard.id}`, 'PUT', {
            subject_id: parseInt(subjectId),
            question,
            answer
        });
        
        if (result) {
            showNotification('Flashcard atualizado com sucesso!', 'success');
            editingFlashcard = null;
            closeModal('add-flashcard-modal');
            document.getElementById('add-flashcard-form').reset();
            loadFlashcards();
        }
    } else {
        // Modo criação
        const result = await apiCall('/flashcards', 'POST', {
            subject_id: parseInt(subjectId),
            question,
            answer
        });
        
        if (result) {
            showNotification('Flashcard criado com sucesso!', 'success');
            closeModal('add-flashcard-modal');
            document.getElementById('add-flashcard-form').reset();
            loadFlashcards();
        }
    }
}

function editFlashcard(cardId) {
    const card = flashcards.find(c => c.id === cardId);
    if (!card) return;

    editingFlashcard = card;
    
    // Preenche o formulário com os dados atuais
    document.getElementById('flashcard-subject').value = card.subject_id;
    document.getElementById('flashcard-question').value = card.question;
    document.getElementById('flashcard-answer').value = card.answer;
    
    // Muda o título do modal
    document.querySelector('#add-flashcard-modal h2').textContent = 'Editar Flashcard';
    document.querySelector('#add-flashcard-form button[type="submit"]').textContent = 'Atualizar Flashcard';
    
    showAddFlashcardModal();
}

async function deleteFlashcard(cardId) {
    const card = flashcards.find(c => c.id === cardId);
    if (!card) return;

    const confirmed = await showConfirmDialog(
        'Excluir Flashcard',
        'Tem certeza que deseja excluir este flashcard?',
        `Pergunta: ${card.question.substring(0, 100)}${card.question.length > 100 ? '...' : ''}`
    );

    if (!confirmed) return;

    const result = await apiCall(`/flashcards/${cardId}`, 'DELETE');
    
    if (result) {
        showNotification('Flashcard excluído com sucesso!', 'success');
        loadFlashcards();
        loadStats(); // Atualiza estatísticas
    }
}

function startReview(cardId) {
    currentFlashcard = flashcards.find(card => card.id === cardId);
    if (!currentFlashcard) return;

    document.getElementById('flashcard-question').textContent = currentFlashcard.question;
    document.getElementById('flashcard-answer').textContent = currentFlashcard.answer;
    document.getElementById('flashcard-answer').style.display = 'none';
    document.getElementById('show-answer-btn').style.display = 'block';
    document.getElementById('difficulty-buttons').style.display = 'none';
    document.getElementById('flashcard-review').style.display = 'block';
    document.getElementById('flashcards-list').style.display = 'none';
}

function showAnswer() {
    document.getElementById('flashcard-answer').style.display = 'block';
    document.getElementById('show-answer-btn').style.display = 'none';
    document.getElementById('difficulty-buttons').style.display = 'block';
}

async function reviewCard(difficulty) {
    if (!currentFlashcard) return;

    const result = await apiCall(`/flashcards/${currentFlashcard.id}/review`, 'POST', {
        difficulty
    });

    if (result) {
        showNotification('Revisão registrada!', 'success');
        document.getElementById('flashcard-review').style.display = 'none';
        document.getElementById('flashcards-list').style.display = 'block';
        loadFlashcards();
        loadStats();
    }
}

function filterFlashcards() {
    loadFlashcards();
}

// Timer Pomodoro
function startTimer() {
    if (timerState.isRunning) return;

    const subjectSelect = document.getElementById('pomodoro-subject');
    if (!subjectSelect.value) {
        showNotification('Selecione uma matéria para o timer', 'error');
        return;
    }

    timerState.isRunning = true;
    timerState.currentSubject = parseInt(subjectSelect.value);
    
    document.getElementById('start-timer').style.display = 'none';
    document.getElementById('pause-timer').style.display = 'inline-block';

    timerInterval = setInterval(updateTimer, 1000);
}

function pauseTimer() {
    timerState.isRunning = false;
    clearInterval(timerInterval);
    
    document.getElementById('start-timer').style.display = 'inline-block';
    document.getElementById('pause-timer').style.display = 'none';
}

function resetTimer() {
    timerState.isRunning = false;
    timerState.isBreak = false;
    timerState.minutes = parseInt(document.getElementById('focus-time').value);
    timerState.seconds = 0;
    
    clearInterval(timerInterval);
    updateTimerDisplay();
    
    document.getElementById('start-timer').style.display = 'inline-block';
    document.getElementById('pause-timer').style.display = 'none';
    document.getElementById('timer-label').textContent = 'Foco';
}

function updateTimer() {
    if (timerState.seconds === 0) {
        if (timerState.minutes === 0) {
            // Timer acabou
            timerFinished();
            return;
        }
        timerState.minutes--;
        timerState.seconds = 59;
    } else {
        timerState.seconds--;
    }
    
    updateTimerDisplay();
}

function updateTimerDisplay() {
    const display = document.getElementById('timer-display');
    const minutes = timerState.minutes.toString().padStart(2, '0');
    const seconds = timerState.seconds.toString().padStart(2, '0');
    display.textContent = `${minutes}:${seconds}`;
}

async function timerFinished() {
    clearInterval(timerInterval);
    timerState.isRunning = false;

    if (!timerState.isBreak) {
        // Sessão de foco terminou
        const focusTime = parseInt(document.getElementById('focus-time').value);
        
        // Registra a sessão de estudo
        await apiCall('/study-sessions', 'POST', {
            subject_id: timerState.currentSubject,
            duration: focusTime,
            session_type: 'pomodoro',
            notes: 'Sessão Pomodoro'
        });

        // Inicia pausa
        timerState.isBreak = true;
        timerState.minutes = parseInt(document.getElementById('break-time').value);
        timerState.seconds = 0;
        document.getElementById('timer-label').textContent = 'Pausa';
        
        showNotification('Sessão de foco concluída! Hora da pausa.', 'success');
        
        // Auto-inicia a pausa
        timerState.isRunning = true;
        timerInterval = setInterval(updateTimer, 1000);
    } else {
        // Pausa terminou
        timerState.isBreak = false;
        timerState.minutes = parseInt(document.getElementById('focus-time').value);
        timerState.seconds = 0;
        document.getElementById('timer-label').textContent = 'Foco';
        
        showNotification('Pausa concluída! Pronto para nova sessão de foco.', 'info');
        
        document.getElementById('start-timer').style.display = 'inline-block';
        document.getElementById('pause-timer').style.display = 'none';
    }
    
    updateTimerDisplay();
    loadStats();
}

// Estatísticas e Dashboard
async function loadStats() {
    const data = await apiCall('/stats');
    if (data) {
        document.getElementById('total-hours').textContent = `${data.total_hours}h`;
        document.getElementById('cards-due').textContent = data.cards_due_today;
        
        // Simula streak (seria calculado no backend em uma versão completa)
        document.getElementById('streak').textContent = '3';
    }
}

async function loadRecentSessions() {
    const data = await apiCall('/study-sessions');
    if (data) {
        const container = document.getElementById('recent-sessions-list');
        container.innerHTML = '';

        const recentSessions = data.slice(0, 5);
        
        if (recentSessions.length === 0) {
            container.innerHTML = '<p>Nenhuma sessão de estudo registrada ainda.</p>';
            return;
        }

        recentSessions.forEach(session => {
            const sessionElement = document.createElement('div');
            sessionElement.className = 'session-item';
            sessionElement.innerHTML = `
                <div class="session-info">
                    <strong>${session.subject_name}</strong>
                    <span>${session.duration} min - ${session.session_type}</span>
                    <small>${formatDate(new Date(session.created_at))}</small>
                </div>
            `;
            container.appendChild(sessionElement);
        });
    }
}

async function loadProgressData() {
    const data = await apiCall('/stats');
    if (data) {
        renderSubjectsChart(data.subjects_stats);
        renderDetailedStats(data.subjects_stats);
    }
}

function renderSubjectsChart(subjectsStats) {
    const container = document.getElementById('subjects-chart');
    container.innerHTML = '';

    if (subjectsStats.length === 0) {
        container.innerHTML = '<p>Nenhum dado de progresso disponível ainda.</p>';
        return;
    }

    subjectsStats.forEach(stat => {
        const hours = Math.round(stat.total_minutes / 60 * 10) / 10;
        const barElement = document.createElement('div');
        barElement.className = 'chart-bar';
        barElement.innerHTML = `
            <div class="bar-label">${stat.subject}</div>
            <div class="bar-container">
                <div class="bar-fill" style="width: ${Math.min(hours * 10, 100)}%"></div>
                <span class="bar-value">${hours}h</span>
            </div>
        `;
        container.appendChild(barElement);
    });
}

function renderDetailedStats(subjectsStats) {
    const container = document.getElementById('detailed-stats');
    container.innerHTML = '';

    subjectsStats.forEach(stat => {
        const hours = Math.round(stat.total_minutes / 60 * 10) / 10;
        const statElement = document.createElement('div');
        statElement.className = 'stat-detail';
        statElement.innerHTML = `
            <h4>${stat.subject}</h4>
            <p>Sessões: ${stat.sessions}</p>
            <p>Tempo total: ${hours} horas</p>
            <p>Média por sessão: ${stat.sessions > 0 ? Math.round(stat.total_minutes / stat.sessions) : 0} min</p>
        `;
        container.appendChild(statElement);
    });
}

// Ações rápidas do dashboard
function startQuickReview() {
    const dueCards = flashcards.filter(card => new Date(card.next_review) <= new Date());
    if (dueCards.length > 0) {
        showSection('flashcards');
        startReview(dueCards[0].id);
    } else {
        showNotification('Nenhum flashcard para revisar no momento!', 'info');
    }
}

function startPomodoro() {
    showSection('pomodoro');
}

function addQuickFlashcard() {
    showSection('flashcards');
    showAddFlashcardModal();
}

// Modais
function showAddSubjectModal() {
    // Reset do estado de edição se não estiver editando
    if (!editingSubject) {
        document.querySelector('#add-subject-modal h2').textContent = 'Nova Matéria';
        document.querySelector('#add-subject-form button[type="submit"]').textContent = 'Criar Matéria';
        document.getElementById('add-subject-form').reset();
    }
    document.getElementById('add-subject-modal').style.display = 'block';
}

function showAddFlashcardModal() {
    // Reset do estado de edição se não estiver editando
    if (!editingFlashcard) {
        document.querySelector('#add-flashcard-modal h2').textContent = 'Novo Flashcard';
        document.querySelector('#add-flashcard-form button[type="submit"]').textContent = 'Criar Flashcard';
        document.getElementById('add-flashcard-form').reset();
    }
    document.getElementById('add-flashcard-modal').style.display = 'block';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
    
    // Reset dos estados de edição
    if (modalId === 'add-subject-modal') {
        editingSubject = null;
        document.querySelector('#add-subject-modal h2').textContent = 'Nova Matéria';
        document.querySelector('#add-subject-form button[type="submit"]').textContent = 'Criar Matéria';
        document.getElementById('add-subject-form').reset();
    } else if (modalId === 'add-flashcard-modal') {
        editingFlashcard = null;
        document.querySelector('#add-flashcard-modal h2').textContent = 'Novo Flashcard';
        document.querySelector('#add-flashcard-form button[type="submit"]').textContent = 'Criar Flashcard';
        document.getElementById('add-flashcard-form').reset();
    }
}

// Fechar modal clicando fora
window.onclick = function(event) {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
    }
}

// Utilitários
function formatDate(date) {
    return date.toLocaleDateString('pt-BR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function showNotification(message, type = 'info') {
    // Cria elemento de notificação
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    // Adiciona estilos inline (seria melhor no CSS)
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        border-radius: 8px;
        color: white;
        font-weight: 500;
        z-index: 1001;
        animation: slideIn 0.3s ease;
        background: ${type === 'success' ? '#27ae60' : type === 'error' ? '#e74c3c' : '#3498db'};
    `;
    
    document.body.appendChild(notification);
    
    // Remove após 3 segundos
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Adiciona animação CSS para notificações
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    .chart-bar {
        margin-bottom: 15px;
    }
    
    .bar-label {
        font-weight: 500;
        margin-bottom: 5px;
        color: #2c3e50;
    }
    
    .bar-container {
        position: relative;
        background: #e9ecef;
        height: 30px;
        border-radius: 15px;
        overflow: hidden;
    }
    
    .bar-fill {
        height: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        transition: width 0.5s ease;
    }
    
    .bar-value {
        position: absolute;
        right: 10px;
        top: 50%;
        transform: translateY(-50%);
        font-size: 0.9rem;
        color: #2c3e50;
        font-weight: 500;
    }
    
    .stat-detail {
        background: #f8f9fa;
        padding: 15px;
        border-radius: 8px;
        margin-bottom: 15px;
    }
    
    .stat-detail h4 {
        color: #2c3e50;
        margin-bottom: 10px;
    }
    
    .stat-detail p {
        margin: 5px 0;
        color: #7f8c8d;
    }
    
    .flashcard-item {
        margin-bottom: 20px;
    }
    
    .flashcard-preview {
        background: white;
        padding: 20px;
        border-radius: 8px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #e9ecef;
    }
    
    .flashcard-preview.due {
        border-left-color: #e74c3c;
    }
    
    .flashcard-subject {
        font-size: 0.9rem;
        color: #667eea;
        font-weight: 500;
        margin-bottom: 10px;
    }
    
    .flashcard-question-preview {
        font-size: 1.1rem;
        color: #2c3e50;
        margin-bottom: 15px;
    }
    
    .flashcard-meta {
        display: flex;
        justify-content: space-between;
        font-size: 0.9rem;
        color: #7f8c8d;
        margin-bottom: 15px;
    }
    
    .flashcard-actions {
        display: flex;
        gap: 10px;
    }
    
    .btn-secondary {
        background: #6c757d;
        color: white;
        border: none;
        padding: 8px 16px;
        border-radius: 6px;
        cursor: pointer;
        font-size: 0.9rem;
    }
    
    .btn-danger {
        background: #e74c3c;
        color: white;
        border: none;
        padding: 8px 16px;
        border-radius: 6px;
        cursor: pointer;
        font-size: 0.9rem;
    }
    
    .session-item {
        padding: 15px;
        background: #f8f9fa;
        border-radius: 8px;
        margin-bottom: 10px;
    }
    
    .session-info strong {
        color: #2c3e50;
        display: block;
        margin-bottom: 5px;
    }
    
    .session-info span {
        color: #667eea;
        font-size: 0.9rem;
        display: block;
        margin-bottom: 5px;
    }
    
    .session-info small {
        color: #7f8c8d;
        font-size: 0.8rem;
    }
`;
document.head.appendChild(style);

// Função para mostrar modal de confirmação
function showConfirmDialog(title, message, details = '') {
    return new Promise((resolve) => {
        const modal = document.getElementById('confirm-modal');
        const titleElement = document.getElementById('confirm-title');
        const messageElement = document.getElementById('confirm-message');
        const detailsElement = document.getElementById('confirm-details');
        const cancelButton = document.getElementById('confirm-cancel');
        const okButton = document.getElementById('confirm-ok');

        titleElement.textContent = title;
        messageElement.textContent = message;
        
        if (details) {
            detailsElement.textContent = details;
            detailsElement.style.display = 'block';
        } else {
            detailsElement.style.display = 'none';
        }

        modal.style.display = 'block';

        const handleCancel = () => {
            modal.style.display = 'none';
            cancelButton.removeEventListener('click', handleCancel);
            okButton.removeEventListener('click', handleOk);
            resolve(false);
        };

        const handleOk = () => {
            modal.style.display = 'none';
            cancelButton.removeEventListener('click', handleCancel);
            okButton.removeEventListener('click', handleOk);
            resolve(true);
        };

        cancelButton.addEventListener('click', handleCancel);
        okButton.addEventListener('click', handleOk);

        // Fechar com ESC
        const handleKeydown = (e) => {
            if (e.key === 'Escape') {
                document.removeEventListener('keydown', handleKeydown);
                handleCancel();
            }
        };
        document.addEventListener('keydown', handleKeydown);
    });
}

// Funções do Assistente IA
function initializeChat() {
    const chatMessages = document.getElementById('chat-messages');
    
    // Limpa mensagens anteriores se necessário
    if (chatMessages.children.length === 0) {
        addWelcomeMessage();
    }
    
    // Configura eventos do chat
    setupChatEvents();
}

function setupChatEvents() {
    const chatInput = document.getElementById('chat-input');
    const sendButton = document.getElementById('send-message');
    
    // Enter para enviar (Shift+Enter para nova linha)
    chatInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    
    // Auto-resize do textarea
    chatInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = Math.min(this.scrollHeight, 120) + 'px';
    });
}

function addWelcomeMessage() {
    const welcomeMessage = `Olá, Carol! 👋 

Sou seu **Braço Direito** especializado em desenvolvimento e eletrônica. Estou aqui para te ajudar com:

• **Dicas de programação** e boas práticas
• **Orientação sobre tecnologias** e ferramentas
• **Conceitos de eletrônica** e microcontroladores  
• **Como iniciar projetos** quando você não conhece bem a linguagem

**Lembre-se:** Não vou fazer seu código, mas vou te guiar para que você se torne uma desenvolvedora ainda melhor! 💪

O que você gostaria de saber hoje?`;

    addMessage('assistant', welcomeMessage);
}

function addMessage(sender, content, timestamp = null) {
    const chatMessages = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    
    const time = timestamp || new Date().toLocaleTimeString('pt-BR', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    const avatar = sender === 'user' ? '👩‍💻' : '🤖';
    
    messageDiv.innerHTML = `
        <div class="message-avatar">${avatar}</div>
        <div class="message-content">
            ${formatMessage(content)}
            <div class="message-time">${time}</div>
        </div>
    `;
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    // Salva no histórico
    chatHistory.push({
        sender,
        content,
        timestamp: new Date().toISOString()
    });
}

function formatMessage(content) {
    // Converte markdown básico para HTML
    let formatted = content
        // Negrito
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        // Itálico
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        // Código inline
        .replace(/`(.*?)`/g, '<code>$1</code>')
        // Quebras de linha
        .replace(/\n/g, '<br>')
        // Listas com bullet points
        .replace(/^• (.+)$/gm, '<li>$1</li>')
        // Destaque com background
        .replace(/\*\*(.*?)\*\*/g, '<span class="highlight">$1</span>');
    
    // Envolve listas em <ul>
    if (formatted.includes('<li>')) {
        formatted = formatted.replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>');
    }
    
    return formatted;
}

function showTypingIndicator() {
    const chatMessages = document.getElementById('chat-messages');
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message assistant';
    typingDiv.id = 'typing-indicator';
    
    typingDiv.innerHTML = `
        <div class="message-avatar">🤖</div>
        <div class="typing-indicator">
            <span>Pensando</span>
            <div class="typing-dots">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>
    `;
    
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typing-indicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

async function sendMessage() {
    const chatInput = document.getElementById('chat-input');
    const sendButton = document.getElementById('send-message');
    const message = chatInput.value.trim();
    
    if (!message) return;
    
    // Desabilita input durante envio
    chatInput.disabled = true;
    sendButton.disabled = true;
    
    // Adiciona mensagem do usuário
    addMessage('user', message);
    
    // Limpa input
    chatInput.value = '';
    chatInput.style.height = 'auto';
    
    // Mostra indicador de digitação
    showTypingIndicator();
    
    try {
        console.log('Enviando mensagem para IA:', message); // Debug
        
        // Envia para o assistente IA (sem notificação automática de erro)
        const response = await apiCall('/ai-assistant', 'POST', { message }, false);
        
        console.log('Resposta recebida:', response); // Debug
        
        // Remove indicador de digitação
        hideTypingIndicator();
        
        if (response && response.response) {
            // Adiciona resposta do assistente
            addMessage('assistant', response.response);
        } else {
            console.error('Resposta inválida:', response);
            addMessage('assistant', 'Desculpe, tive um problema para processar sua pergunta. Pode tentar novamente?');
        }
        
    } catch (error) {
        console.error('Erro detalhado no chat:', error);
        hideTypingIndicator();
        
        // Mensagem de erro mais específica
        let errorMessage = 'Ops! Tive um problema para responder. ';
        
        if (error.message && error.message.includes('Failed to fetch')) {
            errorMessage += 'Verifique se o backend está rodando e tente novamente.';
        } else if (error.message && error.message.includes('timeout')) {
            errorMessage += 'A resposta demorou muito. Tente uma pergunta mais simples.';
        } else {
            errorMessage += 'Tente recarregar a página ou fazer uma pergunta mais simples.';
        }
        
        addMessage('assistant', errorMessage);
    } finally {
        // Reabilita input
        chatInput.disabled = false;
        sendButton.disabled = false;
        chatInput.focus();
    }
}

function sendQuickQuestion(question) {
    const chatInput = document.getElementById('chat-input');
    chatInput.value = question;
    sendMessage();
}
