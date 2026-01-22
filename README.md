# Dashboard Interativo (Dash) — E-commerce

Este projeto atende ao requisito da atividade: criar uma **aplicação Dash** para visualizar, de forma **interativa**, os gráficos do módulo de análise exploratória.

## ✅ O que foi implementado
- Leitura do arquivo `ecommerce_estatistica.csv` em um DataFrame.
- Dashboard **Dash + Plotly** com filtros interativos (Marca, Material, Gênero e Temporada).
- Gráficos interativos:
  - Histograma do Preço
  - Densidade do Preço (aproximação)
  - Dispersão (Preço vs Nota)
  - Regressão (Avaliações vs Qtd_Vendidos_Cod) quando disponível
  - Heatmap de correlação (variáveis numéricas)
  - Barras: Top 10 Marcas
  - Pizza: Top 5 Materiais + Outros

## ▶️ Como executar localmente
1. Instale as dependências:

```bash
pip install -r requirements.txt
```

2. Rode a aplicação:

```bash
python app.py
```

3. Acesse no navegador:

- http://127.0.0.1:8050

## 📁 Arquivos
- `app.py` — aplicação Dash
- `requirements.txt` — dependências
- `ecommerce_estatistica.csv` — dataset

## 👤 Autor
Fabio Eduardo de Jesus Junior
