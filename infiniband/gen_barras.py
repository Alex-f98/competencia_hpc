import matplotlib.pyplot as plt
import numpy as np

# --- 1. CONFIGURACIÓN DEL ESTILO CIENTÍFICO Y PÓSTER ---
# Usamos un estilo moderno, limpio y de alta resolución
plt.rcParams.update({
    'font.sans-serif': 'DejaVu Sans',
    'font.family': 'sans-serif',
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 14,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'legend.fontsize': 10,
    'figure.titlesize': 16
})

# --- 2. DATOS DEL BENCHMARK ---
stages = [
    "xhpl \n  Openblas",
    "xhpl-mkl \n  AVX256 -AVX2",
    "xhpl-mkl \n  AVX256",
    "xhpl-mkl \n  AVX512"
]

gflops = [4036.60, 3028.20, 4398.30, 4363.50]
times_s = [251.40, 317.55, 218.63, 220.37]

# Paleta de colores profesional (tonos de azules menos saturados para paper académico)
colors = [
    "#5C7A8C",  # Azul grisáceo suave (Baseline)
    "#8BA4B6",  # Azul claro (Caída por restricción AVX2)
    "#2E5A7C",  # Azul medio (Pico optimizado)
    "#4A7BA7"   # Azul secundario (Corrida secuencial)
]

# --- 3. CREACIÓN DE LA FIGURA ---
fig, ax = plt.subplots(figsize=(8.5, 5), layout='tight')

# Dibujar barras con bordes elegantes
bars = ax.bar(stages, gflops, color=colors, width=0.55, edgecolor="none", zorder=3)


# --- 4. FORMATO DE EJES Y GRILLA ---
ax.set_ylabel("Performance (GFLOPS)", fontweight='bold', labelpad=10)
ax.set_title("HPL Benchmark Performance Comparison (N = 112,986)", fontweight='bold', pad=15)
ax.set_ylim(0, 5200)

# Ocultar bordes innecesarios (Top y Right)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_linewidth(1.1)
ax.spines['bottom'].set_linewidth(1.1)

# Agregar grilla horizontal sutil detrás de las barras
ax.yaxis.grid(True, linestyle=':', alpha=0.6, zorder=1)
ax.set_axisbelow(True)

# --- 5. ETIQUETAS Y VALORES SOBRE LAS BARRAS ---
for bar, time in zip(bars, times_s):
    height = bar.get_height()
    
    # Texto del valor principal en GFLOPS
    ax.annotate(f'{height:,.1f}',
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 6),  # 6pt vertical offset
                textcoords="offset points",
                ha='center', va='bottom',
                fontsize=10.5, fontweight='bold')
    
    # Texto secundario con el tiempo transcurrido
    ax.annotate(f'({time:.1f} s)',
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 20), # 20pt vertical offset
                textcoords="offset points",
                ha='center', va='bottom',
                fontsize=8.5, color='#555555')

# --- 6. GUARDAR FIGURA PARA PÓSTER CIENTÍFICO ---
plt.savefig("hpl_benchmark_poster.svg", format="svg", bbox_inches='tight') # Formato vectorial ideal para LaTeX/Illustrator
plt.savefig("hpl_benchmark_poster.png", format="png", dpi=300, bbox_inches='tight')

plt.show()