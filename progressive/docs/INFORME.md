Despliegue progresivo de SARSEG con Argo Rollouts: estrategias Canary y Blue Green

Jhoel Suarez

Ingeniería de Software

Universidad de Las Américas

Procesos de Software

Mónica Fernanda Sanchez Rosero

4 de diciembre de 2026

Prueba de progreso: despliegue progresivo en Kubernetes

<b>Repositorio público</b>

<link href="https://github.com/JOURT1/SARSEG-Kubernetes-P2/tree/main/progressive">https://github.com/JOURT1/SARSEG-Kubernetes-P2/tree/main/progressive</link>


## Contenido



## Introducción y objetivos


Esta prueba implementa y valida el despliegue progresivo de la web real de SARSEG mediante Argo Rollouts en Kubernetes. Se ejecutan dos estrategias sobre recursos Rollout independientes: Canary, con tráfico gradual, y Blue Green, con rutas active y preview. Se documentan versiones v1 y v2, aprobaciones humanas, un fallo funcional HTTP 503 y la recuperación de una revisión estable (JOURT1, 2026a, 2026b).

El trabajo se realizó localmente el 4 de diciembre de 2026. Se preservan 47 capturas directas de las interfaces oficiales de Argo Rollouts, Traefik, la aplicación SARSEG y GitHub. Las imágenes no son páginas creadas para representar registros. Los estados de Kubernetes y las respuestas HTTP originales se conservan por separado como respaldo de los resultados.

Objetivo general

Implementar, ejecutar y verificar las estrategias Canary y Blue Green para liberar nuevas versiones de SARSEG bajo control manual y restaurar una versión validada cuando se detecta un problema.

Objetivos específicos

Sustituir el controlador Deployment de la web de esta práctica por recursos Rollout; dividir el tráfico en incrementos del 20 %; introducir pausas temporizadas y de aprobación; identificar las versiones por imágenes distintas; validar active y preview; inducir una regresión real de la candidata; ejecutar Abort y Rollback; y comprobar la recuperación desde el navegador, el router y las mediciones HTTP.


## Matriz de cumplimiento de la consigna



**Tabla 1. Requisitos obligatorios y comprobaciones**


| Requisito | Implementación y validación |

|---|---|

| Rollout en vez de Deployment | Dos recursos Rollout: sarseg-canary y sarseg-bluegreen. Argo Rollouts administra sus ReplicaSets y Pods. |

| Canary en incrementos del 20 % | Pesos configurados y observados: 20, 40, 60, 80 y 100. TraefikService actualiza el reparto de tráfico. |

| Pausas entre etapas | Cada peso contiene una pausa de 60 s seguida de otra pausa indefinida. |

| Tiempo para validación manual | Se respetó la espera de 60 s por etapa. Después el avance exige aprobación humana. |

| Imágenes v1 y v2 diferentes | Etiquetas e IDs distintos; cabecera X-SARSEG-Version y distintivo visible en la web. |

| Promoción manual | Promote y confirmación Yes en el dashboard oficial. Se evitó PromoteFull. |

| Problema y rollback | Imagen funcionalmente defectuosa HTTP 503; Abort, Rollback a revisión validada y tráfico posterior correcto. |

| Canary y Blue Green | Ambas estrategias se ejecutaron. Blue Green conservó la versión activa al rechazar preview. |

| Entregables | Repositorio público, manifiestos, scripts, resultados originales y este informe con 47 capturas reales. |

Fuente: manifiestos de progressive/k8s, registros de progressive/docs/evidence y capturas de esta ejecución. La presencia de un Deployment para el router de soporte no cambia el tipo de controlador usado por la web de la práctica (JOURT1, 2026a, 2026b).


## Fundamento técnico y decisiones de diseño


Argo Rollouts agrega un controlador y recursos personalizados para dirigir una liberación mediante pasos y revisiones. El controlador crea y escala ReplicaSets, que mantienen grupos de Pods de una plantilla. La aplicación web de esta práctica se declara como Rollout; no se renombra un Deployment para aparentar el cumplimiento (Argo Project, 2026; Kubernetes, s. f.).

Canary permite observar una candidata sobre una fracción del tráfico antes de ampliar su alcance. En este laboratorio se configuraron los pesos 20, 40, 60, 80 y 100. Se combinó una espera de 60 segundos con una pausa sin duración: la primera aporta un período mínimo de observación y la segunda exige una decisión humana antes de avanzar (Argo Project, s. f.-b).

Se integró Traefik como router ponderado. Un TraefikService distribuye solicitudes entre los Services stable y preview; Argo Rollouts modifica sus pesos. Esta elección permite observar el reparto en el plano de tráfico y medir las respuestas por versión, sin deducir el porcentaje únicamente a partir de cuántos Pods existen (Argo Project, s. f.-f).

Blue Green usa un Service activo y uno de previsualización. Se valida la candidata a través de preview mientras active sigue apuntando a la revisión estable. La aprobación cambia el selector de active. El retardo de reducción de 60 segundos conserva la revisión anterior durante la propagación del cambio (Argo Project, s. f.-a).

Abort y Rollback cumplen funciones complementarias. Abort detiene la liberación y retira el tráfico de la candidata; la plantilla solicitada todavía puede contener la imagen incorrecta. Rollback restaura una revisión conocida. Se configuró una ventana de tres revisiones recientes para recuperar una plantilla anterior sin repetir la secuencia completa (Argo Project, s. f.-e; JOURT1, 2026b).


## Entorno, arquitectura y versiones


Se reutilizó el clúster kind sarseg-spinnaker sobre Docker Desktop, con Kubernetes v1.32.2. La nueva práctica reside en el namespace sarseg-rollouts; las actividades anteriores permanecen en sus carpetas y namespaces. La instalación del controlador y del plugin corresponde a la distribución oficial v1.10.2 (Argo Project, s. f.-d; Docker, s. f.).


**Tabla 2. Componentes y configuración efectiva**


| Componente | Configuración |

|---|---|

| Controlador / interfaz | Argo Rollouts v1.10.2; dashboard oficial local en 15000 |

| Tráfico | Traefik v3.8.0, proveedor Kubernetes CRD y TraefikService ponderado |

| Canary | 5 réplicas; stable y preview separados; maxUnavailable 0; maxSurge 100 % |

| Blue Green | 2 réplicas por versión; autoPromotionEnabled false; reducción de la revisión anterior después de 60 s |

| Contenedor web | Puerto 8080; requests CPU 25m y memoria 32Mi; limits CPU 250m y memoria 128Mi |

| Probes | Readiness y liveness mediante /readyz |

| Revisiones | Historial máximo de 6; ventana de rollback de 3 revisiones |

| Backend | API y PostgreSQL anteriores en sarseg-dev; alias DNS api en sarseg-rollouts |

| Exposición | Puertos en loopback; infraestructura local sin servicios cloud |

La ruta Canary entra por 15080 a Traefik y al servicio ponderado; desde ahí alcanza stable o preview y sus Pods. Las rutas Blue Green active y preview entran por 15081 y 15082 a entradas distintas de Traefik, y luego a sus Services. El dashboard del router usa 15090. No se usó un túnel directo a un Pod de la aplicación para demostrar cambios de Service (JOURT1, 2026b; Traefik Labs, 2026).

Las imágenes se derivan de sarseg-web:9984bc57, compilada anteriormente desde el proyecto privado real. Las liberaciones v1 y v2 conservan la web de SARSEG y añaden identificación de versión en la respuesta y en la interfaz. Sus diferencias son de identificación de liberación; no se les atribuyen nuevas funciones de negocio. El repositorio público no contiene el código privado ni credenciales.


**Tabla 3. Imágenes distintas verificadas mediante Docker**


| Imagen | Prefijo de ID SHA-256 |

|---|---|

| sarseg-progressive:v1 | 86f546af652635d0 |

| sarseg-progressive:v2 | be5cd303b7bd6206 |

| sarseg-progressive:v2-fallo-http503 | 6f13667ef1bc0019 |

Los identificadores completos están en images.json. La imagen de fallo funcional responde HTTP 200 a /readyz y HTTP 503 a la página principal. Esta separación demuestra por qué un Pod Ready no sustituye una prueba funcional. Una primera variante que no arrancó también quedó registrada como incidencia de preparación, con una etiqueta diferente.


## Protocolo de validación y operación manual


Primero se comprobó la línea base v1 en las tres rutas, con 500 solicitudes por ruta. Después se inició v2 en ambos Rollouts. Las tareas de Canary y Blue Green se intercalaron durante las pausas; las figuras se agrupan por estrategia para facilitar la lectura. El índice de capturas mantiene las fechas UTC originales y permite reconstruir el orden de toma (JOURT1, 2026a).

En Canary, para cada peso se comprobó el estado del Rollout, se abrió el servicio ponderado en Traefik y se enviaron 500 solicitudes HTTP independientes. Se contó la versión de la cabecera de respuesta y su estado HTTP. La muestra fue aceptada si todas las respuestas eran 200 y el porcentaje de v2 difería como máximo cinco puntos porcentuales del objetivo. La tolerancia se declara como criterio de la muestra, no como cambio del peso configurado.

Se respetó cada pausa temporizada de 60 segundos. Al llegar a la pausa indefinida, el operador pulsó Promote y confirmó Yes. Se evitó PromoteFull porque saltaría los controles intermedios. La quinta aprobación cerró la liberación de v2. El dashboard oficial muestra pasos, revisiones, Pods y controles de operación (Argo Project, s. f.-c).

En Blue Green se compararon active y preview antes de promover v2. Después se introdujo una candidata con error funcional, se comprobó que preview fallaba y que active seguía entregando la versión estable, y se rechazó la candidata. En Canary se restauró v1, se introdujo el mismo tipo de fallo al 20 %, se abortó la liberación y se restauró nuevamente la revisión estable.

Un monitor adicional consultó Canary y active de Blue Green durante la demostración, con una espera de 0,5 segundos entre ciclos y solicitudes secuenciales dentro de cada ciclo. El intervalo efectivo incluye el tiempo de respuesta. Su registro continuo complementa las muestras de 500 solicitudes; no representa una prueba de carga de producción ni garantiza que no hubiera una interrupción más corta que el muestreo.

La guía del repositorio contiene instrucciones exactas y scripts reproducibles. El arranque se repitió con las imágenes existentes y conservó los Rollouts saludables.


## Paso 1. Rollouts iniciales en el dashboard oficial


Se abrió el namespace sarseg-rollouts en Argo Rollouts v1.10.2. Las dos tarjetas corresponden a las estrategias Canary y Blue Green y presentan estado Healthy. Los controladores de la aplicación son recursos Rollout; sus revisiones y Pods aparecen dentro de cada tarjeta.


**Figura 1**

*Rollouts iniciales en el dashboard oficial*


![Rollouts iniciales en el dashboard oficial](evidence/screenshots/01-rollouts-inicial.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts



## Paso 2. Canary v1 estable y cinco réplicas


Se ingresó al detalle de sarseg-canary. La imagen sarseg-progressive:v1 está marcada como stable y dispone de cinco Pods. La secuencia visible contiene los pesos 20, 40, 60, 80 y 100, y dos pausas por peso: una de 60 segundos y otra de aprobación manual.


**Figura 2**

*Canary v1 estable y cinco réplicas*


![Canary v1 estable y cinco réplicas](evidence/screenshots/02-canary-v1-healthy.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 3. SARSEG v1 accesible por la ruta Canary


Se abrió la aplicación real desde el router local. El distintivo inferior identifica v1 y coincide con la cabecera HTTP de la respuesta. Esta versión conserva la interfaz de inicio de sesión de SARSEG. La prueba de línea base obtuvo 500 respuestas HTTP 200 de v1.


**Figura 3**

*SARSEG v1 accesible por la ruta Canary*


![SARSEG v1 accesible por la ruta Canary](evidence/screenshots/03-sarseg-v1.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15080/?ngsw-bypass=true



## Paso 4. Panel general de Traefik validado


Se verificaron las entradas separadas web, bgactive y bgpreview del router Traefik v3.8.0 y sus recursos HTTP. Esta captura se tomó al finalizar las validaciones; complementa las capturas de pesos obtenidas durante cada etapa y no representa una medición histórica del porcentaje de tráfico.


**Figura 4**

*Panel general de Traefik validado*


![Panel general de Traefik validado](evidence/screenshots/04-traefik-rutas.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15090/dashboard/



## Paso 5. Canary en 20 % y pausa temporizada


Se cambió la imagen de sarseg-canary a v2. Argo Rollouts creó la revisión candidata, conservó v1 como estable y se detuvo en el primer período de observación. El panel muestra Set Weight 20 y Actual Weight 20. No se utilizó PromoteFull.


**Figura 5**

*Canary en 20 % y pausa temporizada*


![Canary en 20 % y pausa temporizada](evidence/screenshots/06-canary-20-pausa.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 6. Router con pesos 80 % estable y 20 % candidata


Se abrió el detalle del TraefikService ponderado. El router presenta stable con peso 80 y preview con peso 20. Así se verifica el reparto en el plano de tráfico, además del estado del controlador. La muestra de 500 solicitudes recibió 401 respuestas de v1 y 99 de v2, todas HTTP 200.


**Figura 6**

*Router con pesos 80 % estable y 20 % candidata*


![Router con pesos 80 % estable y 20 % candidata](evidence/screenshots/07-traefik-80-20.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15090/dashboard/#/http/services/sarseg-rollouts-sarseg-canary-traffic@kubernetescrd



## Paso 7. Pausa indefinida para la aprobación manual


Después de los 60 segundos iniciales, el Rollout permaneció en el paso de pausa manual. El operador revisó los resultados antes de pulsar Promote. La pausa sin duración impide avanzar únicamente por transcurso del tiempo y deja abierta la validación manual.


**Figura 7**

*Pausa indefinida para la aprobación manual*


![Pausa indefinida para la aprobación manual](evidence/screenshots/10-canary-aprobacion-manual.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 8. Canary en 40 % después de la promoción


Se pulsó Promote y se confirmó Yes en el dashboard. El controlador avanzó a 40 % y volvió a pausar. La versión estable permaneció disponible. En esta etapa se observaron 301 respuestas de v1 y 199 de v2 en 500 solicitudes, sin errores HTTP.


**Figura 8**

*Canary en 40 % después de la promoción*


![Canary en 40 % después de la promoción](evidence/screenshots/12-canary-40.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 9. Traefik con pesos 60/40


El servicio ponderado confirmó 60 para stable y 40 para preview. La segunda comprobación enlaza la decisión manual con el cambio real de enrutamiento. Los pesos se actualizan por Argo Rollouts; el operador no modificó manualmente el TraefikService durante la demostración.


**Figura 9**

*Traefik con pesos 60/40*


![Traefik con pesos 60/40](evidence/screenshots/13-traefik-60-40.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15090/dashboard/#/http/services/sarseg-rollouts-sarseg-canary-traffic@kubernetescrd



## Paso 10. Canary en 60 % con nueva pausa


Tras completar la espera de 60 segundos y aprobar la pausa manual del 40 %, se alcanzó 60 %. El panel conserva las dos revisiones y muestra la candidata v2. La muestra correspondiente obtuvo exactamente 300 respuestas v2 y 200 respuestas v1, todas con estado 200.


**Figura 10**

*Canary en 60 % con nueva pausa*


![Canary en 60 % con nueva pausa](evidence/screenshots/16-canary-60.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 11. Canary en 80 % tras otra aprobación


Se respetó la pausa de observación del 60 % y se aprobó el siguiente avance. El Rollout alcanzó 80 %. Se midieron 401 respuestas de v2 y 99 de v1 en 500 solicitudes. La pequeña diferencia frente al porcentaje nominal pertenece a la muestra observada.


**Figura 11**

*Canary en 80 % tras otra aprobación*


![Canary en 80 % tras otra aprobación](evidence/screenshots/20-canary-80.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 12. Traefik con pesos 20/80


El servicio ponderado dejó 20 para stable y 80 para preview. Se verificaron simultáneamente los pesos y la disponibilidad de las revisiones. La versión anterior permaneció disponible para recuperar el tráfico si se detectaba un problema antes de completar la liberación.


**Figura 12**

*Traefik con pesos 20/80*


![Traefik con pesos 20/80](evidence/screenshots/21-traefik-20-80.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15090/dashboard/#/http/services/sarseg-rollouts-sarseg-canary-traffic@kubernetescrd



## Paso 13. Canary en 100 % antes de cerrar la liberación


La cuarta aprobación llevó todo el tráfico a v2. Se mantuvo la pausa de 60 segundos y la aprobación manual final. En las 500 solicitudes de esta etapa se recibieron 500 respuestas de v2 con estado 200. Todavía faltaba confirmar el cierre de la liberación.


**Figura 13**

*Canary en 100 % antes de cerrar la liberación*


![Canary en 100 % antes de cerrar la liberación](evidence/screenshots/25-canary-100-pausa.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 14. Traefik con peso 100 para la candidata


El router mostró stable 0 y preview 100 durante la última pausa. Esta captura demuestra que la transferencia completa de tráfico precedió al marcado definitivo de v2 como estable. La revisión anterior se conservó durante el período de reducción configurado.


**Figura 14**

*Traefik con peso 100 para la candidata*


![Traefik con peso 100 para la candidata](evidence/screenshots/26-traefik-0-100.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15090/dashboard/#/http/services/sarseg-rollouts-sarseg-canary-traffic@kubernetescrd



## Paso 15. v2 promovida como versión estable


Después de respetar la última pausa se pulsó Promote y Yes. El Rollout terminó en Healthy, con los 15 pasos completados y v2 marcada como stable. La liberación progresiva llegó a término mediante cinco aprobaciones manuales de los puntos de control.


**Figura 15**

*v2 promovida como versión estable*


![v2 promovida como versión estable](evidence/screenshots/29-canary-v2-liberada.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 16. Aplicación Canary entregando v2


Se volvió a abrir SARSEG en la ruta Canary y se comprobó el distintivo v2. La captura procede de la aplicación servida por Kubernetes. Las diferencias entre v1 y v2 de este laboratorio son de identificación de liberación; no se afirma haber añadido una nueva función de negocio.


**Figura 16**

*Aplicación Canary entregando v2*


![Aplicación Canary entregando v2](evidence/screenshots/30-sarseg-canary-v2.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15080/?ngsw-bypass=true



## Paso 17. Confirmación del retorno histórico a v1


Se seleccionó Rollback sobre la revisión conocida de v1 y se confirmó la acción. El número de revisión debe leerse en el dashboard porque cambia con cada actualización. La ventana de rollback permite recuperar una plantilla reciente sin repetir toda la secuencia de aprobación.


**Figura 17**

*Confirmación del retorno histórico a v1*


![Confirmación del retorno histórico a v1](evidence/screenshots/31-canary-rollback-v1-confirmacion.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 18. v1 restaurada después de liberar v2


El panel volvió a mostrar Healthy y la imagen v1 como estable. Esta acción demuestra la recuperación de una versión anterior ya validada. La comprobación HTTP posterior obtuvo 500 respuestas de v1 con estado 200 antes de introducir el fallo funcional.


**Figura 18**

*v1 restaurada después de liberar v2*


![v1 restaurada después de liberar v2](evidence/screenshots/32-canary-v1-restaurada.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 19. Candidata defectuosa limitada al 20 %


Con v1 estable se inició sarseg-progressive:v2-fallo-http503. Sus Pods responden correctamente a la probe /readyz, pero la página principal devuelve 503. El Rollout se mantuvo en 20 % y no se aprobó el avance a 40 %. La prueba representa un defecto funcional con contenedores listos.


**Figura 19**

*Candidata defectuosa limitada al 20 %*


![Candidata defectuosa limitada al 20 %](evidence/screenshots/33-canary-fallo-20.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 20. Peso objetivo del fallo: 80/20


Traefik mostró 80 para la versión estable y 20 para la candidata defectuosa. La primera muestra HTTP se tomó mientras se propagaba el cambio y detectó 58 errores 503 de 500 solicitudes; su 11,6 % observado no se presenta como si fuera exactamente el 20 % nominal.


**Figura 20**

*Peso objetivo del fallo: 80/20*


![Peso objetivo del fallo: 80/20](evidence/screenshots/34-traefik-fallo-80-20.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15090/dashboard/#/http/services/sarseg-rollouts-sarseg-canary-traffic@kubernetescrd



## Paso 21. Error HTTP 503 real en la página Canary


Al recargar la ruta Canary se recibió la respuesta real de la candidata: SARSEG v2-fallo con un error HTTP 503 inducido. La página fue servida por el contenedor defectuoso. No es una imagen dibujada ni un visor documental de registros.


**Figura 21**

*Error HTTP 503 real en la página Canary*


![Error HTTP 503 real en la página Canary](evidence/screenshots/35-canary-error-http503.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15080/?ngsw-bypass=true



## Paso 22. Abort solicitado por el operador


Al detectar la regresión se pulsó Abort en el dashboard y se mostró la confirmación Yes. Se detuvo la liberación antes de aumentar su alcance. Esta decisión es manual: el laboratorio no configura un AnalysisTemplate que tome automáticamente la decisión por la aplicación.


**Figura 22**

*Abort solicitado por el operador*


![Abort solicitado por el operador](evidence/screenshots/36-canary-abort-confirmacion.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 23. Canary abortado y tráfico candidato retirado


El Rollout quedó abortado, con peso candidato cero. El estado Degraded en este punto indica que la liberación solicitada no se completó; no significa que todos los usuarios continúen recibiendo la candidata. La especificación aún conservaba la imagen defectuosa y debía restaurarse.


**Figura 23**

*Canary abortado y tráfico candidato retirado*


![Canary abortado y tráfico candidato retirado](evidence/screenshots/37-canary-abortada.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 24. Traefik devuelve 100 % a la versión estable


La revisión final del router confirmó stable 100 y preview 0 después del rollback. La captura se actualizó al revisar la documentación, con v1 ya recuperada. Esta verificación complementa los registros HTTP originales y diferencia la retirada de tráfico de la restauración de la plantilla.


**Figura 24**

*Traefik devuelve 100 % a la versión estable*


![Traefik devuelve 100 % a la versión estable](evidence/screenshots/38-traefik-rollback-100-0.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15090/dashboard/#/http/services/sarseg-rollouts-sarseg-canary-traffic@kubernetescrd



## Paso 25. Rollback a la revisión estable validada


Se seleccionó Rollback sobre v1 y se confirmó Yes. Esta operación restauró la plantilla del contenedor y cerró el estado abortado. Se eligió una revisión conocida y comprobada, en lugar de asumir que cualquier revisión anterior era correcta.


**Figura 25**

*Rollback a la revisión estable validada*


![Rollback a la revisión estable validada](evidence/screenshots/39-canary-rollback-estable.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 26. Canary recuperado en estado Healthy


El dashboard confirmó la imagen v1 estable, Healthy y cinco réplicas disponibles. Los Pods de revisiones retiradas pueden aparecer temporalmente antes de reducirse. La verificación final de 500 solicitudes recibió únicamente v1 con estado HTTP 200.


**Figura 26**

*Canary recuperado en estado Healthy*


![Canary recuperado en estado Healthy](evidence/screenshots/40-canary-recuperada.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-canary



## Paso 27. SARSEG v1 responde después del rollback


La ruta Canary volvió a mostrar el inicio de sesión y el distintivo v1. La recuperación se comprobó tanto en el controlador como en el acceso real de la aplicación y en las muestras HTTP. La prueba termina con Canary sano sobre v1.


**Figura 27**

*SARSEG v1 responde después del rollback*


![SARSEG v1 responde después del rollback](evidence/screenshots/41-sarseg-v1-tras-rollback.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15080/?ngsw-bypass=true



## Paso 28. Línea base Blue Green en v1


Se abrió sarseg-bluegreen. La versión v1 aparecía como stable y active con dos Pods disponibles. El laboratorio mantuvo un Service activo y otro de previsualización. Las revisiones de preparación siguen visibles y por ello no se supone que la versión v1 deba tener siempre el número de revisión uno.


**Figura 28**

*Línea base Blue Green en v1*


![Línea base Blue Green en v1](evidence/screenshots/05-bluegreen-v1.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-bluegreen



## Paso 29. v2 en preview y v1 todavía activa


Al iniciar v2, el controlador creó los Pods candidatos y se detuvo en BlueGreenPause. La versión nueva quedó marcada preview y v1 continuó como active. El cambio de Service activo requería una promoción explícita porque autoPromotionEnabled se configuró en false.


**Figura 29**

*v2 en preview y v1 todavía activa*


![v2 en preview y v1 todavía activa](evidence/screenshots/08-bluegreen-preview-v2.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-bluegreen



## Paso 30. SARSEG v2 accesible solo por preview


Se abrió la entrada de previsualización y se comprobó el distintivo v2. Al mismo tiempo, la medición de la ruta active entregó 500 respuestas de v1 con estado 200 y preview entregó 500 respuestas de v2 con estado 200. La validación no exigió enviar usuarios activos a la candidata.


**Figura 30**

*SARSEG v2 accesible solo por preview*


![SARSEG v2 accesible solo por preview](evidence/screenshots/09-sarseg-v2-preview.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15082/?ngsw-bypass=true



## Paso 31. Promoción manual de Blue Green


Después de validar preview, se pulsó Promote y se confirmó Yes. El controlador cambió el selector del Service activo. La decisión se tomó desde la interfaz oficial. Se mantuvo un retardo de 60 segundos antes de reducir la revisión anterior.


**Figura 31**

*Promoción manual de Blue Green*


![Promoción manual de Blue Green](evidence/screenshots/11-bluegreen-promocion-manual.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-bluegreen



## Paso 32. v2 marcada como activa y estable


La revisión v2 recibió las marcas active y stable, y el Rollout terminó Healthy. Esta evidencia corresponde al cambio de Service de Blue Green, distinto de los pesos graduales usados en Canary. La versión anterior no se eliminó abruptamente durante la propagación.


**Figura 32**

*v2 marcada como activa y estable*


![v2 marcada como activa y estable](evidence/screenshots/14-bluegreen-v2-activa.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-bluegreen



## Paso 33. Ruta activa de Blue Green entregando v2


Se abrió la aplicación por la entrada active de Traefik y se observó el distintivo v2. Las solicitudes atraviesan el router y el Service actualizado; no se utilizó un port-forward fijado a un Pod antiguo para afirmar que el selector había cambiado.


**Figura 33**

*Ruta activa de Blue Green entregando v2*


![Ruta activa de Blue Green entregando v2](evidence/screenshots/15-sarseg-v2-activa.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15081/?ngsw-bypass=true



## Paso 34. Incidencia: primera candidata que no arrancó


La primera imagen preparada para inducir el fallo contenía una sintaxis Caddy inválida y sus Pods no quedaron listos. Esta captura registra la incidencia real. Blue Green mantuvo v2 activa. La imagen se corrigió y se añadió validación de configuración durante la compilación.


**Figura 34**

*Incidencia: primera candidata que no arrancó*


![Incidencia: primera candidata que no arrancó](evidence/screenshots/18-bluegreen-candidata-bloqueada.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-bluegreen



## Paso 35. Recuperación de la incidencia de arranque


Se seleccionó Rollback sobre la revisión estable v2 desde el dashboard. La captura incluye la confirmación. Esta recuperación pertenece al fallo de arranque anterior y se distingue de la prueba funcional HTTP 503 que se documenta a continuación.


**Figura 35**

*Recuperación de la incidencia de arranque*


![Recuperación de la incidencia de arranque](evidence/screenshots/19-bluegreen-rollback.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-bluegreen



## Paso 36. Error 503 en el preview funcional


La nueva imagen v2-fallo-http503 sí arrancó y quedó Ready, pero devolvió un error 503 en la página principal. La captura procede de la entrada preview. En la muestra de 200 solicitudes, preview falló 200 veces y active respondió 200 veces con v2 y estado 200.


**Figura 36**

*Error 503 en el preview funcional*


![Error 503 en el preview funcional](evidence/screenshots/22-bluegreen-error-http503.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15082/?ngsw-bypass=true



## Paso 37. Candidata Ready pendiente de decisión humana


El dashboard mostró los Pods de la candidata y el estado Paused, mientras v2 permaneció stable y active. El error de negocio simulado no fue detectado por la probe /readyz. Por eso fue necesaria la validación funcional del operador antes de decidir la promoción.


**Figura 37**

*Candidata Ready pendiente de decisión humana*


![Candidata Ready pendiente de decisión humana](evidence/screenshots/23-bluegreen-preview-fallida.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-bluegreen



## Paso 38. Rechazo manual de la candidata defectuosa


El operador eligió Abort y confirmó Yes después de comprobar el error de preview. La candidata no se promovió a active. Esta acción demuestra que la aprobación manual puede detener una versión técnicamente lista pero funcionalmente incorrecta.


**Figura 38**

*Rechazo manual de la candidata defectuosa*


![Rechazo manual de la candidata defectuosa](evidence/screenshots/24-bluegreen-abort-confirmacion.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-bluegreen



## Paso 39. Liberación abortada con v2 aún activa


El intento defectuoso quedó en estado abortado. La revisión v2 conservó las marcas active y stable y siguió atendiendo solicitudes. La imagen defectuosa todavía aparecía en la especificación del Rollout hasta que se restauró la revisión correcta.


**Figura 39**

*Liberación abortada con v2 aún activa*


![Liberación abortada con v2 aún activa](evidence/screenshots/27-bluegreen-abortada.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-bluegreen



## Paso 40. Blue Green restaurado a la revisión estable


Se ejecutó Rollback a v2 desde la revisión histórica validada. El Rollout volvió a Healthy y la ruta active continuó respondiendo correctamente. La muestra posterior confirmó 200 de 200 respuestas HTTP 200 de v2 en active y en preview.


**Figura 40**

*Blue Green restaurado a la revisión estable*


![Blue Green restaurado a la revisión estable](evidence/screenshots/28-bluegreen-recuperada.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-bluegreen



## Paso 41. Estado final de Blue Green sin candidata fallida activa


La captura final presenta v2 Healthy y las revisiones descartadas sin Pods. La prueba termina con dos réplicas de la versión activa. El historial permanece visible como evidencia de las actualizaciones, fallos y recuperaciones realizadas.


**Figura 41**

*Estado final de Blue Green sin candidata fallida activa*


![Estado final de Blue Green sin candidata fallida activa](evidence/screenshots/48-bluegreen-final.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts/rollout/sarseg-rollouts/sarseg-bluegreen



## Paso 42. Ambas estrategias terminan saludables


Se regresó al listado del dashboard. Canary y Blue Green aparecen Healthy; no hay Rollouts pausados o degradados. El estado final es Canary en v1 después del rollback y Blue Green en v2 después de rechazar su candidata defectuosa.


**Figura 42**

*Ambas estrategias terminan saludables*


![Ambas estrategias terminan saludables](evidence/screenshots/47-rollouts-finales.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15000/rollouts



## Paso 43. Implementación publicada en una rama separada


Se abrió la carpeta progressive en la rama codex/argo-rollouts-progresivo del repositorio público. La implementación se organizó por imágenes, manifiestos, plataforma y scripts. La captura fue tomada al publicar la implementación, antes de adjuntar la documentación final.


**Figura 43**

*Implementación publicada en una rama separada*


![Implementación publicada en una rama separada](evidence/screenshots/43-github-carpeta.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: https://github.com/JOURT1/SARSEG-Kubernetes-P2/tree/codex/argo-rollouts-progresivo/progressive



## Paso 44. Archivos Rollout publicados en GitHub


La carpeta k8s contiene canary-rollout.yml, bluegreen-rollout.yml y services-routing.yml. Se muestran los archivos en el sitio real de GitHub, sin utilizar una captura del contenido del código como sustituto de las evidencias de ejecución.


**Figura 44**

*Archivos Rollout publicados en GitHub*


![Archivos Rollout publicados en GitHub](evidence/screenshots/44-github-rollouts.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: https://github.com/JOURT1/SARSEG-Kubernetes-P2/tree/codex/argo-rollouts-progresivo/progressive/k8s



## Paso 45. Commits separados para implementar y corregir


Se revisó el historial de la rama. La definición de estrategias, el enrutamiento, la corrección de la imagen y la operación reproducible se conservaron en commits separados. Después se añadieron los registros, las capturas y este informe en sus propios commits.


**Figura 45**

*Commits separados para implementar y corregir*


![Commits separados para implementar y corregir](evidence/screenshots/45-github-commits.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: https://github.com/JOURT1/SARSEG-Kubernetes-P2/commits/codex/argo-rollouts-progresivo/



## Paso 46. Pull request de integración de la nueva práctica


Se abrió el pull request 12 con el alcance de Canary, Blue Green, validación y rollback. La captura corresponde a su etapa de borrador durante la preparación de la entrega. El estado definitivo debe consultarse en el enlace público, que conserva el historial de integración.


**Figura 46**

*Pull request de integración de la nueva práctica*


![Pull request de integración de la nueva práctica](evidence/screenshots/46-github-pull-request.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: https://github.com/JOURT1/SARSEG-Kubernetes-P2/pull/12



## Paso 47. Services reales del router después de recuperar la aplicación


El listado final de Traefik muestra los Services de ambas estrategias. Después del rollback, stable y preview de Canary pueden apuntar a los mismos cinco Pods. Sus conteos de endpoints no deben sumarse como si fueran Pods únicos; Kubernetes confirma cinco réplicas disponibles de la web Canary.


**Figura 47**

*Services reales del router después de recuperar la aplicación*


![Services reales del router después de recuperar la aplicación](evidence/screenshots/49-traefik-servicios-finales.jpg)


Nota. Captura propia del 4 de diciembre de 2026. Fuente: http://127.0.0.1:15090/dashboard/#/http/services



## Resultados medidos y contraste con la consigna



**Tabla 4. Distribución HTTP observada durante la liberación correcta**


| Objetivo v2 | v1 / 200 | v2 / 200 | v2 observado | Errores |

|---|---|---|---|---|

| 20 % | 401 | 99 | 19,8 % | 0 |

| 40 % | 301 | 199 | 39,8 % | 0 |

| 60 % | 200 | 300 | 60,0 % | 0 |

| 80 % | 99 | 401 | 80,2 % | 0 |

| 100 % | 0 | 500 | 100,0 % | 0 |

Cada fila contiene 500 solicitudes reales. Las cinco validaciones pasaron. La secuencia de pesos configurados fue exactamente 20, 40, 60, 80 y 100; las pequeñas diferencias de las muestras de 20, 40 y 80 % se conservan como resultados observados, sin redondearlas para aparentar un reparto perfecto (JOURT1, 2026a).


**Tabla 5. Validación de fallos y recuperación**


| Prueba | Resultado observado |

|---|---|

| Canary defectuoso al peso objetivo 20 % | 442 respuestas v1 / 200 y 58 respuestas candidata / 503 en la primera muestra de 500 |

| Canary después de Abort y Rollback | 500 respuestas v1 / 200; ninguna respuesta defectuosa |

| Blue Green candidata defectuosa | Preview: 200 respuestas 503; active: 200 respuestas v2 / 200 |

| Blue Green después de recuperar v2 | Active y preview: 200 respuestas v2 / 200 por ruta |

| Salud final del backend | Las tres rutas devolvieron HTTP 200 y status ready en /health/ready |

| Estado final de los Rollouts | Canary Healthy, 5 réplicas v1; Blue Green Healthy, 2 réplicas v2 |

El monitor registró 1.271 respuestas 200 en active de Blue Green y 1.132 respuestas 200 en Canary antes del fallo. En todo Canary hubo 1.259 respuestas 200 y 12 respuestas 503 de la prueba inducida. Las marcas temporales se conservan en el registro continuo.


## Incidencias, interpretación y límites


Durante la preparación, Traefik no cargó las rutas porque su cuenta de servicio carecía de lectura de ConfigMaps. Se corrigió el RBAC y se verificó la línea base de 500 respuestas 200 por ruta antes de iniciar la demostración validada. Esa incidencia no se presenta como una caída producida por una promoción correcta.

La primera imagen preparada para simular el fallo contenía una directiva Caddy inválida en una sola línea. Sus Pods no arrancaron; Blue Green mantuvo la revisión activa. Se restauró la revisión estable, se corrigió la sintaxis y se añadió validación de configuración al compilar. Después se ejecutó una prueba distinta con Pods Ready y HTTP 503 funcional. Las etiquetas y capturas permiten distinguir ambos casos.

La decisión de aborto se tomó manualmente. No se configuraron análisis automáticos, alarmas comerciales, un service mesh ni una reconciliación GitOps automática en esta nueva práctica. Los manifiestos y scripts se conservan en Git y la ejecución de Argo Rollouts controla las revisiones. Esta separación evita atribuir a la herramienta comportamientos que no se instalaron.

El ensayo comparte el backend SARSEG local anterior y utiliza un único nodo de desarrollo. No demuestra alta disponibilidad ante pérdida del nodo, migraciones de base de datos entre versiones ni compatibilidad de nuevas funciones de negocio. Sí demuestra el cambio gradual de tráfico, la revisión manual, el cambio active/preview y la recuperación real ante una candidata defectuosa.


## Conclusiones y guía para la demostración


Se cumplieron las siete condiciones obligatorias: recursos Rollout, incrementos Canary del 20 %, pausas, tiempo de validación, imágenes diferenciadas, promoción manual y rollback. También se ejecutó Blue Green, con separación de la candidata y la versión activa. La liberación correcta de v2 terminó en Healthy y los fallos posteriores se recuperaron mediante controles reales del dashboard.

Para exponer la práctica, abrir primero el listado oficial y explicar los dos Rollouts. En Canary, mostrar la secuencia de pesos y la combinación de pausa de 60 segundos con pausa manual. Contrastar las capturas de Argo y Traefik con la tabla de 500 solicitudes. Luego mostrar el error 503, Abort, el peso estable 100 y el Rollback a v1. En Blue Green, comparar preview con active y demostrar que una candidata defectuosa puede rechazarse sin cambiar la versión activa.

Los números de revisión son históricos y cambian al repetir el ejercicio. Antes de ejecutar un Rollback se debe identificar una revisión validada por su imagen y su resultado funcional. El estado final conservado para revisión es Canary v1 y Blue Green v2, ambos Healthy; las imágenes y revisiones descartadas permanecen en el historial.

La entrega reúne el repositorio público, 47 capturas originales, sus huellas de integridad, los registros HTTP y Kubernetes, la guía detallada de reproducción y este informe. Se conserva el nombre Jhoel Suarez. Se utiliza presentación estudiantil APA 7 y el logotipo institucional solicitado como adaptación de la carátula (American Psychological Association, s. f.-a, s. f.-b; Universidad de Las Américas, s. f.).


## Referencias


American Psychological Association. (s. f.-a). <i>Figure setup.</i> https://apastyle.apa.org/style-grammar-guidelines/tables-figures/figures

American Psychological Association. (s. f.-b). <i>Title page setup.</i> https://apastyle.apa.org/style-grammar-guidelines/paper-format/title-page

Argo Project. (2026). <i>Argo Rollouts</i> (Versión 1.10.2) [Software]. GitHub. https://github.com/argoproj/argo-rollouts/releases/tag/v1.10.2

Argo Project. (s. f.-a). <i>BlueGreen.</i> https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/

Argo Project. (s. f.-b). <i>Canary.</i> https://argo-rollouts.readthedocs.io/en/stable/features/canary/

Argo Project. (s. f.-c). <i>Dashboard.</i> https://argo-rollouts.readthedocs.io/en/stable/dashboard/

Argo Project. (s. f.-d). <i>Installation.</i> https://argo-rollouts.readthedocs.io/en/stable/installation/

Argo Project. (s. f.-e). <i>Rollback window.</i> https://argo-rollouts.readthedocs.io/en/stable/features/rollback/

Argo Project. (s. f.-f). <i>Traefik.</i> https://argo-rollouts.readthedocs.io/en/stable/features/traffic-management/traefik/

Docker. (s. f.). <i>Docker Desktop.</i> Docker Docs. https://docs.docker.com/desktop/

JOURT1. (2026a). <i>Evidencias de la prueba de despliegue progresivo SARSEG</i> [Conjunto de datos]. GitHub. https://github.com/JOURT1/SARSEG-Kubernetes-P2/tree/main/progressive/docs/evidence

JOURT1. (2026b). <i>SARSEG: Canary y Blue Green con Argo Rollouts</i> [Repositorio de código]. GitHub. https://github.com/JOURT1/SARSEG-Kubernetes-P2/tree/main/progressive

Kubernetes. (s. f.). <i>ReplicaSet.</i> https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/

Traefik Labs. (2026). <i>Traefik Proxy</i> (Versión 3.8.0) [Software]. GitHub. https://github.com/traefik/traefik/releases/tag/v3.8.0

Universidad de Las Américas. (s. f.). <i>Marca UDLA.</i> https://www.udla.edu.ec/la-udla/marca-udla/
