import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# --- 1. CONFIGURACIÓN EXACTA PARA BBOX 500x250 PÍXELES ---
DPI = 100
plt.rcParams.update({
    'figure.dpi': DPI,
    'savefig.dpi': DPI,
    'font.sans-serif': 'DejaVu Sans',
    'font.family': 'sans-serif',
    'font.size': 6.5,
    'axes.labelsize': 7.5,
    'axes.titlesize': 8.5,
    'xtick.labelsize': 6,
    'ytick.labelsize': 6,
    'legend.fontsize': 5.5,
    'figure.titlesize': 9
})

# --- 2. DATOS ---
data_n = { 
    'Matriz_N'                  : [32256, 62208, 112986, 150912, 246720, 252288], 
    'Rendimiento_GFLOPS'        : [3139.50, 3871.80, 4363.50, 4362.20, 4684.10, 4720.00], 
    'Rendimiento_base'          : [3028.00, 3629.70, 3028.20, 4050.00, 4682.30, 4719.90], 
    'Rendimiento_sin_infiniband': [1672.80, 3039.20, 2750.00, 3120.00, 3510.00, 3580.00],
    'Tiempo_s'                  : [7.13, 41.45, 220.37, 525.27, 2137.46, 2268.08]
}

df_n = pd.DataFrame(data_n)

# Cálculo de RPEAK
freq, frq512, freq256 = 2.30, 1.90, 2.30
RPEAK       = 108 * freq * 32
RPEAKAVX512 = 108 * frq512 * 32
RPEAKAVX256 = 108 * freq256 * 32

# Paleta de colores ajustada para alto contraste
colors = {
    'primary': '#1F77B4',       # Azul
    'secondary': '#9467BD',     # Púrpura
    'no_ib': '#D62728',         # Rojo
    'rpeak': '#FF7F0E',         # Naranja (Línea de límite)
    'time': '#2CA02C',          # Verde
    'dark': '#2C3E50'
}

# --- 3. CREACIÓN DE LA FIGURA Y EJES (500x250px) ---
fig, axs = plt.subplots(figsize=(5.0, 2.5))
axs2 = axs.twinx()

# --- 4. GRAFICACIÓN ---
# Rendimiento Optimizado (GFLOPS)
axs.plot(df_n['Matriz_N'], df_n['Rendimiento_GFLOPS'], 'o-', lw=1.5, markersize=4, 
         color=colors['primary'], label='GFLOPS (Optimized)', markeredgecolor='white', markeredgewidth=0.8)

# Rendimiento Base
axs.plot(df_n['Matriz_N'], df_n['Rendimiento_base'], 's--', lw=1.2, markersize=3.5, 
         color=colors['secondary'], label='GFLOPS (Base)', markeredgecolor='white', markeredgewidth=0.8)

# Rendimiento Sin InfiniBand
axs.plot(df_n['Matriz_N'], df_n['Rendimiento_sin_infiniband'], '^:', lw=1.2, markersize=3.5, 
         color=colors['no_ib'], label='GFLOPS (No InfiniBand)', markeredgecolor='white', markeredgewidth=0.8)

# Tiempo (Eje Secundario)
axs2.plot(df_n['Matriz_N'], df_n['Tiempo_s'], 'd-.', lw=1.0, markersize=3, 
          color=colors['time'], label='Time (s)', alpha=0.85)

# Teórico RPEAK AVX512
axs.axhline(y=RPEAKAVX512, color=colors['rpeak'], linestyle='--', lw=1.2, 
            label=f'RPEAK AVX512 ({RPEAKAVX512:.0f})', alpha=0.9)

# --- 5. ANOTACIÓN DEL MÁXIMO (Compacta) ---
max_idx_perf = df_n['Rendimiento_GFLOPS'].idxmax()
max_n = df_n.loc[max_idx_perf, 'Matriz_N']
max_perf = df_n.loc[max_idx_perf, 'Rendimiento_GFLOPS']

axs.scatter(max_n, max_perf, s=80, c=colors['rpeak'], marker='*', zorder=5, 
            edgecolors='white', linewidths=0.8)

axs.annotate(f'Peak: {max_perf:.1f} GFLOPS\n(N={max_n})',
             xy=(max_n, max_perf), xytext=(max_n - 95000, max_perf - 850),
             fontsize=5.5, fontweight='bold', color=colors['dark'],
             bbox=dict(boxstyle='round,pad=0.25', facecolor='#FFF3CD', edgecolor=colors['rpeak'], alpha=0.95, lw=0.6),
             arrowprops=dict(arrowstyle='->', color=colors['rpeak'], lw=1.0))

# --- 6. FORMATO DE EJES Y ESTÉ TICA ---
axs.set_xlabel('Matrix Size (N)', fontweight='bold')
axs.set_ylabel('Performance (GFLOPS)', fontweight='bold', color=colors['primary'])
axs2.set_ylabel('Time (s)', fontweight='bold', color=colors['time'])

axs.tick_params(axis='y', labelcolor=colors['primary'])
axs2.tick_params(axis='y', labelcolor=colors['time'])

# Ajustes de límites para evitar colisiones
axs.set_ylim(1000, 7200)
axs2.set_ylim(0, 3000)

axs.set_title('HPL Performance & Execution Time vs Matrix Size (NB=232)', fontweight='bold', pad=8)
axs.grid(True, alpha=0.25, linestyle='--', lw=0.5)
axs.set_facecolor('#FAFAFA')

# --- 7. LEYENDA UNIFICADA COMPACTA ---
lines1, labels1 = axs.get_legend_handles_labels()
lines2, labels2 = axs2.get_legend_handles_labels()
axs.legend(lines1 + lines2, labels1 + labels2, loc='upper left', framealpha=0.9, 
           facecolor='white', edgecolor='#E0E0E0', borderpad=0.3, handlelength=1.5)

# Formateo de números grandes en eje X (K = miles)
axs.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: f"{int(x/1000)}k" if x > 0 else "0"))

# --- 8. GUARDAR Y MOSTRAR ---
plt.tight_layout()
plt.savefig("img/hpl_performance_500x250.png", format="png", bbox_inches='tight')
plt.show()