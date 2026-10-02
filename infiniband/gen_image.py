import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

# Configurar estilo profesional
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['axes.grid'] = True
plt.rcParams['grid.alpha'] = 0.3
plt.rcParams['grid.linestyle'] = '--'


# Datos de la tabla "Variando N" con NB=232 desde docs.md
data_n = {
    'Matriz_N'          : [13920, 41760, 44080, 46400, 51040, 58000, 71920, 79808, 82128],
    'Bloques_NB'        : [60, 180, 190, 200, 220, 250, 310, 344, 354],
    'Tiempo_s'          : [14.75, 339.52, 401.84, 462.00, 609.75, 892.36, 1676.94, 2288.02, 2493.24],
    'Rendimiento_GFLOPS': [121.92, 143.01, 142.10, 144.16, 145.38, 145.77, 147.89, 148.12, 148.13],
    'Eficiencia_Real'   : [68.04, 79.80, 79.30, 80.45, 81.13, 81.35, 82.53, 82.66, 82.66]
}
df_n = pd.DataFrame(data_n)



# Datos de la tabla "Variando NB con N=82.128" desde docs.md
data_nb = {
    'Bloque_NB'         : [40, 50, 80, 100, 125, 145, 200, 232, 250],
    'Tiempo_Ejecucion_s': [2610.81, 2613.92, 2517.80, 2497.83, 2521.60, 3069.62, 2473.91, 2482.68, 2520.78],
    'Rendimiento_GFLOPS': [141.46, 141.29, 146.68, 147.85, 146.46, 120.31, 149.28, 148.76, 146.51],
    'Eficiencia_Real'   : [78.94, 78.84, 81.85, 82.51, 81.73, 67.14, 83.30, 83.01, 81.76]
}
df_nb = pd.DataFrame(data_nb)


# Datos de la tabla "Rendimiento por Geometría de Malla" desde docs.md
data_malla = {
    'Malla'             : ['4x4', '2x8', '1x16'],
    'Tiempo_s'          : [2518.87, 2514.80, 2617.54],
    'Rendimiento_GFLOPS': [146.62, 146.86, 141.09],
    'Eficiencia_Real'   : [81.82, 81.95, 78.73]
}
df_malla = pd.DataFrame(data_malla)


print("DataFrame NB vs Rendimiento:")
print(df_nb)
print("\nDataFrame N vs Rendimiento:")
print(df_n)
print("\nDataFrame Malla vs Rendimiento:")
print(df_malla)







PATH_IMG  = "img/"

# https://icl.utk.edu/files/print/2021/hpl-sc21.pdf


# Configuración de colores profesionales
colors = {
    'primary': '#2E86AB',
    'secondary': '#A23B72',
    'accent': '#F18F01',
    'success': '#C73E1D',
    'dark': '#1A1A2E'
}

# N ---
fig, axs = plt.subplots(1, 2, figsize=(18, 6))

# Graficar N vs Rendimiento
axs[0].plot(df_n['Matriz_N'], df_n['Rendimiento_GFLOPS'], 'o-', lw=2.5, markersize=8, 
            color=colors['primary'], label='Rendimiento (GFLOPS)', markeredgecolor='white', markeredgewidth=1.5)

# Marcar el máximo
max_idx_perf = df_n['Rendimiento_GFLOPS'].idxmax()
max_n = df_n.loc[max_idx_perf, 'Matriz_N']
max_perf = df_n.loc[max_idx_perf, 'Rendimiento_GFLOPS']
axs[0].scatter(max_n, max_perf, s=200, c=colors['accent'], marker='*', zorder=5, 
            edgecolors='white', linewidths=2, label=f'Máximo: {max_perf:.2f} GFLOPS')
axs[0].annotate(f'Máximo\n{max_perf:.2f} GFLOPS\nN={max_n}', 
                xy=(max_n, max_perf), xytext=(max_n-15000, max_perf-5),
                fontsize=10, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor=colors['accent'], alpha=0.2),
                arrowprops=dict(arrowstyle='->', color=colors['accent'], lw=2))

axs[0].set_xlabel('Tamaño de Matriz (N)', fontsize=13, fontweight='semibold')
axs[0].set_ylabel('Rendimiento (GFLOPS)', fontsize=13, fontweight='semibold')
axs[0].set_title('Rendimiento vs Tamaño de Matriz (NB=232)', fontsize=15, fontweight='bold', pad=15)
axs[0].grid(True, alpha=0.3, linestyle='--')
axs[0].legend(fontsize=11, loc='lower right', framealpha=0.9)
axs[0].set_facecolor('#f8f9fa')

# Graficar eficiencia
axs[1].plot(df_n['Matriz_N'], df_n['Eficiencia_Real'], 's-', lw=2.5, markersize=8, 
            color=colors['secondary'], label='Eficiencia Real (%)', markeredgecolor='white', markeredgewidth=1.5)

# Marcar el máximo
max_idx_eff = df_n['Eficiencia_Real'].idxmax()
max_n_eff = df_n.loc[max_idx_eff, 'Matriz_N']
max_eff = df_n.loc[max_idx_eff, 'Eficiencia_Real']
axs[1].scatter(max_n_eff, max_eff, s=200, c=colors['accent'], marker='*', zorder=5, 
            edgecolors='white', linewidths=2, label=f'Máximo: {max_eff:.2f}%')
axs[1].annotate(f'Máximo\n{max_eff:.2f}%\nN={max_n_eff}', 
                xy=(max_n_eff, max_eff), xytext=(max_n_eff-15000, max_eff-2),
                fontsize=10, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor=colors['accent'], alpha=0.2),
                arrowprops=dict(arrowstyle='->', color=colors['accent'], lw=2))

axs[1].set_xlabel('Tamaño de Matriz (N)', fontsize=13, fontweight='semibold')
axs[1].set_ylabel('Eficiencia Real (%)', fontsize=13, fontweight='semibold')
axs[1].set_title('Eficiencia vs Tamaño de Matriz (NB=232)', fontsize=15, fontweight='bold', pad=15)
axs[1].grid(True, alpha=0.3, linestyle='--')
axs[1].legend(fontsize=11, loc='lower right', framealpha=0.9)
axs[1].set_facecolor('#f8f9fa')

plt.suptitle('Análisis de Escalabilidad: Variación del Tamaño de Matriz', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(PATH_IMG + 'n_vs_rendimiento.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.show()

# NB ---
fig, axs = plt.subplots(1, 2, figsize=(18, 6))

# Graficar NB vs Rendimiento
axs[0].plot(df_nb['Bloque_NB'], df_nb['Rendimiento_GFLOPS'], 'o-', lw=2.5, markersize=8, 
            color=colors['primary'], label='Rendimiento (GFLOPS)', markeredgecolor='white', markeredgewidth=1.5)

# Marcar el máximo
max_idx_nb_perf = df_nb['Rendimiento_GFLOPS'].idxmax()
max_nb = df_nb.loc[max_idx_nb_perf, 'Bloque_NB']
max_nb_perf = df_nb.loc[max_idx_nb_perf, 'Rendimiento_GFLOPS']
axs[0].scatter(max_nb, max_nb_perf, s=200, c=colors['accent'], marker='*', zorder=5, 
            edgecolors='white', linewidths=2, label=f'Máximo: {max_nb_perf:.2f} GFLOPS')
axs[0].annotate(f'Máximo\n{max_nb_perf:.2f} GFLOPS\nNB={max_nb}', 
                xy=(max_nb, max_nb_perf), xytext=(max_nb-30, max_nb_perf-5),
                fontsize=10, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor=colors['accent'], alpha=0.2),
                arrowprops=dict(arrowstyle='->', color=colors['accent'], lw=2))

# Marcar el mínimo (NB=145 que es impar y tiene mala performance)
min_idx_nb_perf = df_nb['Rendimiento_GFLOPS'].idxmin()
min_nb = df_nb.loc[min_idx_nb_perf, 'Bloque_NB']
min_nb_perf = df_nb.loc[min_idx_nb_perf, 'Rendimiento_GFLOPS']
axs[0].scatter(min_nb, min_nb_perf, s=150, c=colors['success'], marker='x', zorder=5, 
            linewidths=3, label=f'Mínimo: {min_nb_perf:.2f} GFLOPS')
axs[0].annotate(f'Mínimo\n{min_nb_perf:.2f} GFLOPS\nNB={min_nb} (impar)', 
                xy=(min_nb, min_nb_perf), xytext=(min_nb+20, min_nb_perf+5),
                fontsize=9, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor=colors['success'], alpha=0.2),
                arrowprops=dict(arrowstyle='->', color=colors['success'], lw=2))

axs[0].set_xlabel('Tamaño de Bloque (NB)', fontsize=13, fontweight='semibold')
axs[0].set_ylabel('Rendimiento (GFLOPS)', fontsize=13, fontweight='semibold')
axs[0].set_title('Rendimiento vs Tamaño de Bloque (N=82,128)', fontsize=15, fontweight='bold', pad=15)
axs[0].grid(True, alpha=0.3, linestyle='--')
axs[0].legend(fontsize=11, loc='lower right', framealpha=0.9)
axs[0].set_facecolor('#f8f9fa')

# Graficar eficiencia
axs[1].plot(df_nb['Bloque_NB'], df_nb['Eficiencia_Real'], 's-', lw=2.5, markersize=8, 
            color=colors['secondary'], label='Eficiencia Real (%)', markeredgecolor='white', markeredgewidth=1.5)

# Marcar el máximo
max_idx_nb_eff = df_nb['Eficiencia_Real'].idxmax()
max_nb_eff = df_nb.loc[max_idx_nb_eff, 'Bloque_NB']
max_nb_eff_val = df_nb.loc[max_idx_nb_eff, 'Eficiencia_Real']
axs[1].scatter(max_nb_eff, max_nb_eff_val, s=200, c=colors['accent'], marker='*', zorder=5, 
            edgecolors='white', linewidths=2, label=f'Máximo: {max_nb_eff_val:.2f}%')
axs[1].annotate(f'Máximo\n{max_nb_eff_val:.2f}%\nNB={max_nb_eff}', 
                xy=(max_nb_eff, max_nb_eff_val), xytext=(max_nb_eff-30, max_nb_eff_val-2),
                fontsize=10, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor=colors['accent'], alpha=0.2),
                arrowprops=dict(arrowstyle='->', color=colors['accent'], lw=2))

# Marcar el mínimo
min_idx_nb_eff = df_nb['Eficiencia_Real'].idxmin()
min_nb_eff = df_nb.loc[min_idx_nb_eff, 'Bloque_NB']
min_nb_eff_val = df_nb.loc[min_idx_nb_eff, 'Eficiencia_Real']
axs[1].scatter(min_nb_eff, min_nb_eff_val, s=150, c=colors['success'], marker='x', zorder=5, 
            linewidths=3, label=f'Mínimo: {min_nb_eff_val:.2f}%')
axs[1].annotate(f'Mínimo\n{min_nb_eff_val:.2f}%\nNB={min_nb_eff} (impar)', 
                xy=(min_nb_eff, min_nb_eff_val), xytext=(min_nb_eff+20, min_nb_eff_val+2),
                fontsize=9, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor=colors['success'], alpha=0.2),
                arrowprops=dict(arrowstyle='->', color=colors['success'], lw=2))

axs[1].set_xlabel('Tamaño de Bloque (NB)', fontsize=13, fontweight='semibold')
axs[1].set_ylabel('Eficiencia Real (%)', fontsize=13, fontweight='semibold')
axs[1].set_title('Eficiencia vs Tamaño de Bloque (N=82,128)', fontsize=15, fontweight='bold', pad=15)
axs[1].grid(True, alpha=0.3, linestyle='--')
axs[1].legend(fontsize=11, loc='lower right', framealpha=0.9)
axs[1].set_facecolor('#f8f9fa')

plt.suptitle('Análisis de Granularidad: Variación del Tamaño de Bloque', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(PATH_IMG + 'nb_vs_rendimiento.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.show()


print("\nGráficos generados exitosamente:")
print("- n_vs_rendimiento.png: Análisis de escalabilidad con tamaño de matriz")
print("- nb_vs_rendimiento.png: Análisis de granularidad con tamaño de bloque")
print("- malla_vs_rendimiento.png: Análisis de topología con geometría de malla")
