import pandas as pd
import re

PATH = "corridas/"

# 1. Cargar y limpiar telemetría de caracteres invisibles (\r)
with open(PATH+'telemetry.csv', 'r') as f:
    lines = [line.replace('\r', '').strip() for line in f if line.strip()]

with open(PATH+'telemetry_clean.csv', 'w') as f:
    f.write('\n'.join(lines))

df_telem = pd.read_csv(PATH+'telemetry_clean.csv')

# Sanitizar columnas numéricas
num_cols = ['Temp_nodo01', 'Temp_nodo02', 'Temp_nodo03', 
            'RAM_nodo01_MB', 'RAM_nodo02_MB', 'RAM_nodo03_MB', 
            'Power_nodo01_W', 'Power_nodo02_W', 'Power_nodo03_W']

for col in num_cols:
    df_telem[col] = pd.to_numeric(df_telem[col], errors='coerce').fillna(0)

# RAM Total combinada
df_telem['RAM_Total_MB'] = df_telem[['RAM_nodo01_MB', 'RAM_nodo02_MB', 'RAM_nodo03_MB']].sum(axis=1)

# Promedio de Temperatura y Potencia ignorando ceros (nodos que no respondieron)
def calc_valid_mean(df, cols):
    return df[cols].replace(0, pd.NA).mean(axis=1, skipna=True).fillna(0)

df_telem['Temp_Avg'] = calc_valid_mean(df_telem, ['Temp_nodo01', 'Temp_nodo02', 'Temp_nodo03'])
df_telem['Power_Total_W'] = df_telem[['Power_nodo01_W', 'Power_nodo02_W', 'Power_nodo03_W']].sum(axis=1)

# 2. Parsear resultados de HPL
hpl_results = []
pattern = re.compile(r"WR\S+\s+(\d+)\s+\d+\s+\d+\s+\d+\s+([\d\.]+)\s+([\d\.e\+]+)")

with open(PATH+'hpl_full_run.log', 'r') as f:
    for line in f:
        match = pattern.search(line)
        if match:
            hpl_results.append({
                'N': int(match.group(1)),
                'Time_s': float(match.group(2)),
                'GFLOPS': float(match.group(3))
            })

df_hpl = pd.DataFrame(hpl_results)

# 3. Asignación por umbrales de RAM esperados para cada N
# (Relaciona el pico de memoria consumida con la ejecución real del N)
summary_rows = []
total_samples = len(df_telem)

if total_samples > 0 and not df_hpl.empty:
    chunk_size = total_samples // len(df_hpl)
    
    for i, row in df_hpl.iterrows():
        # Segmentar la telemetría proporcionalmente según la secuencia de ejecución
        start_idx = i * chunk_size
        end_idx = (i + 1) * chunk_size if i < len(df_hpl) - 1 else total_samples
        
        sub_telem = df_telem.iloc[start_idx:end_idx]
        
        temp_max = sub_telem['Temp_Avg'].max()
        ram_max_gb = sub_telem['RAM_Total_MB'].max() / 1024.0
        power_avg = sub_telem['Power_Total_W'].mean()
        energy_kj = (power_avg * row['Time_s']) / 1000.0 if power_avg > 0 else 0.0

        summary_rows.append({
            'N': row['N'],
            'Time_s': row['Time_s'],
            'GFLOPS': row['GFLOPS'],
            'Temp_Max_C': round(temp_max, 1),
            'RAM_Max_GB': round(ram_max_gb, 2),
            'Power_Avg_W': round(power_avg, 1),
            'Energy_kJ': round(energy_kj, 2)
        })

df_summary = pd.DataFrame(summary_rows)

print("\n=== RESUMEN CONSOLIDADO POR N ===")
print(df_summary.to_string(index=False))
df_summary.to_csv(PATH+'hpl_telemetry_summary.csv', index=False)