# Evidencias originales de Argo Rollouts

Fecha local: **4 de diciembre de 2026**, America/Guayaquil. Las marcas UTC
permiten reconstruir la secuencia real. Autor del informe: **Jhoel Suarez**.

## Capturas directas

`screenshots/` conserva **47 imágenes originales**, sin recortar ni modificar
su contenido. Proceden de Argo Rollouts, Traefik, SARSEG y GitHub.
`screenshots.json` registra el orden didáctico, descripción, origen, fecha y
SHA-256. El número de archivo corresponde al orden de toma, no al de las
figuras del informe. Las tomas descartadas durante la revisión de calidad no forman parte de la entrega.

No se incluyen capturas generadas a partir de registros, reconstrucciones de
paneles, ejemplos de posibles pantallas ni capturas de código como prueba.
Las versiones que fallan se identifican en la descripción correspondiente.

## Mediciones HTTP y estados Kubernetes

| Archivo | Contenido |
|---|---|
| `00-baseline.json` | 500 solicitudes por ruta antes de liberar v2 |
| `10-canary-20.json` a `14-canary-100.json` | Distribución v1/v2 y estado real del router y Rollout en cada peso |
| `15-canary-rollback-v1.json` | Retorno manual a v1 después de liberar v2 |
| `19-bluegreen-startup-failure.json` | Primera imagen defectuosa que no arrancó; active preservado |
| `20-bluegreen-fault-preview.json` | Preview HTTP 503 con Pods Ready; active v2 / 200 |
| `21-bluegreen-recovered.json` | Blue Green restaurado a v2 estable |
| `30-canary-fault-20.json` | Detección real del error funcional durante la propagación inicial |
| `31-canary-recovered.json` | 500 respuestas v1 / 200 después de Abort y Rollback |
| `continuity.jsonl` | Monitor real de Canary y active Blue Green durante la demostración |
| `continuity-summary.json` | Conteos derivados del monitor, con período e intervalo declarados |
| `images.json` | Identificadores distintos de las imágenes locales usadas |
| `final-validation.json` | Auditoría final de recursos y resultados contra la consigna |

Cada muestra incluye la respuesta original de la API Kubernetes para
Rollouts, ReplicaSets, Pods, Services, TraefikServices y eventos; además
incluye conteos HTTP, versiones observadas y latencia p95 de la muestra.
El script `evidence.py` realiza solicitudes reales a través de Traefik.

La muestra del Canary defectuoso obtuvo 58 errores 503 de 500 solicitudes
(11,6 %) mientras se propagaba el cambio. El objetivo configurado era 20 %;
el dato observado se conserva sin redondearlo para que parezca exacto.

Las capturas de GitHub se tomaron durante la publicación de la implementación,
cuando el pull request estaba en borrador. Los commits de documentación y el
estado final del pull request se consultan en el repositorio público.

`SHA256SUMS.txt` se calcula sobre los archivos preservados con finales de
línea LF. Las contraseñas, tokens y código privado quedan fuera de Git.
