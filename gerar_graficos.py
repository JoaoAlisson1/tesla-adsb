import matplotlib.pyplot as plt
import pandas as pd


def gerar_graficos_tcc(csv_path: str = "dataset_experimentos_tesla.csv"):
    df = pd.read_csv(csv_path)

    # 1. Filtra apenas o estado final único de cada pacote (evita duplicidade EM_BUFFER + AUTENTICADO)
    df_perdidos = df[df["status_tesla"] == "PERDIDO"].copy()
    df_recebidos_unicos = (
        df[df["status_tesla"] != "PERDIDO"]
        .drop_duplicates(subset=["cenario", "intervalo"], keep="last")
        .copy()
    )

    # 2. Considera apenas as 100 mensagens úteis de telemetria ADS-B (exclui os 2 pacotes dummy de flush)
    df_recebidos_uteis = df_recebidos_unicos[df_recebidos_unicos["intervalo"] <= 100]
    df_final = pd.concat([df_perdidos, df_recebidos_uteis], ignore_index=True)

    # --- GRÁFICO 1: Desempenho por Cenário ---
    ct = pd.crosstab(df_final["cenario"], df_final["status_tesla"], normalize="index") * 100

    ax = ct.plot(kind="bar", stacked=True, figsize=(9, 5), colormap="tab10")
    plt.title("Desempenho do Protocolo TESLA sob Níveis Crescentes de Perda no Rádio", fontsize=12)
    plt.xlabel("Cenário de Transmissão", fontsize=10)
    plt.ylabel("Percentual das Mensagens (%)", fontsize=10)
    plt.xticks(rotation=0)
    plt.legend(title="Status TESLA", bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.savefig("grafico_status_por_cenario.png", dpi=300)
    print("✓ Figura salva: grafico_status_por_cenario.png")
    plt.close()

    # --- GRÁFICO 2: Distribuição de Latência (sem pacotes duplicados) ---
    plt.figure(figsize=(8, 4.5))
    for cenario in df_recebidos_uteis["cenario"].unique():
        sub_df = df_recebidos_uteis[df_recebidos_uteis["cenario"] == cenario]
        plt.hist(sub_df["latencia_canal"] * 1000, bins=15, alpha=0.5, label=cenario)

    plt.title("Distribuição da Latência Total de Autenticação TESLA (ms)",fontsize=12)  # <-- AQUI (substitui "Distribuição da Latência do Canal de Rádio (ms)")
    plt.xlabel("Tempo até a Autenticação (ms)", fontsize=10)  # <-- AQUI (substitui "Latência Medida (ms)")
    plt.ylabel("Quantidade de Pacotes", fontsize=10)
    plt.legend(title="Cenário")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.savefig("grafico_distribuicao_latencia.png", dpi=300)
    print("✓ Figura salva: grafico_distribuicao_latencia.png")
    plt.close()


if __name__ == "__main__":
    gerar_graficos_tcc()