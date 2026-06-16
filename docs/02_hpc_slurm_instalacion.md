
Nos vamos a basar en el siguiente tutorial
https://jackyko1991.github.io/journal/Cluster-Setup-3.html
el mismo esta desactualizado pero tiene los pasos básico a seguir, cuestion de adaptarlos a lo mas nuevo.

1 - Iniciar sesión en el nodo maestro
2 - Asignamos nombres a los nodos (esto ya fue hecho):
```bash
<ip addr of master> master
<ip addr of node 1> nodo01
<ip addr of node 2> nodo02
...
```
3- Instalar paquete de SLURM 
```bash
sudo apt install slurm-wlm -y
```

4- Copiar y editar archivo de configuración predeterminado de Slurm:
```bash
cd /etc/slurm

sudo cp /usr/share/doc/slurm-client/examples/slurm.conf.simple  .

sudo mv slurm.conf.simple slurm.conf

sudo vim slurm.conf
```

5 - Editar tu /etc/slurm/slurm.conf y asegurarte de que refleje esto
```bash
# Acá definimos el nombre del cluster
ClusterName=clusterHPC_brian

# Acá definimos el nodo maestro
SlurmctldHost=hpc-login-node

# Acá definimos los nodos (Poner RealMemory=2000 un poco mas chico de lo que realmente es para darle espacio al sistema)
# una porquería, te corta en tipo 1970 slurm es re jodido, poner 1900 a ver si pasa o no, chusmear el sinfo si esta en estado idle
NodeName=nodo0[1-2] CPUs=2 RealMemory=1900 state=UNKNOWN

# Acá definimos la particion
PartitionName=debug Nodes=nodo0[1-2] Default=YES MaxTime=INFINITE State=UP

```

6- Configuración de Cgroups (en todos los nodos)
```bash
#crear el archivo /etc/slurm/cgroup.conf
sudo mkdir -p /etc/slurm
sudo tee /etc/slurm/cgroup.conf <<EOF
[Manager]
DefaultLimitNOFILE=1048576
DefaultLimitNPROC=infinity
DefaultTasksMax=infinity
EOF
```


7 - Copiamos los archivos de configuración a los nodos de cómputo
Es una porquería, hay que copiar primero en alguna carpeta que no necesite sudo y después acceder a cada nodo y copiar desde ahi a la carpeta donde debe estar la configuración.

Se podria hacer directo con scp/pdcp pero linux le tiene miedo al exito.

```bash
# Copiamos el archivo de configuración de slurm
pdcp -w nodo0[1-2] /etc/slurm/slurm.conf ~
#luego acceso a cada nodo y ejecutar:
sudo mv ~/slurm.conf /etc/slurm/slurm.conf


# y lo mismo:
pdcp -w nodo0[1-2] /etc/slurm/cgroup.conf ~
#luego acceso a cada nodo y ejecutar:
sudo mv ~/cgroup.conf /etc/slurm/cgroup.conf

```

8 -  Crear directorios y dar permiso.
```bash
# En el maestro:
sudo mkdir -p /var/spool/slurmctld /var/spool/slurmd /var/log/slurm
sudo chown -R slurm:slurm /var/spool/slurmctld /var/spool/slurmd /var/log/slurm

# En los nodos de cómputo vía pdsh:
pdsh -w nodo0[1-2] "sudo mkdir -p /var/spool/slurmctld /var/spool/slurmd /var/log/slurm && sudo chown -R slurm:slurm /var/spool/slurmctld /var/spool/slurmd /var/log/slurm"
```

9 - Reiniciar los servicios en todos los nodos

```bash
# En el Maestro (Solo corre slurmctld)
sudo systemctl restart slurmctld

# En los Nodos de Cómputo (Solo corre slurmd)
pdsh -w nodo0[1-2] "sudo systemctl restart slurmd"
```

10 - Chequeamos
```bash
sinfo
# debe devolver lo siguiente!!!! si devuelve otra cosa la cagamos! el pu%& munge puede que no este andando bien
#PARTITION AVAIL  TIMELIMIT  NODES  STATE NODELIST
#debug*       up   infinite      2   idle nodo[01-02]
```
> ### ⚠️⚠️⚠️ NOTA: Si el cluster no levanta y se clava en `unk*`, `inval` o `drain`, revisar estos 3 puntos críticos:
>
> * **Sincronización de Relojes (Error 1970 en MUNGE):** Si los nodos difieren por más de 5 minutos con el maestro, MUNGE invalida las credenciales. Forzar la hora en simultáneo en los nodos con:
> `AHORA=$(date +"%Y-%m-%d %H:%M:%S") && pdsh -w nodo0[1-2] "sudo date -s \"$AHORA\""`
> * **Límite de RAM Real (Estado `inval`):** Slurm rechaza nodos si su RAM real disponible es menor a la configurada. Si el sistema operativo consume memoria y el nodo reporta 1973 MB, el parámetro en `slurm.conf` debe ser menor (ej: `RealMemory=1900`), nunca justo ni mayor (ej: `2000`).
> * **Sincronía de Archivos y Caché (Estado `drain`):** El archivo `slurm.conf` debe ser idéntico bit a bit en todo el cluster para que coincida su Hash (usar `pdcp`). Si el error persiste, borrar la caché del maestro en frío con `sudo rm -rf /var/spool/slurmctld/*`, reiniciar servicios y aplicar `sudo scontrol update NodeName=nodo0[1-2] State=RESUME`.
> 

