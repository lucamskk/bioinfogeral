from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ============================================================
# 1. CONFIGURACOES
# ============================================================

pasta = Path("Resultados_Docking")
saida = pasta / "Graficos"

saida.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 12,
    "axes.labelsize": 13,
    "axes.titlesize": 14,
    "figure.dpi": 150
})

# ============================================================
# 2. IMPORTACAO DOS RESULTADOS
# ============================================================

poses = pd.read_csv(
    pasta / "Todas_as_poses.csv",
    sep=";",
    decimal=","
)

resumo = pd.read_csv(
    pasta / "Resumo_simulacoes.csv",
    sep=";",
    decimal=","
)

comparacao = pd.read_csv(
    pasta / "Comparacao_cenarios.csv",
    sep=";",
    decimal=","
)

nomes = [
    "Vina\nLig. rígido",
    "Vina\nLig. flexível",
    "Vinardo\nLig. rígido",
    "Vinardo\nLig. flexível",
    "Vina\nRec. flexível"
]

cenarios = comparacao["Cenario"].tolist()

x = np.arange(len(nomes))

def salvar(nome):
    plt.tight_layout()
    plt.savefig(
        saida / nome,
        dpi=300,
        bbox_inches="tight",
        facecolor="white"
    )
    plt.close()
    print("Gerado:", nome)

# ============================================================
# 3. GRAFICO 1 - RMSD MEDIO
# ============================================================

plt.figure(figsize=(11, 6))

largura = 0.35

plt.bar(
    x - largura/2,
    comparacao["RMSD_medio_pose_1"],
    largura,
    label="Pose de melhor energia"
)

plt.bar(
    x + largura/2,
    comparacao["RMSD_minimo_medio"],
    largura,
    label="Pose de menor RMSD"
)

plt.axhline(
    2,
    linestyle="--",
    label="Limite de 2 Å"
)

plt.xticks(x, nomes)
plt.ylabel("RMSD médio (Å)")
plt.title("Comparação dos RMSDs entre os cenários")
plt.legend()
plt.grid(axis="y", alpha=0.25)

salvar("01_RMSD_medio.png")

# ============================================================
# 4. GRAFICO 2 - BOXPLOT DOS RMSDs
# ============================================================

plt.figure(figsize=(11, 6))

dados = [
    resumo.loc[
        resumo["Cenario"] == c,
        "Menor_RMSD"
    ].values
    for c in cenarios
]

plt.boxplot(
    dados,
    patch_artist=True,
    showmeans=True
)

# Mostrar as cinco repeticoes individualmente
for i, valores in enumerate(dados, start=1):

    deslocamento = np.linspace(
        -0.08, 0.08, len(valores)
    )

    plt.scatter(
        i + deslocamento,
        valores,
        zorder=3
    )

plt.xticks(np.arange(1, 6), nomes)

plt.axhline(
    2,
    linestyle="--",
    label="Limite de 2 Å"
)

plt.ylabel("Menor RMSD por repetição (Å)")
plt.title("Variabilidade dos resultados")
plt.legend()
plt.grid(axis="y", alpha=0.25)

salvar("02_Boxplot_RMSD.png")

# ============================================================
# 5. GRAFICO 3 - TOP 1, TOP 5 E TOP 10
# ============================================================

plt.figure(figsize=(11, 6))

largura = 0.25

for i, top in enumerate(["Top1", "Top5", "Top10"]):

    porcentagem = (
        comparacao[top] /
        comparacao["Repeticoes"]
    ) * 100

    barras = plt.bar(
        x + (i - 1) * largura,
        porcentagem,
        largura,
        label=top
    )

    plt.bar_label(
        barras,
        fmt="%.0f%%",
        fontsize=9,
        padding=3
    )

plt.xticks(x, nomes)
plt.ylabel("Frequência (%)")
plt.title("Classificação energética da pose de menor RMSD")
plt.ylim(0, 120)
plt.legend()
plt.grid(axis="y", alpha=0.25)

salvar("03_Top1_Top5_Top10.png")

# ============================================================
# 6. GRAFICO 4 - ENERGIA X RMSD
# ============================================================

for i, cenario in enumerate(cenarios):

    dados_cenario = poses[
        poses["Cenario"] == cenario
    ]

    plt.figure(figsize=(9, 6))

    for repeticao in sorted(
        dados_cenario["Repeticao"].unique()
    ):

        dados_rep = dados_cenario[
            dados_cenario["Repeticao"] == repeticao
        ]

        plt.scatter(
            dados_rep["Energia"],
            dados_rep["RMSD_minimo"],
            alpha=0.7,
            label=f"Repetição {repeticao}"
        )

    plt.axhline(
        2,
        linestyle="--",
        label="Limite de 2 Å"
    )

    plt.xlabel("Energia de afinidade (kcal/mol)")
    plt.ylabel("RMSD (Å)")
    plt.title(
        "Energia × RMSD — " +
        nomes[i].replace("\n", " ")
    )

    plt.legend()
    plt.grid(alpha=0.25)

    salvar(f"04_Energia_RMSD_{cenario}.png")

# ============================================================
# 7. GRAFICO 5 - TAXA DE SUCESSO
# ============================================================

plt.figure(figsize=(11, 6))

sucesso = (
    comparacao["Sucesso_RMSD_2A"] /
    comparacao["Repeticoes"]
) * 100

barras = plt.bar(x, sucesso)

plt.bar_label(
    barras,
    fmt="%.0f%%",
    padding=5
)

plt.xticks(x, nomes)
plt.ylabel("Taxa de sucesso (%)")
plt.title("Sucesso do redocking — RMSD ≤ 2 Å")
plt.ylim(0, 115)
plt.grid(axis="y", alpha=0.25)

salvar("05_Taxa_de_sucesso.png")

# ============================================================
# 8. FINALIZACAO
# ============================================================

print("\n" + "=" * 60)
print("GRAFICOS GERADOS COM SUCESSO!")
print("=" * 60)
print("Total de graficos:", len(list(saida.glob("*.png"))))
print("Pasta:", saida.resolve())