# Inicio Auto DPs

Programa Python para automatizar la copia de los archivos `DP001G001.1.txt` a `DP015G001.1.txt`.

## Funcionalidad

- Valida que los 15 archivos de origen existan antes de copiar ninguno.
- Copia cada archivo a `backup/<año>/` con nombre `DPxxxG001.1.AAAAMMDD.txt`.
- Copia cada archivo a la carpeta de destino con su nombre original.
- Verifica que el contenido copiado coincide con el original.
- El 31 de diciembre prepara también la carpeta de backup del año siguiente.
- Registra el progreso y los errores en consola y en un archivo.
- Sobrescribe los archivos de destino y los backups del mismo día si ya existen.

## Requisitos

Python 3.9 o superior. No memerlukan dependencias externas.

## Uso

Ejecutar con las rutas predeterminadas del proceso original:

```bash
python inicio_auto_dps.py
```

Configurar otras rutas:

```bash
python inicio_auto_dps.py --source "Origen" --backup-root "Backup" --destination "Destino" --log-file "registro.log"
```

Simular el proceso sin crear carpetas ni copiar archivos:

```bash
python inicio_auto_dps.py --dry-run
```

Las rutas predeterminadas son:

- Origen: `\\192.168.192.101\Archivos de programa\GEINSA\GnxServer\FindeDia`
- Backup: `\\srvfile01\Departaments\Informatica\QuadresGenerals\Tancaments Diaris\Resum_Rayons\DPs\backup`
- Destino: `\\srvfile01\Departaments\Informatica\QuadresGenerals\Tancaments Diaris\Resum_Rayons\DPs`

El archivo de registro predeterminado es `inicio_auto_dps.log` en el directorio desde el que se ejecute el programa.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

Las pruebas usan carpetas temporales y no acceden a los servidores de red.

## Programación diaria

Se puede ejecutar automáticamente desde el Programador de tareas de Windows, por ejemplo:

```bash
python "C:\ruta\inicio_auto_dps.py" --log-file "C:\ruta\inicio_auto_dps.log"
```

El proceso termina con código `0` si todas las copias son correctas y código `1` si se produce un error.
