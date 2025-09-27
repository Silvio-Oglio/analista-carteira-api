# API — Analista de Carteira (Flask + SQLite + Swagger)


API para cadastrar **ativos**, lançar **dividendos** e **analisar** Dividend Yield (12m) versus uma taxa de **renda fixa** de referência.


## 🧰 Tecnologias
- Flask, Flask-SQLAlchemy, Flask-CORS
- Flasgger (Swagger UI)
- SQLite


## 🚀 Instalação e Execução
```bash
python -m venv .venv
source .venv/bin/activate # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python app.py

pip install -r requirements.txt
python app.py
API: http://localhost:5000

Documentação (Swagger): http://localhost:5000/apidocs

🔗 Rotas Principais
Ativos
POST /ativos → cadastrar ativo
Body JSON: { "ticker": "TAEE11", "preco_base": 38.5 }

GET /carteira → listar ativos

GET /ativos/{id} → buscar ativo por ID

PUT /ativos/{id} → atualizar ativo

DELETE /ativos/{id} → remover ativo

Dividendos
POST /dividendos → lançar dividendo
Body JSON: { "ativo_id": 1, "data": "2025-03-10", "valor": 0.70 }

GET /dividendos?ativo_id=1 → listar dividendos (filtro opcional)

DELETE /dividendos/{id} → excluir dividendo

Análise
GET /analise?taxa_rf_anual=10 → comparar DY 12m vs taxa de renda fixa

🧪 Exemplos Rápidos
Cadastrar ativo
bash
Copiar código
curl -X POST http://localhost:5000/ativos -H "Content-Type: application/json" \
  -d '{"ticker":"TAEE11","preco_base":38.5}'
Lançar dividendo
bash
Copiar código
curl -X POST http://localhost:5000/dividendos -H "Content-Type: application/json" \
  -d '{"ativo_id":1,"data":"2025-03-10","valor":0.70}'
Analisar carteira
bash
Copiar código
curl "http://localhost:5000/analise?taxa_rf_anual=10"