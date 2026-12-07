from pathlib import Path

entrada = Path(
    "Resultados_Docking/05_Vina_Receptor_Flexivel/repeticao_1.pdbqt"
)

saida = Path(
    "Resultados_Docking/Visualizacao/ASP25_Flexiveis.pdb"
)

atomos = []
modelo = 0
dentro_residuo = False

for linha in entrada.read_text().splitlines():

    if linha.startswith("MODEL"):
        modelo = int(linha.split()[1])

        if modelo > 1:
            break

    if linha.startswith("BEGIN_RES"):
        dentro_residuo = True

    elif linha.startswith("END_RES"):
        dentro_residuo = False

    elif modelo == 1 and dentro_residuo:

        if linha.startswith(("ATOM", "HETATM")):

            nome = linha[12:16].strip()
            elemento = nome[0]

            if elemento == "H":
                continue

            atomos.append(
                linha[:66].ljust(76) + elemento.rjust(2)
            )

saida.parent.mkdir(parents=True, exist_ok=True)

saida.write_text("\n".join(atomos) + "\nEND\n")

print(f"Arquivo gerado: {saida}")
print(f"Atomos extraidos: {len(atomos)}")