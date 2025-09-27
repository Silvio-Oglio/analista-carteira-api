from flask import Flask, request, jsonify
from flask_cors import CORS
from flasgger import Swagger
from flask_sqlalchemy import SQLAlchemy
from datetime import date, timedelta

## App + Config
app = Flask(__name__)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///carteira.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SWAGGER"] = {"title": "API Analista de Carteira", "uiversion": 3}
Swagger(app)

db = SQLAlchemy(app)

## Models
class Ativo(db.Model):
    __tablename__ = "ativos"
    id = db.Column(db.Integer, primary_key=True)
    ticker = db.Column(db.String(20), unique=True, nullable=False)
    preco_base = db.Column(db.Float, nullable=False)

    def as_dict(self):
        return {"id": self.id, "ticker": self.ticker, "preco_base": self.preco_base}


class Dividendo(db.Model):
    __tablename__ = "dividendos"
    id = db.Column(db.Integer, primary_key=True)
    ativo_id = db.Column(db.Integer, db.ForeignKey("ativos.id"), nullable=False)
    data = db.Column(db.Date, nullable=False)
    valor = db.Column(db.Float, nullable=False)

    def as_dict(self):
        return {
            "id": self.id,
            "ativo_id": self.ativo_id,
            "data": self.data.isoformat(),
            "valor": self.valor,
        }


with app.app_context():
    db.create_all()

## Rotas
@app.get("/")
def status():
    """Status da API
    ---
    responses:
      200:
        description: OK
    """
    return jsonify({"status": "ok"})

# --- ATIVOS ---
@app.post("/ativos")
def criar_ativo():
    """Cadastrar ativo
    ---
    tags: [Ativos]
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required: [ticker, preco_base]
            properties:
              ticker: {type: string, example: "TAEE11"}
              preco_base: {type: number, example: 38.5}
    responses:
      201: {description: Criado}
      400: {description: Dados inválidos}
      409: {description: Ticker já cadastrado}
    """
    data = request.get_json(silent=True) or {}
    ticker = (data.get("ticker") or "").strip().upper()
    preco = data.get("preco_base")
    if not ticker or preco is None:
        return jsonify({"message": "ticker e preco_base são obrigatórios"}), 400
    if Ativo.query.filter_by(ticker=ticker).first():
        return jsonify({"message": "Ticker já cadastrado"}), 409
    a = Ativo(ticker=ticker, preco_base=float(preco))
    db.session.add(a)
    db.session.commit()
    return jsonify(a.as_dict()), 201


@app.get("/carteira")
def listar_ativos():
    """Listar carteira (ativos)
    ---
    tags: [Ativos]
    responses:
      200: {description: Ok}
    """
    ativos = Ativo.query.order_by(Ativo.id.desc()).all()
    return jsonify([a.as_dict() for a in ativos])


@app.get("/ativos/<int:ativo_id>")
def buscar_ativo(ativo_id):
    """Buscar ativo por ID
    ---
    tags: [Ativos]
    parameters:
      - in: path
        name: ativo_id
        schema: {type: integer}
        required: true
    responses:
      200: {description: Ok}
      404: {description: Não encontrado}
    """
    a = Ativo.query.get(ativo_id)
    if not a:
        return jsonify({"message": "Ativo não encontrado"}), 404
    return jsonify(a.as_dict())


@app.put("/ativos/<int:ativo_id>")
def atualizar_ativo(ativo_id):
    """Atualizar ativo
    ---
    tags: [Ativos]
    parameters:
      - in: path
        name: ativo_id
        schema: {type: integer}
        required: true
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              ticker: {type: string, example: "TAEE11"}
              preco_base: {type: number, example: 40.0}
    responses:
      200: {description: Atualizado}
      404: {description: Não encontrado}
      409: {description: Ticker já cadastrado}
    """
    a = Ativo.query.get(ativo_id)
    if not a:
        return jsonify({"message": "Ativo não encontrado"}), 404

    body = request.get_json(silent=True) or {}
    novo_ticker = (body.get("ticker") or a.ticker).strip().upper()
    if novo_ticker != a.ticker and Ativo.query.filter_by(ticker=novo_ticker).first():
        return jsonify({"message": "Ticker já cadastrado"}), 409
    a.ticker = novo_ticker
    if "preco_base" in body:
        a.preco_base = float(body["preco_base"])
    db.session.commit()
    return jsonify(a.as_dict())


@app.delete("/ativos/<int:ativo_id>")
def deletar_ativo(ativo_id):
    """Deletar ativo
    ---
    tags: [Ativos]
    parameters:
      - in: path
        name: ativo_id
        schema: {type: integer}
        required: true
    responses:
      204: {description: Deletado}
      404: {description: Não encontrado}
    """
    a = Ativo.query.get(ativo_id)
    if not a:
        return jsonify({"message": "Ativo não encontrado"}), 404
    db.session.delete(a)
    db.session.commit()
    return ("", 204)

# --- DIVIDENDOS ---
@app.post("/dividendos")
def criar_dividendo():
    """Lançar dividendo
    ---
    tags: [Dividendos]
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required: [ativo_id, data, valor]
            properties:
              ativo_id: {type: integer, example: 1}
              data: {type: string, format: date, example: "2025-03-10"}
              valor: {type: number, example: 0.70}
    responses:
      201: {description: Criado}
      400: {description: Erro de validação}
      404: {description: Ativo não encontrado}
    """
    payload = request.get_json(silent=True) or {}
    ativo_id = payload.get("ativo_id")
    data_pag = payload.get("data")
    valor = payload.get("valor")

    if not ativo_id or not data_pag or valor is None:
        return jsonify({"message": "ativo_id, data e valor são obrigatórios"}), 400

    a = Ativo.query.get(ativo_id)
    if not a:
        return jsonify({"message": "Ativo não encontrado"}), 404

    try:
        d = Dividendo(
            ativo_id=int(ativo_id),
            data=date.fromisoformat(str(data_pag)),  # YYYY-MM-DD
            valor=float(valor),
        )
    except Exception:
        return jsonify({"message": "Data inválida (use YYYY-MM-DD)"}), 400

    db.session.add(d)
    db.session.commit()
    return jsonify(d.as_dict()), 201


@app.get("/dividendos")
def listar_dividendos():
    """Listar dividendos (opcional filtrar por ativo_id)
    ---
    tags: [Dividendos]
    parameters:
      - in: query
        name: ativo_id
        schema: {type: integer}
        required: false
    responses:
      200: {description: Ok}
    """
    ativo_id = request.args.get("ativo_id", type=int)
    q = Dividendo.query
    if ativo_id:
        q = q.filter_by(ativo_id=ativo_id)
    divs = q.order_by(Dividendo.data.desc()).all()
    return jsonify([d.as_dict() for d in divs])


@app.delete("/dividendos/<int:dividendo_id>")
def deletar_dividendo(dividendo_id):
    """Deletar dividendo
    ---
    tags: [Dividendos]
    parameters:
      - in: path
        name: dividendo_id
        schema: {type: integer}
        required: true
    responses:
      204: {description: Deletado}
      404: {description: Não encontrado}
    """
    d = Dividendo.query.get(dividendo_id)
    if not d:
        return jsonify({"message": "Dividendo não encontrado"}), 404
    db.session.delete(d)
    db.session.commit()
    return ("", 204)

# --- ANÁLISE ---
@app.get("/analise")
def analisar():
    """Analisar DY 12m vs taxa de renda fixa (a.a)
    ---
    tags: [Análise]
    parameters:
      - in: query
        name: taxa_rf_anual
        schema: {type: number}
        required: false
        example: 10
    responses:
      200: {description: Ok}
    """
    taxa_rf = float(request.args.get("taxa_rf_anual", 10))
    inicio = date.today() - timedelta(days=365)

    resultados = []
    for a in Ativo.query.all():
        soma_12m = db.session.query(db.func.sum(Dividendo.valor)).filter(
            Dividendo.ativo_id == a.id, Dividendo.data >= inicio
        ).scalar() or 0.0
        dy_12m = (soma_12m / a.preco_base * 100.0) if a.preco_base > 0 else 0.0
        rec = "Manter" if dy_12m >= taxa_rf else "Avaliar venda"
        resultados.append(
            {"ticker": a.ticker, "dy_12m": round(dy_12m, 2), "taxa_rf_anual": taxa_rf, "recomendacao": rec}
        )
    return jsonify(resultados)

## Main
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
