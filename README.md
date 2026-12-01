# Empréstimos da Lending Club

O Panorama de crédito é um dashboard interativo em Plotly Dash para explorar empréstimos, taxas de juros e situação de pagamento. Cada linha da base representa um empréstimo concedido nos Estados Unidos entre 2007 e 2011.

A fonte é [Lending Club Loan Dataset 2007_2011, de Sparsh Gupta, no Kaggle](https://www.kaggle.com/datasets/imsparsh/lending-club-loan-dataset-2007-2011). O arquivo `data/dataset_original.csv` é o `loan.csv` original com o nome previsto no projeto.

## Pré-processamento

| Requisito | O que foi feito |
| --- | --- |
| RP01 | O script chama `head()`, `info()` e `describe()` nas colunas selecionadas, `isna().sum()` na base original e `value_counts()` na finalidade. A base tem 39.717 empréstimos e 111 colunas. Encontramos 54 colunas totalmente vazias, 1.075 valores ausentes em `emp_length` e 50 em `revol_util`. Datas, taxas e prazos vieram em texto. |
| RP02 | `dropna()` descarta linhas quando falta a data de concessão, o valor ou a taxa de juros, pois esses campos alimentam os gráficos e indicadores. A base tem todos esses valores, então os 39.717 empréstimos foram preservados. As colunas com ausentes fora do recorte, como `emp_length` e `revol_util`, foram removidas em RP07. |
| RP03 | `duplicated()` encontrou zero linhas duplicadas no CSV original. O script chama `drop_duplicates()` se houver duplicatas. |
| RP04 | `pd.to_datetime()` converte o mês e ano de concessão usando o primeiro dia do mês como referência. A taxa vira um número em percentual (por exemplo, `10.65%` vira `10.65`). |
| RP05 | `ano` e `mes` são extraídos da data de concessão. |
| RP06 | `rename()` dá nomes em português às colunas. Nas categorias de texto, o script remove espaços extras, padroniza a caixa e troca sublinhados por espaços na finalidade. |
| RP07 | `drop()` remove as 105 colunas de origem que o dashboard não usa. A base mantém data de concessão, valor do empréstimo, taxa de juros, finalidade, classificação de crédito e situação de pagamento, além das derivadas `ano` e `mes`. |
| RP08 | `preparar_dados(caminho)` carrega, explora, limpa e devolve o DataFrame. |
| RP09 | O script grava `data/dataset_limpo.csv` com `to_csv(index=False)`. O resultado tem 39.717 linhas, 8 colunas e nenhuma célula ausente. |

## Como executar

Abra a pasta `projeto-dash` no VS Code. No terminal dessa pasta, execute:

```bash
python -m pip install -r requirements.txt
python app.py
```

Acesse [o dashboard local](http://127.0.0.1:8050/) no navegador. Para regenerar o CSV limpo separadamente, execute `python preprocessamento.py`.

## Como usar o dashboard

- Selecione os anos de concessão, as finalidades e as classificações de crédito. Os filtros se combinam. Uma lista vazia considera todas as opções da categoria.
- Os quatro indicadores mostram quantidade de empréstimos, volume concedido, valor médio e juros médios. O volume soma o valor contratado, e os juros médios são a média simples das taxas no recorte.
- A linha mostra o valor concedido por mês. As barras mostram até seis finalidades mais frequentes. O histograma conta empréstimos por faixa de juros, e o gráfico de rosca mostra a composição por situação de pagamento.
- A limpeza roda uma vez na inicialização. Um callback recebe os três filtros, cria uma cópia do recorte e atualiza os quatro gráficos e indicadores. Recortes vazios exibem uma mensagem e gráficos vazios.

## Captura de tela

![Dashboard Panorama de crédito com os filtros, indicadores e quatro gráficos](docs/dashboard.png)

## Integrantes

Nomes dos integrantes a preencher pelo grupo.

## Uso de IA

O Codex foi usado para buscar e conferir a base no Kaggle, elaborar e revisar o pré-processamento em pandas, implementar o layout e os callbacks do Dash e verificar os filtros, o recorte vazio e o layout em tela pequena no navegador. Também foi usado para ajustar o recorte de colunas ao RP07, mantendo as duas colunas derivadas.
