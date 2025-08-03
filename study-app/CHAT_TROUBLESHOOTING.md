# 🔧 Solução de Problemas - Chat IA

## 🚨 Problema: Chat não responde

### 📋 **Checklist de Diagnóstico**

#### 1️⃣ **Verificar Backend**
```bash
# Teste se o backend está rodando
curl http://127.0.0.1:5000/api/subjects

# Se não funcionar, inicie o backend
cd /home/carolfuentes/study-app
./start.sh
```

#### 2️⃣ **Teste Isolado do Chat**
```bash
# Execute o teste específico do chat
cd /home/carolfuentes/study-app
./test-chat.sh
```

#### 3️⃣ **Verificar Console do Navegador**
1. Abra o StudyBoost no navegador
2. Pressione **F12** para abrir ferramentas de desenvolvedor
3. Vá na aba **Console**
4. Tente enviar uma mensagem no chat
5. Verifique se aparecem erros em vermelho

#### 4️⃣ **Verificar Aba Network**
1. Com F12 aberto, vá na aba **Network/Rede**
2. Tente enviar uma mensagem
3. Procure por uma requisição para `/ai-assistant`
4. Clique nela e veja o status e resposta

### 🔍 **Possíveis Causas e Soluções**

#### **❌ Backend não está rodando**
**Sintomas:** Erro de conexão, "Failed to fetch"
**Solução:**
```bash
cd /home/carolfuentes/study-app/backend
python3 app.py
```

#### **❌ Porta 5000 ocupada**
**Sintomas:** Backend não inicia, erro de porta
**Solução:**
```bash
# Mata processos na porta 5000
pkill -f "python3 app.py"
# Ou reinicie o sistema
```

#### **❌ Erro de CORS**
**Sintomas:** Erro de CORS no console
**Solução:** Já está configurado, mas verifique se Flask-CORS está instalado:
```bash
pip3 install Flask-CORS
```

#### **❌ JavaScript com erro**
**Sintomas:** Erro no console do navegador
**Solução:** Recarregue a página (Ctrl+F5)

#### **❌ URL da API incorreta**
**Sintomas:** 404 Not Found
**Solução:** Verifique se está usando `127.0.0.1` em vez de `localhost`

### 🧪 **Testes de Diagnóstico**

#### **Teste 1: Backend Funcionando**
```bash
cd /home/carolfuentes/study-app
python3 debug_ai.py
```

#### **Teste 2: Chat Isolado**
```bash
./test-chat.sh
```

#### **Teste 3: API Manual**
```bash
curl -X POST http://127.0.0.1:5000/api/ai-assistant \
  -H "Content-Type: application/json" \
  -d '{"message": "olá"}'
```

### 📱 **Problemas Específicos**

#### **Chat carrega mas não responde**
1. Verifique console do navegador (F12)
2. Teste com mensagem simples: "olá"
3. Verifique se backend está processando (logs no terminal)

#### **Resposta demora muito**
1. Teste com pergunta mais simples
2. Verifique se não há loop infinito no código
3. Reinicie o backend

#### **Formatação da resposta estranha**
1. Problema na função `formatMessage`
2. Recarregue a página
3. Teste com pergunta simples

#### **Botões rápidos não funcionam**
1. Erro na função `sendQuickQuestion`
2. Verifique console do navegador
3. Teste digitando a pergunta manualmente

### 🔧 **Comandos de Emergência**

#### **Reset Completo**
```bash
cd /home/carolfuentes/study-app

# Para todos os processos
pkill -f "python3 app.py"

# Reinstala dependências
cd backend
pip3 install -r requirements.txt

# Reinicia tudo
cd ..
./start.sh
```

#### **Recriar Dados**
```bash
python3 setup_sample_data.py
```

#### **Teste Completo**
```bash
python3 test_crud.py
python3 test_ai_assistant.py
```

### 📊 **Logs Úteis**

#### **Backend Logs**
- Aparecem no terminal onde você executou `./start.sh`
- Procure por linhas com `/ai-assistant`
- Erros aparecem em vermelho

#### **Frontend Logs**
- Console do navegador (F12 → Console)
- Procure por erros em vermelho
- Mensagens de debug começam com "Enviando mensagem..."

### 🆘 **Se Nada Funcionar**

1. **Reinicie o sistema** (pode ser problema de porta/processo)
2. **Use a página de teste**: `test-chat.html`
3. **Verifique se Python/pip estão atualizados**
4. **Teste em navegador diferente**
5. **Desative extensões do navegador** (podem bloquear requests)

### ✅ **Verificação Final**

Quando tudo estiver funcionando, você deve ver:
- ✅ Backend iniciando sem erros
- ✅ Página carregando sem erros no console
- ✅ Mensagem de boas-vindas do assistente
- ✅ Resposta para pergunta simples como "olá"
- ✅ Botões rápidos funcionando

---

## 🎯 **Teste Rápido de 30 Segundos**

```bash
# 1. Inicie o app
./start.sh

# 2. Vá para "Braço Direito da Carol"

# 3. Digite "olá" e pressione Enter

# 4. Deve aparecer resposta em ~2 segundos
```

Se isso funcionar, o chat está OK! 🎉
