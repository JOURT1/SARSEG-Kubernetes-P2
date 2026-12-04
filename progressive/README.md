# SARSEG: despliegue progresivo con Argo Rollouts

Prueba de progreso: **Canary y Blue Green**. Autor: **Jhoel Suarez**.
Ejecución y capturas: **4 de diciembre de 2026**, America/Guayaquil.

## Entregables

- [Informe PDF con carátula UDLA, procedimiento, resultados y capturas reales](output/pdf/Informe-SARSEG-Argo-Rollouts.pdf).
- [Informe en texto](docs/INFORME.md).
- [Índice de capturas originales](docs/evidence/screenshots.json).
- [Registros originales de las pruebas](docs/evidence/).
- [Canary Rollout](k8s/canary-rollout.yml), [Blue Green Rollout](k8s/bluegreen-rollout.yml) y [Services y rutas](k8s/services-routing.yml).
- Repositorio público: https://github.com/JOURT1/SARSEG-Kubernetes-P2/tree/main/progressive

Esta carpeta contiene la nueva práctica. Las carpetas anteriores de Spinnaker
y observabilidad se conservan como entregas independientes.

## Correspondencia con las condiciones obligatorias

| Condición | Implementación y evidencia |
|---|---|
| Recurso Rollout en vez de Deployment | `sarseg-canary` y `sarseg-bluegreen` son `argoproj.io/v1alpha1`, `kind: Rollout`. Sus ReplicaSets y Pods son gestionados por Argo Rollouts. |
| Canary con incrementos del 20 % | Pesos 20, 40, 60, 80 y 100; TraefikService ponderado, actualizado por Argo Rollouts. |
| Pausas entre etapas | Cada peso incluye una pausa de 60 s y una pausa indefinida de aprobación. |
| Tiempo para validar manualmente | Los 60 s se respetaron en la prueba; después el operador dispone de tiempo ilimitado hasta aprobar. |
| Imágenes diferenciadas | `sarseg-progressive:v1` y `sarseg-progressive:v2`, con identificadores distintos, etiqueta visible y cabecera HTTP `X-SARSEG-Version`. |
| Promoción manual | Botón **Promote**, confirmación **Yes**, en el dashboard oficial; también existe un script de operación sin promoción completa automática. |
| Rollback con problema simulado | Candidata `v2-fallo-http503`, error funcional 503, **Abort** y **Rollback** desde el dashboard; retorno verificado a v1 en Canary y a v2 estable en Blue Green. |

Blue Green emplea dos Services: **active** y **preview**. La candidata se
valida en preview antes del cambio manual de active. Sus cambios no se
reparten en porcentajes: el reparto gradual corresponde a Canary.

## Entorno real utilizado

| Componente | Valor |
|---|---|
| Docker Desktop / Engine | Engine 28.1.1, contenedores Linux |
| Clúster existente | kind `sarseg-spinnaker`; Kubernetes v1.32.2 |
| Namespace de la práctica | `sarseg-rollouts` |
| Controlador y CLI Argo Rollouts | v1.10.2 |
| Router de tráfico | Traefik v3.8.0, proveedor Kubernetes CRD |
| Réplicas | Canary 5; Blue Green 2 por versión |
| Recursos por contenedor web | Requests CPU 25m / RAM 32Mi; limits CPU 250m / RAM 128Mi |
| Salud | `/readyz`, con probes de disponibilidad y vida |
| Backend SARSEG | API y PostgreSQL existentes en `sarseg-dev`; alias DNS `api` en el namespace nuevo |
| Acceso | Solo `127.0.0.1`, sin servicios cloud ni exposición pública del clúster |

El único Deployment de la carpeta de soporte es el **router Traefik**. La
aplicación web de esta práctica se ejecuta mediante los dos recursos Rollout.
El backend compartido corresponde al laboratorio anterior; esta prueba
actualiza las versiones de la web SARSEG.

Los archivos y descargas oficiales están fijados en [versions.json](versions.json).
El instalador comprueba sus huellas SHA-256. Las imágenes de SARSEG se derivan
de `sarseg-web:9984bc57`, compilada anteriormente desde el proyecto privado
original. Las diferencias v1/v2 son identificadores de liberación, cabecera y
distintivo de versión; no se presenta la v2 como una funcionalidad de negocio
nueva. El código privado y las credenciales no se publican.

## Direcciones locales

| Panel o aplicación | Dirección |
|---|---|
| Dashboard oficial Argo Rollouts | http://127.0.0.1:15000/rollouts |
| Aplicación Canary | http://127.0.0.1:15080/?ngsw-bypass=true |
| Blue Green active | http://127.0.0.1:15081/?ngsw-bypass=true |
| Blue Green preview | http://127.0.0.1:15082/?ngsw-bypass=true |
| Dashboard oficial Traefik | http://127.0.0.1:15090/dashboard/ |

Las tres rutas de aplicación pasan por Traefik. Los puertos active y preview
son entradas diferentes del mismo router. No se usan túneles fijados a un
Pod de la aplicación para demostrar el cambio de Service, porque un túnel
así podría seguir mostrando el Pod antiguo después de una promoción.

## Preparación reproducible

1. Abrir Docker Desktop en modo Linux.
2. Disponer del clúster `kind-sarseg-spinnaker`, del backend SARSEG anterior y
   de la imagen local `sarseg-web:9984bc57`. Si no existen, preparar primero
   el laboratorio de [Spinnaker](../spinnaker/README.md). La compilación del
   proyecto completo requiere acceso autorizado a su repositorio privado.
3. Tener PowerShell 7, Docker, kubectl, Python y `.tools/kind.exe`.
4. Instalar las dependencias documentales si se generará el PDF:

```powershell
python -m pip install -r progressive/requirements.txt
```

5. Desde la raíz del repositorio:

```powershell
.\progressive\scripts\Start-Progressive.ps1
```

Si las tres imágenes ya están compiladas:

```powershell
.\progressive\scripts\Start-Progressive.ps1 -SkipBuild
```

El script instala las CRD, el controlador oficial y el router; carga las
imágenes en kind y abre los paneles en loopback. No restablece la versión de
un Rollout que ya exista. Para comenzar conscientemente otra demostración
en v1, añadir `-ResetV1` y esperar que ambos Rollouts queden Healthy.

## Recorrido Canary, paso por paso

1. Abrir Argo Rollouts, namespace `sarseg-rollouts`, tarjeta `sarseg-canary`.
2. Confirmar imagen v1, cinco Pods disponibles y estado **Healthy**.
3. Abrir la aplicación Canary y verificar su distintivo v1.
4. Registrar la línea base:

```powershell
python progressive/scripts/evidence.py 00-baseline --expected 0
```

5. Iniciar la nueva versión:

```powershell
.\progressive\scripts\Operate-Release.ps1 -Strategy Canary -Action ReleaseV2
```

6. Esperar la pausa de 20 %. Confirmar en Traefik el servicio ponderado
   `sarseg-rollouts-sarseg-canary-traffic@kubernetescrd`: stable 80, preview 20.
7. Medir el tráfico real:

```powershell
python progressive/scripts/evidence.py 10-canary-20 --expected 20
```

8. Esperar los 60 segundos. El paso pasa de pausa temporizada a pausa manual.
9. Pulsar **Promote** y luego **Yes**. No usar **PromoteFull**, que omitiría
   etapas y validaciones. El equivalente por consola es:

```powershell
.\progressive\scripts\Operate-Release.ps1 -Strategy Canary -Action Promote
```

10. Repetir la validación y promoción en **40 %, 60 %, 80 % y 100 %**. En cada
    etapa deben cumplirse los 60 segundos y la aprobación manual posterior.

```powershell
python progressive/scripts/evidence.py 11-canary-40 --expected 40
python progressive/scripts/evidence.py 12-canary-60 --expected 60
python progressive/scripts/evidence.py 13-canary-80 --expected 80
python progressive/scripts/evidence.py 14-canary-100 --expected 100
```

Estos comandos se ejecutan **en sus respectivas etapas**, entre las
promociones; no deben ejecutarse todos seguidos en un mismo porcentaje.
El script Promote rechaza una aprobación mientras está activa la pausa de
60 segundos. La quinta aprobación cierra la liberación y deja v2 estable.

## Recorrido Blue Green

1. Abrir la tarjeta `sarseg-bluegreen`, inicialmente v1 Healthy.
2. Verificar active y preview en las direcciones de la tabla anterior.
3. Iniciar la candidata:

```powershell
.\progressive\scripts\Operate-Release.ps1 -Strategy BlueGreen -Action ReleaseV2
```

4. Esperar estado **Paused**. Confirmar v1 con etiquetas stable/active y v2
   con etiqueta preview. `autoPromotionEnabled: false` impide el cambio
   automático. En Blue Green no hay un avance automático por tiempo.
5. Validar que active continúa en v1 y preview muestra v2. Probar la web,
   revisar la salud del backend y verificar que los Pods estén Ready.
6. Pulsar **Promote** y confirmar **Yes**. Alternativamente:

```powershell
.\progressive\scripts\Operate-Release.ps1 -Strategy BlueGreen -Action Promote
```

7. Comprobar que active ahora entrega v2. La versión anterior permanece
   durante 60 segundos antes de reducir sus réplicas; ese período da tiempo
   a propagar el cambio de Service.

## Fallo y rollback: acciones diferentes

**Abort** detiene una liberación en curso y devuelve el tráfico a la revisión
estable. La especificación todavía puede conservar la imagen defectuosa y
el Rollout puede aparecer Degraded. **Rollback/undo** restaura la plantilla
de una revisión conocida; después debe verificarse el estado Healthy y el
tráfico real. En esta práctica se demostraron ambas acciones.

### Canary con fallo

1. Tras validar v2, se demostró un retorno manual a v1 desde la revisión
   histórica conocida. Los números de revisión cambian en cada repetición:
   deben leerse en el dashboard, no copiarse sin comprobarlos.
2. Con v1 estable, iniciar la imagen defectuosa:

```powershell
.\progressive\scripts\Operate-Release.ps1 -Strategy Canary -Action Fault
```

3. El contenedor responde 200 en `/readyz`, pero 503 en la página principal.
   Esto simula una regresión funcional que las probes de vida no detectan.
4. Mantener el peso inicial de 20 % y observar el error real. Registrar:

```powershell
python progressive/scripts/evidence.py 30-canary-fault-20
```

5. Pulsar **Abort**, confirmar **Yes** y verificar en Traefik stable 100,
   preview 0. También puede hacerse con `-Action Abort`.
6. Pulsar **Rollback** en la revisión validada de v1 y confirmar. El
   equivalente por consola exige indicar esa revisión:

```powershell
.\progressive\scripts\Operate-Release.ps1 -Strategy Canary -Action Rollback -Revision NUMERO_VALIDADO
python progressive/scripts/evidence.py 31-canary-recovered --expected 0
```

`NUMERO_VALIDADO` debe reemplazarse por el número que muestre el dashboard.
La ventana de rollback de tres revisiones permite restaurar una revisión
reciente sin repetir toda la secuencia de liberación.

### Blue Green con fallo

1. Con v2 estable y activa, ejecutar `-Strategy BlueGreen -Action Fault`.
2. Probar **preview**: el error funcional 503 debe aparecer ahí. **Active**
   debe continuar respondiendo 200 con v2.
3. Rechazar la candidata: **Abort**, confirmación **Yes**.
4. Restaurar la revisión estable v2 mediante **Rollback** y verificar
   Healthy. No promover una candidata cuyo preview falla.

## Resultados medidos en esta ejecución

| Peso v2 | Solicitudes | v1 / HTTP 200 | v2 / HTTP 200 | v2 observado |
|---|---:|---:|---:|---:|
| 20 % | 500 | 401 | 99 | 19,8 % |
| 40 % | 500 | 301 | 199 | 39,8 % |
| 60 % | 500 | 200 | 300 | 60,0 % |
| 80 % | 500 | 99 | 401 | 80,2 % |
| 100 % | 500 | 0 | 500 | 100,0 % |

La muestra inicial del Canary defectuoso detectó **58 respuestas 503** y
442 respuestas 200. Se tomó durante la propagación inicial de la candidata:
su 11,6 % observado no se presenta como si fuera exactamente el 20 %
configurado. El dashboard y Traefik documentan el peso objetivo de 20 %.
Después del rollback, 500/500 solicitudes entregaron v1 con HTTP 200.

Blue Green: 200/200 respuestas 503 en preview durante la prueba de fallo,
mientras active mantuvo 200/200 respuestas 200 de v2. El monitor continuo
registró **1.271 respuestas 200 de la ruta activa Blue Green**, sin errores;
Canary tuvo **1.132 respuestas 200 antes del fallo inducido**. Son muestras
locales, no una afirmación de disponibilidad absoluta.

Se conservan también dos incidencias de preparación: falta de lectura de
ConfigMaps en Traefik y una primera imagen de fallo con sintaxis Caddy
inválida. Se corrigieron antes de validar el error funcional 503. La imagen
ahora valida su configuración al compilar. Las capturas de la candidata que
no arrancó se identifican como tal y no se mezclan con las del fallo 503.

## Evidencias y autenticidad

Las capturas se tomaron directamente en Argo Rollouts, Traefik, SARSEG y GitHub. No se utilizan páginas creadas para representar
registros ni se presentan capturas de código como prueba del despliegue.
El índice registra origen, fecha UTC y SHA-256. Los JSON conservan las
respuestas reales de Kubernetes y de las solicitudes HTTP. No contienen
credenciales.

## Referencias principales

- [Instalación oficial de Argo Rollouts](https://argo-rollouts.readthedocs.io/en/stable/installation/).
- [Canary y pausas](https://argo-rollouts.readthedocs.io/en/stable/features/canary/).
- [Blue Green](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/).
- [Integración Traefik y tráfico ponderado](https://argo-rollouts.readthedocs.io/en/stable/features/traffic-management/traefik/).
- [Rollback window](https://argo-rollouts.readthedocs.io/en/stable/features/rollback/).
- [Dashboard oficial](https://argo-rollouts.readthedocs.io/en/stable/dashboard/).
