import subprocess
from pathlib import Path
import time

# ============================================================
# 1. CONFIGURACOES GERAIS
# ============================================================

pasta = Path.cwd()
resultados = pasta / "Resultados_Docking"

resultados.mkdir(exist_ok=True)

vina = str(pasta / "vina.exe")

sementes = [12345, 23456, 34567, 45678, 56789]

exhaustiveness = 8
num_modes = 20
energy_range = 10

# ============================================================
# 2. DEFINICAO DOS CENARIOS
# ============================================================

cenarios = [
    {
        "nome": "01_Vina_Rigido",
        "scoring": "vina",
        "ligante": "ligante_rigido.pdbqt",
        "receptor": "receptor_protonado.pdbqt",
        "flex": None
    },
    {
        "nome": "02_Vina_Flexivel",
        "scoring": "vina",
        "ligante": "ligante_flexivel.pdbqt",
        "receptor": "receptor_protonado.pdbqt",
        "flex": None
    },
    {
        "nome": "03_Vinardo_Rigido",
        "scoring": "vinardo",
        "ligante": "ligante_rigido.pdbqt",
        "receptor": "receptor_protonado.pdbqt",
        "flex": None
    },
    {
        "nome": "04_Vinardo_Flexivel",
        "scoring": "vinardo",
        "ligante": "ligante_flexivel.pdbqt",
        "receptor": "receptor_protonado.pdbqt",
        "flex": None
    },
    {
        "nome": "05_Vina_Receptor_Flexivel",
        "scoring": "vina",
        "ligante": "ligante_flexivel.pdbqt",
        "receptor": "receptor_flexivel_rigid.pdbqt",
        "flex": "receptor_flexivel_flex.pdbqt"
    }
]

# ============================================================
# 3. EXECUCAO DOS DOCKINGS
# ============================================================

inicio = time.time()
contador = 0
sucessos = 0
falhas = 0

for cenario in cenarios:

    pasta_cenario = resultados / cenario["nome"]
    pasta_cenario.mkdir(exist_ok=True)

    for repeticao, seed in enumerate(sementes, start=1):

        contador += 1

        saida = pasta_cenario / f"repeticao_{repeticao}.pdbqt"
        log = pasta_cenario / f"repeticao_{repeticao}.txt"

        print("\n" + "=" * 60)
        print(f"SIMULACAO {contador}/25")
        print("Cenario:", cenario["nome"])
        print("Repeticao:", repeticao)
        print("Seed:", seed)
        print("=" * 60)

        comando = [
            vina,
            "--receptor", cenario["receptor"],
            "--ligand", cenario["ligante"],
            "--config", "config.txt",
            "--scoring", cenario["scoring"],
            "--exhaustiveness", str(exhaustiveness),
            "--num_modes", str(num_modes),
            "--energy_range", str(energy_range),
            "--seed", str(seed),
            "--out", str(saida)
        ]

        if cenario["flex"] is not None:
            comando.extend([
                "--flex", cenario["flex"]
            ])

        if saida.exists():
            saida.unlink()

        with open(log, "w") as arquivo_log:

            processo = subprocess.Popen(
                comando,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                errors="replace"
            )

            for linha in processo.stdout:
                print(linha, end="", flush=True)
                arquivo_log.write(linha)

            processo.wait()

        if processo.returncode == 0 and saida.exists():
            sucessos += 1
            print("\nDocking concluido com sucesso!")
        else:
            falhas += 1
            print("\nERRO! Verifique o arquivo de log.")

# ============================================================
# 4. RESUMO FINAL
# ============================================================

tempo_total = (time.time() - inicio) / 60

print("\n" + "=" * 60)
print("SIMULACOES FINALIZADAS")
print("=" * 60)
print("Simulacoes executadas:", contador)
print("Sucessos:", sucessos)
print("Falhas:", falhas)
print(f"Tempo total: {tempo_total:.2f} minutos")
print("Resultados salvos em:", resultados)