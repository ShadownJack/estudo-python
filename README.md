# Salesforce Lightning QA Lab (Python + Pytest + Playwright + POM)

Laboratório prático local simulando **Salesforce Lightning (LWC)** — com **Shadow DOM**, **IDs dinâmicos**, **Picklist `<lightning-combobox>`**, **Tabela de Opportunities** e **Toasts assíncronos**.

## Como rodar na sua máquina local (Bash)

```bash
# 1. Criar e ativar o ambiente virtual (.venv)
python3 -m venv .venv
source .venv/bin/activate

# 2. Instalar dependências e o navegador Chromium do Playwright
pip install -r requirements.txt
playwright install chromium

# 3. Garantir que o arquivo .env existe
cp -n .env.example .env  # (edite para SF_USERNAME=qa.automator@empresa.sandbox e SF_PASSWORD=Lightning#2026)

# 4. Rodar os testes de referência (devem passar 100% verdes!)
pytest -m smoke

# 5. Praticar os 4 desafios um por um
pytest tests/test_challenges.py -k challenge_1
pytest tests/test_challenges.py -k challenge_2
pytest tests/test_challenges.py -k challenge_3
pytest tests/test_challenges.py -k challenge_4

# Dica de ouro: ver o navegador abrindo em câmera lenta!
pytest -m smoke --headed --slowmo 500
```
