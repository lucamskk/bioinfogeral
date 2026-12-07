from rdkit import Chem
import numpy as np

# Carregar as duas orientacoes cristalograficas
mol_A = Chem.MolFromMolFile("ligante_A.sdf")
mol_B = Chem.MolFromMolFile("ligante_B.sdf")

# Obter coordenadas dos atomos pesados
coord_A = mol_A.GetConformer().GetPositions()
coord_B = mol_B.GetConformer().GetPositions()

coords = np.vstack([coord_A, coord_B])

# Margem em Angstroms
margem = 5.0

# Limites espaciais
minimo = coords.min(axis=0)
maximo = coords.max(axis=0)

# Centro e dimensoes da caixa
centro = (minimo + maximo) / 2
tamanho = maximo - minimo + 2 * margem

print("CENTRO DA CAIXA")
print("X:", centro[0])
print("Y:", centro[1])
print("Z:", centro[2])

print("\nDIMENSOES DA CAIXA")
print("X:", tamanho[0])
print("Y:", tamanho[1])
print("Z:", tamanho[2])

# Gerar arquivo de configuracao do Vina
with open("config.txt", "w") as f:

    f.write(f"center_x = {centro[0]:.3f}\n")
    f.write(f"center_y = {centro[1]:.3f}\n")
    f.write(f"center_z = {centro[2]:.3f}\n")

    f.write(f"size_x = {tamanho[0]:.3f}\n")
    f.write(f"size_y = {tamanho[1]:.3f}\n")
    f.write(f"size_z = {tamanho[2]:.3f}\n")

print("\nArquivo config.txt gerado!")