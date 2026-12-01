from pathlib import Path
import pandas as pd


COLUNAS = {
    "issue_d": "data_concessao",
    "loan_amnt": "valor_emprestimo",
    "annual_inc": "renda_anual",
    "installment": "valor_parcela",
    "int_rate": "taxa_juros_pct",
    "term": "prazo_meses",
    "purpose": "finalidade",
    "grade": "classificacao_credito",
    "loan_status": "situacao",
    "home_ownership": "tipo_moradia",
    "emp_length": "tempo_emprego",
}


def explorar(dados):
    print(f"Base original: {dados.shape[0]} linhas e {dados.shape[1]} colunas")
    selecionadas = dados[list(COLUNAS)]
    print(selecionadas.head().to_string(index=False))
    selecionadas.info()
    print(selecionadas.describe())

    ausentes = dados.isna().sum()
    print("\nAusentes nas colunas usadas:")
    print(ausentes[list(COLUNAS)].to_string())
    print(f"Colunas totalmente vazias: {ausentes.eq(len(dados)).sum()}")
    print("\nEmpréstimos por finalidade:")
    print(dados["purpose"].value_counts())


def preparar_dados(caminho):
    dados = pd.read_csv(caminho, low_memory=False)
    explorar(dados)

    # Verifica duplicatas antes de descartar colunas da base original.
    duplicados = dados.duplicated().sum()
    print(f"Linhas duplicadas: {duplicados}")
    if duplicados:
        dados = dados.drop_duplicates()

    dados = dados.drop(columns=dados.columns.difference(COLUNAS))
    dados = dados.rename(columns=COLUNAS)

    # A fonte informa mês e ano. A data usa o primeiro dia para representar o mês.
    dados["data_concessao"] = pd.to_datetime(
        dados["data_concessao"], format="%b-%y", errors="coerce"
    )
    dados["taxa_juros_pct"] = pd.to_numeric(
        dados["taxa_juros_pct"].str.strip().str.replace("%", "", regex=False),
        errors="coerce",
    )
    dados["prazo_meses"] = dados["prazo_meses"].str.strip().str.split().str[0].astype(int)

    essenciais = ["data_concessao", "valor_emprestimo", "taxa_juros_pct"]
    faltantes = dados[essenciais].isna().any(axis=1).sum()
    print(f"Linhas sem dados essenciais: {faltantes}")
    dados = dados.dropna(subset=essenciais)
    dados["tempo_emprego"] = dados["tempo_emprego"].fillna("Não informado")

    for coluna in ["finalidade", "situacao", "tipo_moradia", "tempo_emprego"]:
        dados[coluna] = dados[coluna].str.strip().str.lower()
    dados["finalidade"] = dados["finalidade"].str.replace("_", " ", regex=False)
    dados["ano"] = dados["data_concessao"].dt.year
    dados["mes"] = dados["data_concessao"].dt.month
    return dados


if __name__ == "__main__":
    pasta_dados = Path(__file__).resolve().parent / "data"
    dados = preparar_dados(pasta_dados / "dataset_original.csv")
    destino = pasta_dados / "dataset_limpo.csv"
    dados.to_csv(destino, index=False)
    print(f"Base limpa: {dados.shape[0]} linhas e {dados.shape[1]} colunas")


