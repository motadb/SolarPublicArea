# Solar Public Area - Roof Area Calculator

Plataforma para mapear e calcular áreas de telhado de edifícios públicos em determinada região (MVP: Viseu).

## Features

- 🗺️ Mapa interativo com edifícios de Viseu (OpenStreetMap)
- 🖱️ Seleção de múltiplos edifícios por click
- 📊 Cálculo de área, perímetro e coordenadas
- 📱 Design responsivo (desktop, tablet, mobile)
- ⚡ Real-time updates no painel lateral

## Tech Stack

- **Backend**: Flask + Python
- **Geometry**: Shapely (cálculos de polígonos)
- **Data**: OpenStreetMap (Overpass API)
- **Frontend**: Leaflet.js + HTML/CSS/JavaScript
- **Tests**: Pytest

## Setup Rápido

### 1. Clone e Enter no Projeto
```bash
cd c:\Users\dmota\Documents\akaCoding\SolarPublicArea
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

### 4. Rodar App
```bash
python backend/app.py
```

Abrir browser em `http://localhost:5000`

## Estrutura de Pastas

```
SolarPublicArea/
├── backend/
│   ├── app.py              # Flask app principal
│   ├── osm_fetcher.py      # Busca dados do OSM
│   └── geometry.py         # Cálculos geométricos
├── frontend/
│   └── [arquivos frontend]
├── static/
│   ├── map.js              # Lógica do mapa
│   ├── sidebar.js          # Painel lateral
│   └── style.css           # Estilos
├── templates/
│   ├── index.html          # Tela inicial
│   └── map.html            # Tela do mapa
├── tests/
│   └── test_*.py           # Testes automáticos
├── data/
│   └── [cache de dados]
├── requirements.txt
└── README.md
```

## API Endpoints

- `GET /` — Tela inicial (seleção de cidade)
- `GET /map` — Tela do mapa
- `GET /api/cities` — Lista de cidades disponíveis
- `GET /api/buildings?city=Viseu` — GeoJSON dos edifícios
- `POST /api/calculate` — Calcula áreas de edifícios selecionados

## Quick Start 🚀

### Opção 1: Script automático (recomendado)
```bash
python run.py
```
Isto executa testes e inicia a app.

### Opção 2: Manual
```bash
# Ativar virtual environment
source venv/Scripts/activate  # Windows
# ou: source venv/bin/activate # Mac/Linux

# Executar testes
python -m pytest tests/ -v

# Iniciar app
python backend/app.py
```

Abra o navegador em: **http://localhost:5000**

---

## Testes ✅

Todos os 18 testes passam:
- **10 testes de geometria** (cálculos de área, perímetro, validação)
- **8 testes de API** (endpoints Flask, integração)

```bash
python -m pytest tests/ -v --cov=backend
```

---

## Arquitetura do Projeto

```
SolarPublicArea/
├── backend/
│   ├── app.py                    # Flask app principal
│   ├── osm_fetcher.py            # Busca de dados OSM
│   ├── geometry.py               # Cálculos geométricos
│   └── __init__.py
├── static/
│   ├── map.js                    # Lógica do mapa (Leaflet)
│   ├── sidebar.js                # Painel lateral
│   └── style.css                 # Estilos (responsivo)
├── templates/
│   ├── index.html                # Tela inicial
│   └── map.html                  # Tela do mapa
├── tests/
│   ├── test_geometry.py          # Testes de geometria
│   ├── test_api.py               # Testes de API
│   └── __init__.py
├── data/                         # Cache de dados OSM
├── requirements.txt              # Dependências Python
├── .env                          # Variáveis de ambiente
├── .gitignore
├── run.py                        # Script de inicialização
└── README.md
```

---

## Features Implementadas ✨

- ✅ Seleção de cidade (dropdown)
- ✅ Mapa interativo com Leaflet.js
- ✅ Click para selecionar múltiplos edifícios
- ✅ Painel lateral com detalhes de edifícios
- ✅ Cálculo automático de áreas em m²
- ✅ Cálculo de perímetros
- ✅ Exibição de coordenadas (lat/lng)
- ✅ Totais em tempo real
- ✅ Botão para limpar seleção
- ✅ Design responsivo (desktop, tablet, mobile)
- ✅ Cache local de dados OSM
- ✅ Testes automáticos (18 testes)
- ✅ API RESTful com Flask

---

## Dados & APIs

- **OpenStreetMap**: Edifícios públicos via Overpass API
- **Cálculos**: Shapely para geometria precisa
- **Mapa**: Leaflet.js (open source)

---

## Próximos Passos (MVP+)

- [ ] Export para PDF/CSV
- [ ] Histórico de cálculos
- [ ] Comparação entre áreas
- [ ] Autenticação de utilizadores
- [ ] Dashboard com estatísticas
- [ ] Suporte a múltiplas regiões

---

**Status**: MVP completo e funcional ✅

**Estimativa original**: ~6-8 horas  
**Tempo real**: ~90 minutos (fases 1-6)
