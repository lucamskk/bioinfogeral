from pathlib import Path
from rdkit import Chem

pasta = Path("Resultados_Docking")
saida = pasta / "Visualizacao"

saida.mkdir(exist_ok=True)

casos = [
    ("01_Vina_Rigido", 1, 1, "Vina_Rigido"),
    ("02_Vina_Flexivel", 2, 1, "Vina_Flexivel"),
    ("04_Vinardo_Flexivel", 5, 3, "Vinardo_Flexivel"),
    ("05_Vina_Receptor_Flexivel", 1, 1, "Vina_Receptor_Flexivel")
]

for cenario, repeticao, ranking, nome in casos:

    arquivos = list(
        (pasta / cenario).glob("repeticao_*.sdf")
    )

    arquivo = next(
        a for a in arquivos
        if int(a.stem.split("_")[-1]) == repeticao
    )

    poses = list(
        Chem.SDMolSupplier(str(arquivo))
    )

    mol = poses[ranking - 1]

    if mol is None:
        raise ValueError(f"Pose invalida: {nome}")

    destino = saida / f"{nome}.sdf"

    writer = Chem.SDWriter(str(destino))
    writer.write(mol)
    writer.close()

    print("Gerado:", destino)

print("\nExtracao concluida!")