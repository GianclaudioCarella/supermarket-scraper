# 🛒 PrecioMercado — Comparador de Supermercados (Barcelona)

Compara preços em tempo real no **Carrefour**, **Hipercor** e **Glovo** usando Playwright + FastAPI.

---

## Estrutura do Projeto

```
supermarket-scraper/
├── backend/
│   ├── main.py                  # FastAPI app + rotas
│   └── scrapers/
│       ├── __init__.py          # Browser context compartilhado
│       ├── carrefour.py         # Scraper Carrefour
│       ├── hipercor.py          # Scraper Hipercor
│       └── glovo.py             # Scraper Glovo
├── frontend/
│   └── index.html               # Interface web
├── scripts/
│   └── setup.sh                 # Script de instalação
├── requirements.txt
└── README.md
```

---

## Instalação

```bash
git clone <your-repo-url>
cd supermarket-scraper

# 1. Instalar dependências Python
pip install -r requirements.txt

# 2. Instalar navegador Chromium do Playwright
playwright install chromium

# Ou usar o script de setup:
chmod +x scripts/setup.sh && ./scripts/setup.sh
```

---

## Uso

```bash
cd backend
uvicorn main:app --reload --port 8000
```

Abre no browser: **http://localhost:8000**

---

## API

`GET /api/search?q={produto}`

Exemplo:
```bash
curl "http://localhost:8000/api/search?q=banana"
```

Resposta:
```json
{
  "carrefour": {
    "products": [
      { "name": "Banana kg", "price": "1,49 €", "unit_price": "1,49 €/kg", "image": "...", "url": "..." }
    ]
  },
  "hipercor": { ... },
  "glovo": { ... }
}
```

---

## ⚠️ Notas Importantes

### Seletores CSS
Os seletores nos scrapers (`carrefour.py`, `hipercor.py`, `glovo.py`) podem quebrar quando os sites atualizam o HTML. Quando isso acontecer:

1. Abre o site no Chrome
2. Inspeciona um produto (`F12` → click no elemento)
3. Atualiza o seletor no arquivo correspondente

### Glovo
O Glovo é o mais difícil — é um SPA pesado e pode precisar de:
- URL específica da loja que você usa (atualizar `STORE_URL` em `glovo.py`)
- Aumentar timeouts se a conexão for lenta

### Anti-bot
Os scrapers já incluem medidas básicas:
- User-agent real (Chrome)
- Propriedade `webdriver` escondida
- Locale `es-ES`

Para sites mais agressivos, considera adicionar delays (`await page.wait_for_timeout(1000)`) entre ações.

---

## Desenvolvimento

Para debugar um scraper específico, muda `headless=True` para `headless=False` em `scrapers/__init__.py` — o Chromium vai abrir visualmente.

```python
browser = await playwright.chromium.launch(headless=False, ...)
```
