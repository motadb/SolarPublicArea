# Deployment & Configuração

## Requisitos de Sistema

- Python 3.10+
- pip (package manager)
- Navegador moderno (Chrome, Firefox, Edge, Safari)
- Internet (para carregar tiles do mapa e dados OSM)

---

## Instalação Local

### 1. Clone/Download do projeto
```bash
cd SolarPublicArea
```

### 2. Criar Virtual Environment
```bash
python -m venv venv
source venv/Scripts/activate  # Windows
# ou: source venv/bin/activate # Mac/Linux
```

### 3. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 4. Executar a App
```bash
python backend/app.py
```

A app estará disponível em: **http://localhost:5000**

---

## Configuração de Produção

### Com Gunicorn (recomendado)

1. Instalar Gunicorn:
```bash
pip install gunicorn
```

2. Executar com Gunicorn:
```bash
gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app
```

3. (Opcional) Adicionar Nginx como reverse proxy

### Variáveis de Ambiente

Editar `.env`:
```
FLASK_DEBUG=False
FLASK_ENV=production
```

---

## Deploy em Servidor (Heroku, DigitalOcean, etc)

### Adicionar Procfile (para Heroku)
```
web: gunicorn backend.app:app
```

### Adicionar Runtime
Criar arquivo `runtime.txt`:
```
python-3.11.0
```

### Deploy Heroku
```bash
heroku login
heroku create seu-app-name
git push heroku main
```

---

## Docker (Opcional)

Criar `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "backend.app:app"]
```

Build e run:
```bash
docker build -t solar-app .
docker run -p 5000:5000 solar-app
```

---

## Troubleshooting

### Erro: "ModuleNotFoundError"
```bash
# Garantir que está na pasta correta
cd SolarPublicArea

# Garantir que venv está ativado
source venv/Scripts/activate  # Windows
```

### Erro: "Address already in use"
Mudar porta em `backend/app.py`:
```python
app.run(port=5001)  # Usar porta 5001
```

### Edifícios não carregam
- Verificar conexão com internet
- Overpass API pode estar offline (tentar mais tarde)
- Verificar limite de rate limiting

---

## Performance & Caching

- Dados OSM são cacheados localmente em `data/`
- Para limpar cache:
```python
from backend.osm_fetcher import clear_cache
clear_cache()  # Limpar tudo
clear_cache("Viseu")  # Limpar apenas Viseu
```

---

## Logs & Debug

Ativar modo debug:
```python
# Em backend/app.py
app.run(debug=True)
```

Ver logs em: Console/Terminal

---

## Segurança

Para produção:
- [ ] Desativar `FLASK_DEBUG`
- [ ] Usar HTTPS (SSL/TLS)
- [ ] Adicionar autenticação se necessário
- [ ] Rate limiting nas APIs
- [ ] CORS configurado corretamente

---

## Performance Tips

1. **Limitar features carregadas**:
   - URL: `/api/buildings?city=Viseu&limit=100`

2. **Usar cache agressivamente**:
   - OSM data é cacheado localmente

3. **Comprimir respostas**:
   - Gzip habilitado por padrão

4. **Lazy load do mapa**:
   - Leaflet carrega tiles on-demand

---

## Monitoramento

Ferramentas recomendadas:
- **Sentry**: Error tracking
- **New Relic**: Performance monitoring
- **LogRocket**: Frontend debugging

---

**Última atualização**: Mai 2026
