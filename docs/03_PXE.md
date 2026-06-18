
# Instalación de Debian 13 por PXE (Tutorial Completo)

## Introducción: ¿Qué es PXE?

PXE (Preboot Execution Environment) es un mecanismo que permite iniciar una máquina a través de la red, sin necesidad de que tenga un sistema operativo previamente instalado en disco.

En lugar de arrancar desde un dispositivo local (como un disco, un USB o un CD), la máquina realiza un arranque de red utilizando la interfaz de red como medio de boot. Durante este proceso, el cliente PXE obtiene una dirección IP mediante DHCP y recibe instrucciones para descargar un bootloader y el entorno de arranque desde un servidor remoto.

El flujo general de arranque PXE es el siguiente:

```
Encendido del nodo
↓
Solicitud DHCP (obtiene IP y parámetros de arranque)
↓
Descarga de bootloader (pxelinux)
↓
Carga de kernel e initrd desde TFTP
↓
Ejecución del instalador del sistema operativo
```

A diferencia de los métodos tradicionales de instalación (ISO o dispositivos USB), PXE permite centralizar y automatizar completamente la instalación de sistemas operativos, lo cual lo hace especialmente adecuado para entornos con múltiples máquinas, como clusters HPC o infraestructuras de virtualización.

En este esquema, el servidor PXE cumple múltiples funciones:

* DHCP: asigna dirección IP y define el boot remoto
* TFTP: sirve archivos de arranque (bootloader, kernel, initrd)
* HTTP: distribuye configuraciones automatizadas (preseed)
* Gateway/NAT (opcional): permite a los nodos acceder a Internet durante la instalación

El uso de PXE permite:

* eliminar la necesidad de medios físicos de instalación
* desplegar múltiples nodos en paralelo
* automatizar completamente la instalación del sistema operativo
* mantener consistencia entre nodos

Este tutorial describe la configuración de un entorno PXE para instalar Debian 13 de forma automatizada en nodos sin sistema operativo.

## 1. Introducción

Al comenzar con PXE, el error conceptual más común es pensar que se utiliza una imagen ISO.

**Esto es incorrecto.**

PXE no utiliza imágenes ISO porque no monta medios físicos (CD/USB). En su lugar, carga directamente los componentes necesarios para iniciar el instalador:

```
kernel (vmlinuz)
+ initrd (initramfs)
+ instalador de Debian desde red
```

Esto permite iniciar una máquina completamente vacía y ejecutar una instalación remota.

## 2. Preparación del servidor PXE
---
El servidor PXE cumple varios roles:

* Servidor DHCP → asigna IP a los nodos
* Servidor TFTP → entrega bootloader y kernel
* Servidor HTTP → entrega archivos de instalación (preseed)

---
### 2.1 Crear estructura de TFTP

```bash
sudo mkdir -p /srv/tftp/pxelinux.cfg
```

Este directorio contendrá:

* Bootloader PXE
* Kernel e initrd
* Configuración de arranque

---
### 2.2 Instalar dependencias

```bash
sudo apt update
sudo apt install dnsmasq syslinux-common pxelinux tftp-hpa -y
```

Componentes:

* dnsmasq: DHCP + TFTP
* pxelinux: bootloader PXE
* syslinux: módulos necesarios

---
### 2.3 Copiar bootloader PXE

```bash
sudo cp /usr/lib/PXELINUX/pxelinux.0 /srv/tftp/
sudo cp /usr/lib/syslinux/modules/bios/* /srv/tftp/
```

Esto permite que los clientes descarguen el loader inicial.

---
## 3. Descarga del instalador de Debian

En PXE, **no se usa ISO**, sino el instalador netboot:

```bash
cd /srv/tftp

sudo wget https://deb.debian.org/debian/dists/trixie/main/installer-amd64/current/images/netboot/debian-installer/amd64/linux -O vmlinuz

sudo wget https://deb.debian.org/debian/dists/trixie/main/installer-amd64/current/images/netboot/debian-installer/amd64/initrd.gz
```

Descripción:

* `vmlinuz`: kernel
* `initrd.gz`: initramfs con el instalador

---
## 4. Configuración del menú PXE

```bash
sudo nano /srv/tftp/pxelinux.cfg/default
```

Contenido:

```text
DEFAULT install

LABEL install
    KERNEL vmlinuz
    APPEND initrd=initrd.gz auto=true priority=critical
    # mas adelante se modificará para incluir preseed
```

Esto indica al cliente:

* qué kernel ejecutar
* con qué parámetros iniciar

---
## 5. Configuración de DHCP y TFTP

```bash
sudo nano /etc/dnsmasq.conf
```

Configuración mínima funcional:

```ini
port=0

interface=enp7s0
bind-interfaces

dhcp-range=192.168.20.50,192.168.20.100,12h
dhcp-option=3,192.168.20.1
dhcp-option=6,1.1.1.1

dhcp-authoritative
dhcp-boot=pxelinux.0

enable-tftp
tftp-root=/srv/tftp
```

### Explicación

* `port=0`: desactiva DNS (evita conflictos)
* `dhcp-range`: rango IP de clientes
* `dhcp-option=3`: gateway
* `dhcp-option=6`: DNS
* `dhcp-boot`: archivo inicial de PXE
* `tftp-root`: ubicación de archivos PXE

---
⚠️ Importante: desactivar DHCP de libvirt

```bash
#En mi caso ya lo tenia desactivado pero es bueno asegurarse
virsh net-edit hpc-mgmt
```

Eliminar sección `<dhcp>` para evitar conflictos.

---
## 6. Habilitar salida a Internet (NAT)

Sin NAT, el instalador no puede acceder a mirrors de Debian.

```bash
sudo sysctl -w net.ipv4.ip_forward=1
sudo iptables -t nat -A POSTROUTING -o enp1s0 -j MASQUERADE
```

Esto permite que los nodos accedan a Internet a través del host.

---
## 7. Iniciar servicio PXE

```bash
sudo systemctl restart dnsmasq
```

---
## 8. Creación de máquina virtual PXE

```bash
virt-install \
  --name nodo01 \
  --memory 2048 \
  --vcpus 2 \
  --disk size=20 \
  --network network=hpc-mgmt \
  --pxe \
  --os-variant debian13
```

### Explicación

Se crea una máquina:

* sin sistema operativo
* con disco vacío
* que arranca desde red

---
## 9. Automatización con Preseed

Sin preseed, la instalación es interactiva.  
Con preseed, es completamente automatizada.

---
### 9.1 Crear archivo preseed

```bash
sudo nano /srv/tftp/preseed.cfg
```

Contenido final funcional:

```text
d-i debian-installer/locale string en_US
d-i keyboard-configuration/xkb-keymap select us

d-i netcfg/choose_interface select auto
d-i netcfg/get_hostname string nodo01
d-i netcfg/get_domain string local

d-i mirror/country string manual
d-i mirror/http/hostname string deb.debian.org
d-i mirror/http/directory string /debian

d-i passwd/root-login boolean false
d-i passwd/user-fullname string brian
d-i passwd/username string brian
d-i passwd/user-password password competenciahpc
d-i passwd/user-password-again password competenciahpc

## Particionado automático
d-i partman-auto/method string lvm
d-i partman-auto/choose_recipe select atomic

d-i partman-lvm/device_remove_lvm boolean true
d-i partman-md/device_remove_md boolean true
d-i partman-lvm/confirm boolean true
d-i partman-lvm/confirm_nooverwrite boolean true

d-i partman/confirm boolean true
d-i partman/confirm_nooverwrite boolean true
d-i partman/choose_partition select finish
d-i partman/confirm_write_new_label boolean true

## GRUB automático
d-i grub-installer/only_debian boolean true
d-i grub-installer/bootdev string /dev/vda

## Paquetes
tasksel tasksel/first multiselect standard, ssh-server

## Final
d-i finish-install/reboot_in_progress note
```

---
### 9.2 Servir preseed por HTTP

```bash
cd /srv/tftp
python3 -m http.server 8000
```

Disponible en:

```
http://192.168.20.1:8000/preseed.cfg
```

---
### 9.3 Integrar preseed al PXE

Editar:

```bash
sudo nano /srv/tftp/pxelinux.cfg/default
```

```text
#Reemplazar el append existente con:
APPEND initrd=initrd.gz auto=true priority=critical url=http://192.168.20.1:8000/preseed.cfg
```

---
## 10. Flujo completo final

Una vez configurado correctamente:

```
Encendido del nodo
    ↓
DHCP asigna IP
    ↓
Descarga pxelinux
    ↓
Carga kernel + initrd
    ↓
Descarga preseed
    ↓
Instalación automática
    ↓
Instalación de GRUB
    ↓
Reinicio
    ↓
Sistema operativo listo
    ↓
Acceso por SSH
```

---
## 11. Conclusión

El proceso PXE permite:

* instalar múltiples nodos sin intervención manual
* centralizar configuración
* eliminar dependencias de medios físicos

A diferencia de métodos tradicionales (ISO, clonación de discos), PXE escala correctamente en entornos HPC y clusters.

