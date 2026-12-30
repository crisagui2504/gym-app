# La VM de Azure (en pausa)

**Estado:** apagada. La suscripción de Azure se quedó sin créditos en diciembre de 2026 y se renueva en febrero de 2027. No hace falta para entrenar: el motor corre en [GitHub Actions](MOTOR_EN_LA_NUBE.md).

## Qué se perdió sin ella

| Qué | Ahora |
|---|---|
| Motor, datos y recordatorio | En la nube, con GitHub Actions |
| Dashboard en línea, abierto desde el celular | Solo en la laptop, con `GymTracker.bat` |
| Modo demo con cualquier tipo de entreno | La app usa el ejemplo que lleva adentro. Puede tardar hasta 30 s en darse cuenta de que la VM no responde |
| [Copias para otras personas](NUEVO_USUARIO.md) | Ya no dependen de la VM: corren gratis en Cloudflare + GitHub Actions |

## Cuando vuelvan los créditos

Primero decide si la necesitas. El motor y las copias para otras personas ya corren gratis sin ella; lo que recuperas es el dashboard en línea y la demo completa.

Si la prendes:

1. **Prende la VM y actualízala:**

   ```bash
   az vm start -g CRISLAPTOP_GROUP -n crislaptop
   ssh azureuser@20.150.209.104
   cd ~/gym && git pull && bash servidor/instalar_vm.sh
   ```

2. **Trae tu configuración actual.** La de la VM es de noviembre. En la VM:

   ```bash
   cd ~/gym/python-engine
   .venv/bin/python respaldo_semanal.py                              # debe decir "config: servidor"
   .venv/bin/python -c "import nutricion; nutricion.subir_meta()"    # metas con esa config
   ```

3. **Elige quién corre el motor.** Si corren los dos, la rutina no se duplica, pero los avisos sí.
   - **La nube (recomendado):** en la VM, `sudo systemctl disable --now gymtracker-motor.timer gymtracker-recordatorio.timer`.
   - **La VM:** en GitHub, Actions → Motor en la nube → ··· → **Disable workflow**, y borra el activador de `pedirMotor` en Apps Script.

> **Pendiente si se queda la nube:** el dashboard de la VM no sube a MySQL lo que guardas en Configuración; hoy solo lo hace el de la laptop (`_SINCRONIZAR_CONFIG` en `dashboard.py`). Habría que activarlo también ahí.

**Para apagarla** y que no gaste: `az vm deallocate -g CRISLAPTOP_GROUP -n crislaptop`.

## Qué hay en `servidor/`

| Archivo | Para qué | ¿Se usa hoy? |
|---|---|---|
| `despertador_google.gs` | El despertador de la nube | Sí |
| `armar_deploy.sh`, `armar_deploy_nutri.sh` | Arman lo que el CI sube a InfinityFree | Sí |
| `subir_ftp.sh` | Sube lo armado a InfinityFree, con reintentos y sin dejar la app a medias | Sí |
| `no_subir.txt` | Lo que `Construir app para subir.bat` nunca copia (`config.php`) | Sí |
| `instalar_vm.sh` | Instala o actualiza la VM: Python, servicios y HTTPS. Se puede repetir | Al volver la VM |
| `desplegar.sh` | Primera instalación desde la laptop: copia el `.env` y la config por SSH | Al volver la VM |
| `gymtracker-*.service`, `gymtracker-*.timer` | Motor, datos, recordatorio y dashboard como servicios | Al volver la VM |
| `Caddyfile` | HTTPS del dashboard, con un dominio gratis de sslip.io | Al volver la VM |
| `armar_persona.sh`, `publicar_persona.sh` | Compilan y publican las copias de otras personas en Cloudflare | Sí |

**Datos de la VM:** Ubuntu 24.04, 1 GB de RAM y 1 GB de swap. El dashboard queda en `https://20-150-209-104.sslip.io`. Se entra por SSH con llave (`~/.ssh/id_gymvm`), nunca con contraseña.
