# Proyecto HPC virtualización

## Semana 1

- Se debe crear una virtualizacion de un HPC con N nodos
- En principio cada nodo va a tener el mismo sistema operativo.
- debe haber un nodo login que sea el punto de entrada para acceder a los nodos
- Se debe generar las Ips mediante DHCP
- El servidor DHPC debe estar en el nodo login.
- La comunicación entre nodos debe estar dada por MPI
- Los usuarios comunes no pueden tener SUDO pero deben poder ejecutar tareas en los nodos.


## Posibles requerimientos de competencia
- Algo para gestionar usuarios
- Algo para gestionar storage
- Algo para gestionar sistema de colas de trabajo (PBS, SLURM, etc.) (?)
- Algo para gestionar sistema de gestion de paquetes (Conda, Pip, etc.) (?)
- Configurar una red para que los equipos se conecten.


```bash
========================================================================================
                      ARQUITECTURA GENERAL DE UN CLÚSTER HPC     (A esto queremos llegar)
========================================================================================

     [ Red Corporativa / Internet ]
                   │
                   │ (Acceso SSH / HTTPS)
                   ▼
       ┌───────────────────────┐
       │     NODO MAESTRO      │ <─── (Orquestador / Slurm / Compilación)
       │    (Head / Login)     │
       └───────────────────────┘
           │               │
  ─────────┼───────────────┼──────────────────────────────────────────────────────────
  [RED 1]  │               │ ┌────────────────────────────────────────────────────────
           ▼               │ │ [RED 2] CANAL DE ALTA VELOCIDAD (10GbE / InfiniBand)
 ┌───────────────────┐     │ │ (Datos MPI y Acceso a Discos de Rendimiento)
 │ SWITCH GIGABIT    │     │ │
 │ (Administración)  │     │ │     ┌───────────────────────────────────┐
 └───────────────────┘     │ │     │     ALMACENAMIENTO COMPARTIDO     │
     │       │       │     │ │     │       (NFS / Lustre / BeeGFS)     │
     │       │       │     │ │     └───────────────────────────────────┘
     │       │       │     │ │                       ▲
     ▼       ▼       ▼     ▼ ▼                       │ (Montajes por Red)
 ┌───────────────────────────────────────────────────┼────────────────────────────────
 │              NODOS DE CÓMPUTO (Compute Nodes)     │
 │                                                   │
 │  ┌───────────────┐     ┌───────────────┐          │     ┌───────────────┐
 │  │    NODO 01    │     │    NODO 02    │   ...    │     │    NODO NN    │
 │  │ (CPUs / GPUs) │     │ (CPUs / GPUs) │          │     │ (CPUs / GPUs) │
 │  └───────────────┘     └───────────────┘          │     └───────────────┘
 │          ▲                    ▲                   │             ▲
 └──────────┼────────────────────┼───────────────────┼─────────────┼──────────────────
            └────────────────────┴───────────────────┴─────────────┘
               Comunicación Inter-Nodo (MPI - Mensajería en Paralelo)
========================================================================================
```
Los nodos se encuentran en la RED_1 mientras que la red que mueve los datos pesados 
se encuentra en la RED_2.


## Empezamos

Para armar un HPC paso a paso sin abrumarse, el secreto es **no intentar simular todo el clúster de golpe**. Si creas 4 o 5 máquinas virtuales a la vez, te vas a volver loco configurando IPs, llaves SSH y archivos de texto idénticos en cada una.

El camino ideal es el **enfoque incremental**: 
---

## Paso 1: Configurar la Red Virtual de Gestión (La base de todo)

Antes de crear cualquier máquina virtual, necesitas el terreno donde van a pisar.

* En `virt-manager`, ve a los detalles de la conexión y crea una **Red Virtual (Virtual Network)**.
* Nómbrala algo como `hpc-mgmt`.
* Asignale un direccionamiento privado (por ejemplo: `192.168.10.0/24`).
* **Importante:** Déjale el DHCP activado para este primer laboratorio, te ahorrará tiempo, pero asegúrate de que cuando las VMs tomen IP, las configures como estáticas (o hagas reservas por MAC) para que el nodo maestro siempre sepa dónde están los nodos de cómputo.

---

## Paso 2: Crear el "Nodo Maestro" (Tu base de operaciones)

Crea tu primera máquina virtual. Instala un Linux limpio orientado a servidores (Ubuntu Server o Rocky Linux/AlmaLinux son los estándares de la industria).

* Dale **2 tarjetas de red virtuales**:
1. Una conectada a la red por defecto de virt-manager (`NAT`) para que tenga salida a internet y puedas descargar paquetes.
2. Otra conectada a tu nueva red `hpc-mgmt` (por ejemplo, con la IP fija `192.168.10.1`).


* **¿Qué configuras aquí primero?**
* Actualiza el sistema.
* Configura el archivo `/etc/hosts` para que resuelva los nombres de los futuros nodos (ej: `192.168.10.1 master`, `192.168.10.11 nodo01`).



---

## Paso 3: Crear el "Nodo 01" y lograr el SSH sin contraseña

Crea la segunda máquina virtual (el primer nodo de cómputo). **Este nodo NO debe tener internet directo** (no le pongas la tarjeta NAT, solo ponle la tarjeta conectada a `hpc-mgmt`). Su IP será, por ejemplo, `192.168.10.11`.

Tu primer gran hito técnico/simulación será lograr esto:

* Generar una llave SSH en el *Nodo Maestro* (`ssh-keygen`).
* Pasarla al *Nodo 01* (`ssh-copy-id`).
* **La prueba de éxito:** Que desde el *Maestro* puedas escribir `ssh nodo01` y entres instantáneamente sin que te pida contraseña. En HPC, el software controla los nodos de forma automatizada a través de SSH, por lo que esto es mandatorio.

---

## Paso 4: Simular el Almacenamiento Compartido (NFS)

Para no complicarte creando una tercera máquina virtual solo para discos, **haz que el mismo Nodo Maestro actúe temporalmente como servidor de almacenamiento**.

* En el *Maestro*, instala el paquete `nfs-kernel-server` y comparte una carpeta (ej: `/home` o `/opt/hpc_shared`).
* En el *Nodo 01*, instala `nfs-common` y monta esa carpeta de red.
* **La prueba de éxito:** Entra al *Nodo 01*, crea un archivo de texto dentro de la carpeta montada, ve al *Maestro* y verifica que el archivo aparece ahí en tiempo real.

---

## Paso 5: Instalar el Orquestador (Slurm o OpenPBS)

Con el SSH listo y el almacenamiento compartido funcionando, ya puedes instalar el software que define a un HPC: el planificador de tareas. **Slurm** es el rey indiscutido hoy en día.

* Instalas el demon de control (`slurmctld`) en el *Maestro*.
* Instalas el demon de ejecución (`slurmd`) en el *Nodo 01*.
* Configuras el archivo `slurm.conf` (que debe ser exactamente idéntico en ambos equipos, por eso se suele guardar en la carpeta compartida por NFS).
* **La prueba de éxito final de la fase 1:** Desde el *Maestro*, ejecutas el comando `sinfo`. Deberías ver al `nodo01` en estado `idle` (libre), listo para recibir comandos.

---

# TODO

## (Semana 1)


## (Semana 3)

- Hablamos un poco de hasta donde se llegó en esta 2da semana.
- Se propuso evaluar las dificultades vistas durante estas semanas, básicamente ver donde podemos optimizar y automatizarnos
- Entre lo sugerido se menciono que estaría bueno hacer:
  - Crear y automatizarnos en crear scripts de testeo en todos los nodos, para verificar sus correctas configuraciones  o setear passwords
  - Optimizar/automatizar la instalación  de nodos creando (usar PXE)
  - Ver que pasa si tenemos  que agregar algo nuevo, por ejemplo un nuevo nodo, que se debería hacer
  - por ejemplo configurar todo con PXC, necesitarías DHCP y de ahí tendrías que configurar la red interna en etc/network/ y demás