
import pandas as pd


def carregar_dados(caminho="data/sales.csv"):
    """Carrega e organiza os dados de vendas."""

    df = pd.read_csv(
        caminho,
        sep=";",
        decimal=","
    )

    # Padronizar nomes das colunas
    df.columns = df.columns.str.strip().str.lower()

    # Converter datas
    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    # Padronizar status
    df["status"] = (
        df["status"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Remover registros duplicados
    df = df.drop_duplicates(subset=["order_id"])

    # Converter valores numéricos
    df["quantity"] = pd.to_numeric(
        df["quantity"], errors="coerce"
    )

    df["unit_price"] = pd.to_numeric(
        df["unit_price"], errors="coerce"
    )

    # Criar coluna de receita
    df["revenue"] = (
        df["quantity"] * df["unit_price"]
    )

    # Remover registros inválidos
    df = df.dropna(
        subset=["date", "quantity", "unit_price", "order_id"]
    )

    return df


if __name__ == "__main__":
    dados = carregar_dados()

    print("Dados carregados com sucesso!")
    print(dados.head())
