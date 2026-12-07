import subprocess
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import rdMolAlign
import pandas as pd
import re

# ============================================================
# 1. CONFIGURACOES
# ============================================================

pasta = Path("Resultados_Docking")

referencia_A = Chem.MolFromMolFile("ligante_A.sdf")
referencia_B = Chem.MolFromMolFile("ligante_B.sdf")

resultados = []
resumo = []
falhas = []

# ============================================================
# 2. ANALISE DAS SIMULACOES
# ============================================================

for arquivo in sorted(pasta.glob("*/repeticao_*.pdbqt")):

    cenario = arquivo.parent.name
    repeticao = int(arquivo.stem.split("_")[-1])

    print(f"\nAnalisando: {cenario} - Repeticao {repeticao}")

    try:

        # Converter PDBQT para SDF
        sdf = arquivo.with_suffix(".sdf")

        subprocess.run(
            [
                "mk_export.exe",
                str(arquivo),
                "-s", str(sdf)
            ],
            check=True,
            capture_output=True,
            text=True
        )

        # Extrair energias do arquivo PDBQT
        texto = arquivo.read_text()

        energias = [
            float(x) for x in re.findall(
                r"REMARK VINA RESULT:\s+([-+]?\d*\.?\d+)",
                texto
            )
        ]

        # Carregar poses
        poses = list(Chem.SDMolSupplier(str(sdf)))

        if len(poses) != len(energias):
            raise ValueError("Numero de poses e energias diferente.")

        if not poses or any(mol is None for mol in poses):
            raise ValueError("Erro na leitura das poses.")

        dados_repeticao = []

        for ranking, mol in enumerate(poses, start=1):

            if mol.GetNumHeavyAtoms() != 49:
                raise ValueError("Numero incorreto de atomos pesados.")

            # RMSD sem alinhamento espacial
            rmsd_A = rdMolAlign.CalcRMS(mol, referencia_A)
            rmsd_B = rdMolAlign.CalcRMS(mol, referencia_B)

            rmsd_min = min(rmsd_A, rmsd_B)

            orientacao = "A" if rmsd_A <= rmsd_B else "B"

            dados = {
                "Cenario": cenario,
                "Repeticao": repeticao,
                "Ranking": ranking,
                "Energia": energias[ranking - 1],
                "RMSD_A": rmsd_A,
                "RMSD_B": rmsd_B,
                "RMSD_minimo": rmsd_min,
                "Orientacao": orientacao
            }

            dados_repeticao.append(dados)

        resultados.extend(dados_repeticao)

        # Identificar pose mais proxima da cristalografica
        melhor = min(
            dados_repeticao,
            key=lambda x: x["RMSD_minimo"]
        )

        top1 = dados_repeticao[0]

        resumo.append({
            "Cenario": cenario,
            "Repeticao": repeticao,
            "Numero_poses": len(poses),
            "Melhor_energia": min(energias),
            "RMSD_pose_1": top1["RMSD_minimo"],
            "Menor_RMSD": melhor["RMSD_minimo"],
            "Ranking_menor_RMSD": melhor["Ranking"],
            "Energia_menor_RMSD": melhor["Energia"],
            "Orientacao": melhor["Orientacao"],
            "Top1": int(melhor["Ranking"] <= 1),
            "Top5": int(melhor["Ranking"] <= 5),
            "Top10": int(melhor["Ranking"] <= 10),
            "RMSD_ate_2A": int(melhor["RMSD_minimo"] <= 2)
        })

        print("Poses:", len(poses))
        print("Melhor energia:", min(energias))
        print("Menor RMSD:", round(melhor["RMSD_minimo"], 3))
        print("Ranking:", melhor["Ranking"])

    except Exception as erro:

        print("ERRO:", erro)
        falhas.append(str(arquivo))

# ============================================================
# 3. GERAR TABELAS
# ============================================================

df = pd.DataFrame(resultados)
df_resumo = pd.DataFrame(resumo)

if df_resumo.empty:
    raise RuntimeError("Nenhuma simulacao analisada com sucesso.")

df.to_csv(
    pasta / "Todas_as_poses.csv",
    index=False,
    sep=";",
    decimal=","
)

df_resumo.to_csv(
    pasta / "Resumo_simulacoes.csv",
    index=False,
    sep=";",
    decimal=","
)

# ============================================================
# 4. COMPARACAO ENTRE CENARIOS
# ============================================================

comparacao = df_resumo.groupby("Cenario").agg(
    Repeticoes=("Repeticao", "count"),
    Energia_media=("Melhor_energia", "mean"),
    Energia_desvio=("Melhor_energia", "std"),
    RMSD_medio_pose_1=("RMSD_pose_1", "mean"),
    RMSD_minimo_medio=("Menor_RMSD", "mean"),
    RMSD_desvio=("Menor_RMSD", "std"),
    Top1=("Top1", "sum"),
    Top5=("Top5", "sum"),
    Top10=("Top10", "sum"),
    Sucesso_RMSD_2A=("RMSD_ate_2A", "sum")
)

comparacao.to_csv(
    pasta / "Comparacao_cenarios.csv",
    sep=";",
    decimal=","
)

print("\n" + "=" * 60)
print("ANALISE FINALIZADA")
print("=" * 60)

print("Simulacoes analisadas:", len(df_resumo))
print("Total de poses:", len(df))
print("Falhas:", len(falhas))

for arquivo in falhas:
    print(arquivo)

print("\nCOMPARACAO ENTRE CENARIOS")
print(comparacao.round(3).to_string())