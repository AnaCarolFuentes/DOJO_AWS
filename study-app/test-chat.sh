#!/bin/bash

echo "🧪 Iniciando teste isolado do chat IA..."

# Vai para o diretório do projeto
cd "$(dirname "$0")"

# Inicia o backend
echo "🔧 Iniciando backend..."
cd backend
python3 app.py &
BACKEND_PID=$!

# Função para limpar processos ao sair
cleanup() {
    echo ""
    echo "🛑 Parando backend..."
    kill $BACKEND_PID 2>/dev/null || true
    exit 0
}

# Configura trap para cleanup
trap cleanup INT TERM

# Aguarda o backend iniciar
echo "⏳ Aguardando backend inicializar..."
sleep 3

# Abre a página de teste
echo "🌐 Abrindo página de teste do chat..."
CHAT_TEST_PATH="$(pwd)/../frontend/test-chat.html"

if command -v xdg-open &> /dev/null; then
    xdg-open "file://$CHAT_TEST_PATH" 2>/dev/null &
elif command -v open &> /dev/null; then
    open "file://$CHAT_TEST_PATH" 2>/dev/null &
elif command -v firefox &> /dev/null; then
    firefox "file://$CHAT_TEST_PATH" 2>/dev/null &
else
    echo "📂 Abra manualmente: file://$CHAT_TEST_PATH"
fi

echo ""
echo "✅ Teste do chat iniciado!"
echo "📍 Backend: http://127.0.0.1:5000"
echo "📍 Página de teste: file://$CHAT_TEST_PATH"
echo ""
echo "🧪 Na página de teste:"
echo "   • Use os botões de teste rápido"
echo "   • Verifique o Debug Log para ver o que está acontecendo"
echo "   • Teste diferentes tipos de pergunta"
echo ""
echo "💡 Use Ctrl+C para parar o servidor"
echo ""

# Aguarda sinal de interrupção
wait $BACKEND_PID
