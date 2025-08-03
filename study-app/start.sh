#!/bin/bash

echo "🚀 Iniciando StudyBoost..."

# Verifica se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 não encontrado. Por favor, instale o Python3."
    exit 1
fi

# Verifica se pip está instalado
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 não encontrado. Por favor, instale o pip3."
    exit 1
fi

# Vai para o diretório do projeto
cd "$(dirname "$0")"

# Cria diretório do banco de dados
mkdir -p database

# Instala dependências do backend
echo "📦 Instalando dependências do backend..."
cd backend
if ! pip3 install -r requirements.txt; then
    echo "❌ Erro ao instalar dependências. Verifique sua conexão com a internet."
    exit 1
fi

# Verifica se a porta 5000 está livre
if lsof -Pi :5000 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "⚠️  A porta 5000 já está em uso. Tentando parar processos existentes..."
    pkill -f "python3 app.py" 2>/dev/null || true
    sleep 2
fi

# Inicia o servidor backend
echo "🔧 Iniciando servidor backend..."
python3 app.py &
BACKEND_PID=$!

# Função para limpar processos ao sair
cleanup() {
    echo ""
    echo "🛑 Parando servidor..."
    kill $BACKEND_PID 2>/dev/null || true
    exit 0
}

# Configura trap para cleanup
trap cleanup INT TERM

# Aguarda o backend iniciar
echo "⏳ Aguardando backend inicializar..."
sleep 3

# Testa se o backend está respondendo
echo "🧪 Testando conexão com o backend..."
if curl -s http://127.0.0.1:5000/api/subjects > /dev/null 2>&1; then
    echo "✅ Backend funcionando corretamente!"
else
    echo "❌ Backend não está respondendo. Verifique os logs acima."
    kill $BACKEND_PID 2>/dev/null || true
    exit 1
fi

# Abre o frontend no navegador padrão
echo "🌐 Abrindo frontend no navegador..."
FRONTEND_PATH="$(pwd)/../frontend/index.html"

if command -v xdg-open &> /dev/null; then
    xdg-open "file://$FRONTEND_PATH" 2>/dev/null &
elif command -v open &> /dev/null; then
    open "file://$FRONTEND_PATH" 2>/dev/null &
elif command -v firefox &> /dev/null; then
    firefox "file://$FRONTEND_PATH" 2>/dev/null &
elif command -v google-chrome &> /dev/null; then
    google-chrome "file://$FRONTEND_PATH" 2>/dev/null &
else
    echo "📂 Não foi possível abrir automaticamente. Abra manualmente:"
    echo "   file://$FRONTEND_PATH"
fi

echo ""
echo "✅ StudyBoost iniciado com sucesso!"
echo "📍 Backend: http://127.0.0.1:5000"
echo "📍 Frontend: file://$FRONTEND_PATH"
echo ""
echo "💡 Dicas:"
echo "   • Use Ctrl+C para parar o servidor"
echo "   • Se houver problemas, execute: python3 test_api.py"
echo "   • Para recriar dados de exemplo: python3 setup_sample_data.py"
echo ""
echo "🎓 Bons estudos!"
echo ""

# Aguarda sinal de interrupção
wait $BACKEND_PID
