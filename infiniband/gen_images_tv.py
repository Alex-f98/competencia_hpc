import io
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 1. Carga de datos
log_data = """
TV N NB P Q Time GFLOPS
WR11L2L4 55296 192 6 18 31.54 3574.3
WR11L2C4 55296 192 6 18 31.17 3616.2
WR11L2R4 55296 192 6 18 31.18 3614.8
WR11C2L4 55296 192 6 18 31.21 3612.0
WR11C2C4 55296 192 6 18 31.06 3629.7
WR11C2R4 55296 192 6 18 31.22 3610.0
WR11R2L4 55296 192 6 18 31.14 3619.7
WR11R2C4 55296 192 6 18 31.23 3608.9
WR11R2R4 55296 192 6 18 31.27 3604.3
WR12L2L4 55296 192 6 18 31.52 3575.9
WR12L2C4 55296 192 6 18 31.60 3567.6
WR12L2R4 55296 192 6 18 31.25 3607.3
WR12C2L4 55296 192 6 18 31.60 3567.1
WR12C2C4 55296 192 6 18 31.54 3574.3
WR12C2R4 55296 192 6 18 31.66 3560.6
WR12R2L4 55296 192 6 18 31.55 3573.0
WR12R2C4 55296 192 6 18 31.65 3561.5
WR12R2R4 55296 192 6 18 31.46 3582.6
WR13L2L4 55296 192 6 18 31.41 3588.7
WR13L2C4 55296 192 6 18 31.25 3607.5
WR13L2R4 55296 192 6 18 31.37 3592.8
WR13C2L4 55296 192 6 18 31.31 3600.5
WR13C2C4 55296 192 6 18 31.49 3579.9
WR13C2R4 55296 192 6 18 31.39 3591.2
WR13R2L4 55296 192 6 18 31.45 3583.7
WR13R2C4 55296 192 6 18 31.35 3595.9
WR13R2R4 55296 192 6 18 31.26 3606.1
WR21L2L4 55296 192 6 18 31.33 3597.4
WR21L2C4 55296 192 6 18 31.23 3608.9
WR21L2R4 55296 192 6 18 31.26 3606.1
"""

df = pd.read_csv(io.StringIO(log_data.strip()), sep=r"\s+")

# 2. Mapeos
pfact_map = {"L": "Left", "C": "Crout", "R": "Right"}
rfact_map = {"L": "Left", "C": "Crout", "R": "Right"}
bcast_map = {"1": "1ringM", "2": "2ring", "3": "2ringM"}

df["BCAST"] = df["TV"].str[2].map(bcast_map)
df["DEPTH"] = df["TV"].str[3]
df["PFACT"] = df["TV"].str[4].map(pfact_map)
df["RFACT"] = df["TV"].str[6].map(rfact_map)

# Formato ajustado sin espacios vacíos de más: [BCAST] | [D] | [PFACT]
df['Config_Y'] = df.apply(
    lambda r: f"{r['BCAST']:<6}|{r['DEPTH']:^3}|{r['PFACT']:<5}", 
    axis=1
)

# 3. Matriz Pivot
composite_matrix = df.pivot_table(
    index='Config_Y', 
    columns='RFACT', 
    values='GFLOPS', 
    aggfunc='mean'
)

# 4. Configuración del gráfico
sns.set_theme(style="white", font_scale=1.0)
fig, ax = plt.subplots(figsize=(8, 8), dpi=300)

sns.heatmap(
    composite_matrix, 
    annot=True, 
    fmt=".1f", 
    cmap="YlGnBu", 
    linewidths=1.0,
    linecolor='white',
    cbar_kws={'label': 'Performance (GFLOPS)', 'shrink': 0.75},
    annot_kws={"size": 10, "weight": "bold"},
    ax=ax
)

# Eje Y en fuente monoespaciada con ajuste compacto
plt.yticks(family='monospace', fontsize=9.5, weight='bold')
plt.xticks(fontsize=10, fontweight='bold')

# Títulos y etiquetas
plt.title('HPL Benchmark Performance Analysis', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('RFACT (Recursive Factorization)', fontsize=11, fontweight='bold', labelpad=8)
plt.ylabel('BCAST | DEPTH | PFACT', fontsize=11, fontweight='bold', labelpad=10)

plt.tight_layout()
plt.savefig('hpl_compact_heatmap.png', dpi=300, bbox_inches='tight')
plt.show()