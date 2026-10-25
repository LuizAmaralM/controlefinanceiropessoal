# Assistente Financeiro — primeira versão

Aplicação local em Flask para registrar receitas e despesas e ver o resumo do mês. Esta versão ainda não usa IA e não se conecta a bancos.

## Rodar no Windows (PowerShell)

```powershell
cd "caminho\para\finanças-assistente"
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Abra `http://127.0.0.1:5000` no navegador. O banco SQLite `financas.db` será criado na pasta automaticamente.

## Rodar no macOS ou Linux

```bash
cd "caminho/para/finanças-assistente"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Próximas etapas para virar agente

1. Incluir categorias personalizadas, metas e exportação CSV.
2. Criar funções Python que consultem os totais e movimentações. Essas funções fazem as contas; a IA apenas explica os resultados.
3. Conectar uma API de modelo pelo servidor Flask, mantendo a chave em variável de ambiente e nunca no navegador ou no GitHub.
4. Dar à IA somente ferramentas de consulta. Para registrar, editar ou excluir movimentações, exigir confirmação explícita na interface.
5. Só depois avaliar integração bancária por um provedor apropriado e com consentimento do titular.

Não publique esta versão na internet sem adicionar autenticação, proteção contra requisições indevidas, configuração segura da chave Flask e revisão de privacidade. Por enquanto, ela escuta somente em `127.0.0.1`.
