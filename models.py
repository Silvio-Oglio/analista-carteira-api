from datetime import datetime, date
from database import db


class Ativo(db.Model):
__tablename__ = 'ativos'
id = db.Column(db.Integer, primary_key=True)
ticker = db.Column(db.String(20), unique=True, nullable=False)
preco_base = db.Column(db.Float, nullable=False) # preço de referência para DY
criado_em = db.Column(db.DateTime, default=datetime.utcnow)


dividendos = db.relationship('Dividendo', backref='ativo', cascade='all,delete-orphan')


def as_dict(self):
return {
'id': self.id,
'ticker': self.ticker,
'preco_base': self.preco_base,
'criado_em': self.criado_em.isoformat()
}


class Dividendo(db.Model):
__tablename__ = 'dividendos'
id = db.Column(db.Integer, primary_key=True)
ativo_id = db.Column(db.Integer, db.ForeignKey('ativos.id'), nullable=False)
data = db.Column(db.Date, nullable=False)
valor = db.Column(db.Float, nullable=False) # valor por cota/ação naquele pagamento


def as_dict(self):
return {
'id': self.id,
'ativo_id': self.ativo_id,
'data': self.data.isoformat(),
'valor': self.valor
}