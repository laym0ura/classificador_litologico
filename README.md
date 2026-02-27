# Classificador de Litologias

Aplicação em Streamlit para classificar litologias a partir de curvas de poço e visualizar o perfil composto. O fluxo é simples: você envia o Excel, seleciona as colunas e recebe as previsões com opção de exportar.

## Requisitos

- Python 3.10+
- Dependências em `requirements.txt`
- Arquivo do modelo: `modelo_arvore_decisao.pkl`

## Como rodar

1. Crie e ative um ambiente virtual.
2. Instale as dependências: `pip install -r requirements.txt`.
3. Execute a aplicação: `streamlit run app.py`.

## Formato do arquivo de entrada

- Arquivo Excel (`.xlsx` ou `.xls`).
- Deve conter colunas numéricas com as curvas.
- A coluna de profundidade é escolhida na interface.
- As variáveis do modelo também são vinculadas na interface.

## Saída

- Tabela com a coluna `Litologia_Predita` adicionada.
- Perfil composto com as curvas e o track de litologia.
- Botão para baixar o Excel com os resultados.


