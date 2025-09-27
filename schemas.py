ativo_req = {
'type': 'object',
'properties': {
'ticker': {'type': 'string', 'example': 'TAEE11'},
'preco_base': {'type': 'number', 'format': 'float', 'example': 38.50}
},
'required': ['ticker', 'preco_base']
}


ativo_res = {
'type': 'object',
'properties': {
'id': {'type': 'integer', 'example': 1},
'ticker': {'type': 'string', 'example': 'TAEE11'},
'preco_base': {'type': 'number', 'format': 'float'},
'criado_em': {'type': 'string', 'format': 'date-time'}
}
}


ativos_res = {'type': 'array', 'items': ativo_res}


dividendo_req = {
'type': 'object',
'properties': {
'ativo_id': {'type': 'integer', 'example': 1},
'data': {'type': 'string', 'format': 'date', 'example': '2025-06-15'},
'valor': {'type': 'number', 'format': 'float', 'example': 0.62}
},
'required': ['ativo_id', 'data', 'valor']
}


dividendo_res = {
'type': 'object',
'properties': {
'id': {'type': 'integer'},
'ativo_id': {'type': 'integer'},
'data': {'type': 'string', 'format': 'date'},
'valor': {'type': 'number', 'format': 'float'}
}
}


dividendos_res = {'type': 'array', 'items': dividendo_res}


analise_item = {
'type': 'object',
'properties': {
'ticker': {'type': 'string'},
'dy_12m': {'type': 'number', 'format': 'float', 'example': 12.3},
'taxa_rf_anual': {'type': 'number', 'format': 'float', 'example': 10.0},
'recomendacao': {'type': 'string', 'example': 'Manter'}
}
}


analise_res = {'type': 'array', 'items': analise_item}


error_schema = {'type': 'object', 'properties': {'message': {'type': 'string'}}}