# Redocking Molecular — HIV-1 Protease (PDB: 1HXB)

Avaliação comparativa de protocolos de *redocking* molecular no complexo cristalográfico **HIV-1 Protease** ligada ao inibidor **Saquinavir / RO 31-8959** (`PDB: 1HXB`, resolução de `2,30 Å`), utilizando **UCSF ChimeraX** para preparação estrutural e **AutoDock Vina** (funções de pontuação `Vina` e `Vinardo`) para simulação e análise de RMSD.

## Sistema Biológico e Cenários Avaliados

- **Alvo:** HIV-1 Protease (homodímero, cadeias `A` e `B`, 99 resíduos por cadeia — UniProt `P04585`).
- **Ligante de referência:** `ROC` (`A 100`, $\text{C}_{38}\text{H}_{50}\text{N}_6\text{O}_5$), modelado no cristal em duas conformações alternativas no sítio ativo: `AROC` (ocupância `0.56`) e `BROC` (ocupância `0.44`).
- **Cenários de simulação:**
  1. `01_Vina_Rigido` — Função *Vina*, receptor rígido e ligante rígido.
  2. `02_Vina_Flexivel` — Função *Vina*, receptor rígido e ligante flexível.
  3. `03_Vinardo_Rigido` — Função *Vinardo*, receptor rígido e ligante rígido.
  4. `04_Vinardo_Flexivel` — Função *Vinardo*, receptor rígido e ligante flexível.
  5. `05_Vina_Receptor_Flexivel` — Função *Vina*, ligante flexível e cadeias laterais catalíticas (`Asp25` das cadeias A e B) flexíveis.

---

## Estrutura do Projeto

```text
redocking-hiv1-protease-1hxb/
├── data/
│   ├── raw/                        # Coordenadas originais extraídas do PDB 1HXB
│   └── prepared/                   # Estruturas protonadas, parametrizadas (.pdbqt/.sdf) e caixa de busca
├── scripts/                        # Pipeline automatizado em Python (caixa, docking, RMSD e gráficos)
├── results/
│   ├── poses/                      # Saídas brutas (.pdbqt) agrupadas por cenário de docking
│   ├── tables/                     # Métricas consolidadas de energia e RMSD (.csv)
│   ├── figures/                    # Gráficos comparativos de desempenho (.png)
│   └── visualization/              # Melhores poses (.sdf) e resíduos flexíveis (.pdb) para ChimeraX
└── README.md