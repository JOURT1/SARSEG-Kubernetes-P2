"""Student APA report using only original screenshots of real interfaces."""
from pathlib import Path
from html import escape
import hashlib,json,sys
from datetime import datetime
from PIL import Image as PILImage
from reportlab.platypus import Paragraph,Image,Spacer,PageBreak,KeepTogether,Frame,PageTemplate
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import ParagraphStyle
ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parent
sys.path.insert(0,str(REPO/'spinnaker/scripts'))
import build_report_apa7 as a
D=ROOT/'docs/evidence'
CAPS=json.loads((D/'screenshots.json').read_text(encoding='utf-8'))
META=json.loads((REPO/'spinnaker/docs/DATOS-INFORME.json').read_text(encoding='utf-8'))
TITLE='Despliegue progresivo de SARSEG con Argo Rollouts: estrategias Canary y Blue Green'
URL='https://github.com/JOURT1/SARSEG-Kubernetes-P2'
OUTPUT=ROOT/'output/pdf/Informe-SARSEG-Argo-Rollouts.pdf'
REFERENCES=[
('American Psychological Association. (s. f.-a). <i>Figure setup.</i>','https://apastyle.apa.org/style-grammar-guidelines/tables-figures/figures'),
('American Psychological Association. (s. f.-b). <i>Title page setup.</i>','https://apastyle.apa.org/style-grammar-guidelines/paper-format/title-page'),
('Argo Project. (2026). <i>Argo Rollouts</i> (Versión 1.10.2) [Software]. GitHub.','https://github.com/argoproj/argo-rollouts/releases/tag/v1.10.2'),
('Argo Project. (s. f.-a). <i>BlueGreen.</i>','https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/'),
('Argo Project. (s. f.-b). <i>Canary.</i>','https://argo-rollouts.readthedocs.io/en/stable/features/canary/'),
('Argo Project. (s. f.-c). <i>Dashboard.</i>','https://argo-rollouts.readthedocs.io/en/stable/dashboard/'),
('Argo Project. (s. f.-d). <i>Installation.</i>','https://argo-rollouts.readthedocs.io/en/stable/installation/'),
('Argo Project. (s. f.-e). <i>Rollback window.</i>','https://argo-rollouts.readthedocs.io/en/stable/features/rollback/'),
('Argo Project. (s. f.-f). <i>Traefik.</i>','https://argo-rollouts.readthedocs.io/en/stable/features/traffic-management/traefik/'),
('Docker. (s. f.). <i>Docker Desktop.</i> Docker Docs.','https://docs.docker.com/desktop/'),
('JOURT1. (2026a). <i>Evidencias de la prueba de despliegue progresivo SARSEG</i> [Conjunto de datos]. GitHub.',URL+'/tree/main/progressive/docs/evidence'),
('JOURT1. (2026b). <i>SARSEG: Canary y Blue Green con Argo Rollouts</i> [Repositorio de código]. GitHub.',URL+'/tree/main/progressive'),
('Kubernetes. (s. f.). <i>ReplicaSet.</i>','https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/'),
('Traefik Labs. (2026). <i>Traefik Proxy</i> (Versión 3.8.0) [Software]. GitHub.','https://github.com/traefik/traefik/releases/tag/v3.8.0'),
('Universidad de Las Américas. (s. f.). <i>Marca UDLA.</i>','https://www.udla.edu.ec/la-udla/marca-udla/')]
S=a.STORY;MD=a.MD

def p(text,style='body'):
 a.para(text,style);MD.append(text)
def h(text,new=True):a.heading(text,new)
def tbl(n,title,headers,rows,widths):a.table(n,title,headers,rows,widths)
def record(name):return json.loads((D/(name+'.json')).read_text(encoding='utf-8'))
class Report(a.APAReport):
 def beforeDocument(self):self.headingcount=0;self.figurepages={}
 def afterFlowable(self,f):
  if not isinstance(f,Paragraph):return
  text=f.getPlainText()
  if f.style.name=='APA title' and self.page>2 and text!='Contenido':
   self.headingcount+=1;key='heading-'+str(self.headingcount)
   self.canv.bookmarkPage(key);self.canv.addOutlineEntry(text,key,0,False)
   self.notify('TOCEntry',(0,text,self.page,key))
  if f.style.name=='APA figure' and text.startswith('Figura '):self.figurepages[int(text.split()[1])]=self.page

def figure(item):
 path=D/'screenshots'/item['file']
 assert path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']
 flows=[]
 if item['section']:a.para(item['section'],'title',flows)
 a.para('Paso '+str(item['figure'])+'. '+escape(item['title']),'step',flows)
 a.para(item['description'],'body',flows);flows.append(Spacer(1,10))
 a.para('Figura '+str(item['figure']),'figure',flows);a.para(escape(item['title']),'figure_title',flows)
 platform='GitHub' if 'github.com' in item['url'] else 'Traefik' if ':15090' in item['url'] else 'SARSEG' if ':15080' in item['url'] or ':15081' in item['url'] or ':15082' in item['url'] else 'Argo Rollouts'
 note='Captura propia de '+platform+', 4 de diciembre de 2026. Imagen original completa, sin alterar su contenido. <link href="'+escape(item['url'],quote=True)+'">Fuente: interfaz real del laboratorio</link>.'
 np=Paragraph('<i>Nota.</i> '+note,a.S['note'])
 overhead=sum(f.wrap(a.TW,a.TH)[1] for f in flows)+np.wrap(a.TW,a.TH)[1]+8
 with PILImage.open(path) as im:iw,ih=im.size
 scale=min(a.TW/iw,(a.TH-overhead)/ih)
 assert a.TH-overhead>150,(item['figure'],overhead)
 flows.extend([Image(str(path),width=iw*scale,height=ih*scale,hAlign='LEFT'),Spacer(1,8),np])
 S.extend([PageBreak(),KeepTogether(flows)])
 MD.extend(['\n## Paso '+str(item['figure'])+'. '+item['title']+'\n',item['description'],'\n**Figura '+str(item['figure'])+'**\n\n*'+item['title']+'*\n','!['+item['title']+'](evidence/screenshots/'+item['file']+')','\nNota. Captura propia del 4 de diciembre de 2026. Fuente: '+item['url']+'\n'])

def main():
 S.clear();MD.clear()
 S.extend([Spacer(1,12),Image(str(REPO/'spinnaker/docs/assets/udla-logo-oficial.png'),width=270,height=90,hAlign='CENTER'),Spacer(1,24)])
 p(TITLE,'title');S.append(Spacer(1,24))
 for text in ['Jhoel Suarez',META['carrera'],META['universidad'],META['asignatura'],META['docente'],'4 de diciembre de 2026']:p(escape(text),'center')
 S.append(Spacer(1,24));p('Prueba de progreso: despliegue progresivo en Kubernetes','center')
 S.append(Spacer(1,24));p('<b>Repositorio público</b>','center');p('<link href="'+URL+'/tree/main/progressive">'+URL+'/tree/main/progressive</link>','center')
 h('Contenido')
 toc=TableOfContents();toc.levelStyles=[ParagraphStyle('TOC',fontName='TimesAPA',fontSize=12,leading=24,leftIndent=0,firstLineIndent=0,spaceBefore=0)]
 S.append(toc)
 h('Introducción y objetivos')
 p('Esta prueba implementa y valida el despliegue progresivo de la web real de SARSEG mediante Argo Rollouts en Kubernetes. Se ejecutan dos estrategias sobre recursos Rollout independientes: Canary, con tráfico gradual, y Blue Green, con rutas active y preview. Se documentan versiones v1 y v2, aprobaciones humanas, un fallo funcional HTTP 503 y la recuperación de una revisión estable (JOURT1, 2026a, 2026b).')
 p('El trabajo se realizó localmente el 4 de diciembre de 2026. Se preservan 47 capturas directas de las interfaces oficiales de Argo Rollouts, Traefik, la aplicación SARSEG y GitHub. Las imágenes no son páginas creadas para representar registros. Los estados de Kubernetes y las respuestas HTTP originales se conservan por separado como respaldo de los resultados.')
 p('Objetivo general','step')
 p('Implementar, ejecutar y verificar las estrategias Canary y Blue Green para liberar nuevas versiones de SARSEG bajo control manual y restaurar una versión validada cuando se detecta un problema.')
 p('Objetivos específicos','step')
 p('Sustituir el controlador Deployment de la web de esta práctica por recursos Rollout; dividir el tráfico en incrementos del 20 %; introducir pausas temporizadas y de aprobación; identificar las versiones por imágenes distintas; validar active y preview; inducir una regresión real de la candidata; ejecutar Abort y Rollback; y comprobar la recuperación desde el navegador, el router y las mediciones HTTP.')
 h('Matriz de cumplimiento de la consigna')
 tbl(1,'Requisitos obligatorios y comprobaciones',['Requisito','Implementación y validación'],[
 ['Rollout en vez de Deployment','Dos recursos Rollout: sarseg-canary y sarseg-bluegreen. Argo Rollouts administra sus ReplicaSets y Pods.'],
 ['Canary en incrementos del 20 %','Pesos configurados y observados: 20, 40, 60, 80 y 100. TraefikService actualiza el reparto de tráfico.'],
 ['Pausas entre etapas','Cada peso contiene una pausa de 60 s seguida de otra pausa indefinida.'],
 ['Tiempo para validación manual','Se respetó la espera de 60 s por etapa. Después el avance exige aprobación humana.'],
 ['Imágenes v1 y v2 diferentes','Etiquetas e IDs distintos; cabecera X-SARSEG-Version y distintivo visible en la web.'],
 ['Promoción manual','Promote y confirmación Yes en el dashboard oficial. Se evitó PromoteFull.'],
 ['Problema y rollback','Imagen funcionalmente defectuosa HTTP 503; Abort, Rollback a revisión validada y tráfico posterior correcto.'],
 ['Canary y Blue Green','Ambas estrategias se ejecutaron. Blue Green conservó la versión activa al rechazar preview.'],
 ['Entregables','Repositorio público, manifiestos, scripts, resultados originales y este informe con 47 capturas reales.']],[125,a.TW-125])
 p('Fuente: manifiestos de progressive/k8s, registros de progressive/docs/evidence y capturas de esta ejecución. La presencia de un Deployment para el router de soporte no cambia el tipo de controlador usado por la web de la práctica (JOURT1, 2026a, 2026b).')
 h('Fundamento técnico y decisiones de diseño')
 p('Argo Rollouts agrega un controlador y recursos personalizados para dirigir una liberación mediante pasos y revisiones. El controlador crea y escala ReplicaSets, que mantienen grupos de Pods de una plantilla. La aplicación web de esta práctica se declara como Rollout; no se renombra un Deployment para aparentar el cumplimiento (Argo Project, 2026; Kubernetes, s. f.).')
 p('Canary permite observar una candidata sobre una fracción del tráfico antes de ampliar su alcance. En este laboratorio se configuraron los pesos 20, 40, 60, 80 y 100. Se combinó una espera de 60 segundos con una pausa sin duración: la primera aporta un período mínimo de observación y la segunda exige una decisión humana antes de avanzar (Argo Project, s. f.-b).')
 p('Se integró Traefik como router ponderado. Un TraefikService distribuye solicitudes entre los Services stable y preview; Argo Rollouts modifica sus pesos. Esta elección permite observar el reparto en el plano de tráfico y medir las respuestas por versión, sin deducir el porcentaje únicamente a partir de cuántos Pods existen (Argo Project, s. f.-f).')
 p('Blue Green usa un Service activo y uno de previsualización. Se valida la candidata a través de preview mientras active sigue apuntando a la revisión estable. La aprobación cambia el selector de active. El retardo de reducción de 60 segundos conserva la revisión anterior durante la propagación del cambio (Argo Project, s. f.-a).')
 p('Abort y Rollback cumplen funciones complementarias. Abort detiene la liberación y retira el tráfico de la candidata; la plantilla solicitada todavía puede contener la imagen incorrecta. Rollback restaura una revisión conocida. Se configuró una ventana de tres revisiones recientes para recuperar una plantilla anterior sin repetir la secuencia completa (Argo Project, s. f.-e; JOURT1, 2026b).')
 h('Entorno, arquitectura y versiones')
 p('Se reutilizó el clúster kind sarseg-spinnaker sobre Docker Desktop, con Kubernetes v1.32.2. La nueva práctica reside en el namespace sarseg-rollouts; las actividades anteriores permanecen en sus carpetas y namespaces. La instalación del controlador y del plugin corresponde a la distribución oficial v1.10.2 (Argo Project, s. f.-d; Docker, s. f.).')
 tbl(2,'Componentes y configuración efectiva',['Componente','Configuración'],[
 ['Controlador / interfaz','Argo Rollouts v1.10.2; dashboard oficial local en 15000'],['Tráfico','Traefik v3.8.0, proveedor Kubernetes CRD y TraefikService ponderado'],['Canary','5 réplicas; stable y preview separados; maxUnavailable 0; maxSurge 100 %'],['Blue Green','2 réplicas por versión; autoPromotionEnabled false; reducción de la revisión anterior después de 60 s'],['Contenedor web','Puerto 8080; requests CPU 25m y memoria 32Mi; limits CPU 250m y memoria 128Mi'],['Probes','Readiness y liveness mediante /readyz'],['Revisiones','Historial máximo de 6; ventana de rollback de 3 revisiones'],['Backend','API y PostgreSQL anteriores en sarseg-dev; alias DNS api en sarseg-rollouts'],['Exposición','Puertos en loopback; infraestructura local sin servicios cloud']],[120,a.TW-120])
 p('La ruta Canary entra por 15080 a Traefik y al servicio ponderado; desde ahí alcanza stable o preview y sus Pods. Las rutas Blue Green active y preview entran por 15081 y 15082 a entradas distintas de Traefik, y luego a sus Services. El dashboard del router usa 15090. No se usó un túnel directo a un Pod de la aplicación para demostrar cambios de Service (JOURT1, 2026b; Traefik Labs, 2026).')
 p('Las imágenes se derivan de sarseg-web:9984bc57, compilada anteriormente desde el proyecto privado real. Las liberaciones v1 y v2 conservan la web de SARSEG y añaden identificación de versión en la respuesta y en la interfaz. Sus diferencias son de identificación de liberación; no se les atribuyen nuevas funciones de negocio. El repositorio público no contiene el código privado ni credenciales.')
 images=record('images');rows=[]
 for name in ['sarseg-progressive:v1','sarseg-progressive:v2','sarseg-progressive:v2-fallo-http503']:
  im=next(x for x in images if x['image']==name);rows.append([name,im['id'].replace('sha256:','')[:16]])
 tbl(3,'Imágenes distintas verificadas mediante Docker',['Imagen','Prefijo de ID SHA-256'],rows,[315,153])
 p('Los identificadores completos están en images.json. La imagen de fallo funcional responde HTTP 200 a /readyz y HTTP 503 a la página principal. Esta separación demuestra por qué un Pod Ready no sustituye una prueba funcional. Una primera variante que no arrancó también quedó registrada como incidencia de preparación, con una etiqueta diferente.')
 h('Protocolo de validación y operación manual')
 p('Primero se comprobó la línea base v1 en las tres rutas, con 500 solicitudes por ruta. Después se inició v2 en ambos Rollouts. Las tareas de Canary y Blue Green se intercalaron durante las pausas; las figuras se agrupan por estrategia para facilitar la lectura. El índice de capturas mantiene las fechas UTC originales y permite reconstruir el orden de toma (JOURT1, 2026a).')
 p('En Canary, para cada peso se comprobó el estado del Rollout, se abrió el servicio ponderado en Traefik y se enviaron 500 solicitudes HTTP independientes. Se contó la versión de la cabecera de respuesta y su estado HTTP. La muestra fue aceptada si todas las respuestas eran 200 y el porcentaje de v2 difería como máximo cinco puntos porcentuales del objetivo. La tolerancia se declara como criterio de la muestra, no como cambio del peso configurado.')
 p('Se respetó cada pausa temporizada de 60 segundos. Al llegar a la pausa indefinida, el operador pulsó Promote y confirmó Yes. Se evitó PromoteFull porque saltaría los controles intermedios. La quinta aprobación cerró la liberación de v2. El dashboard oficial muestra pasos, revisiones, Pods y controles de operación (Argo Project, s. f.-c).')
 p('En Blue Green se compararon active y preview antes de promover v2. Después se introdujo una candidata con error funcional, se comprobó que preview fallaba y que active seguía entregando la versión estable, y se rechazó la candidata. En Canary se restauró v1, se introdujo el mismo tipo de fallo al 20 %, se abortó la liberación y se restauró nuevamente la revisión estable.')
 p('Un monitor adicional consultó Canary y active de Blue Green durante la demostración, con una espera de 0,5 segundos entre ciclos y solicitudes secuenciales dentro de cada ciclo. El intervalo efectivo incluye el tiempo de respuesta. Su registro continuo complementa las muestras de 500 solicitudes; no representa una prueba de carga de producción ni garantiza que no hubiera una interrupción más corta que el muestreo.')
 p('La guía del repositorio contiene instrucciones exactas y scripts reproducibles. El arranque se repitió con las imágenes existentes y conservó los Rollouts saludables.')
 for item in CAPS:figure(item)
 h('Resultados medidos y contraste con la consigna')
 rows=[]
 for weight,label in [(20,'10-canary-20'),(40,'11-canary-40'),(60,'12-canary-60'),(80,'13-canary-80'),(100,'14-canary-100')]:
  r=record(label);responses=r['canary']['responses'];v1=sum(x['count'] for x in responses if x['version']=='v1');v2=sum(x['count'] for x in responses if x['version']=='v2');rows.append([str(weight)+' %',v1,v2,str(r['validation']['observedV2Percent']).replace('.',',')+' %','0'])
 tbl(4,'Distribución HTTP observada durante la liberación correcta',['Objetivo v2','v1 / 200','v2 / 200','v2 observado','Errores'],rows,[90,90,90,110,88])
 p('Cada fila contiene 500 solicitudes reales. Las cinco validaciones pasaron. La secuencia de pesos configurados fue exactamente 20, 40, 60, 80 y 100; las pequeñas diferencias de las muestras de 20, 40 y 80 % se conservan como resultados observados, sin redondearlas para aparentar un reparto perfecto (JOURT1, 2026a).')
 tbl(5,'Validación de fallos y recuperación',['Prueba','Resultado observado'],[
 ['Canary defectuoso al peso objetivo 20 %','442 respuestas v1 / 200 y 58 respuestas candidata / 503 en la primera muestra de 500'],['Canary después de Abort y Rollback','500 respuestas v1 / 200; ninguna respuesta defectuosa'],['Blue Green candidata defectuosa','Preview: 200 respuestas 503; active: 200 respuestas v2 / 200'],['Blue Green después de recuperar v2','Active y preview: 200 respuestas v2 / 200 por ruta'],['Salud final del backend','Las tres rutas devolvieron HTTP 200 y status ready en /health/ready'],['Estado final de los Rollouts','Canary Healthy, 5 réplicas v1; Blue Green Healthy, 2 réplicas v2']],[150,a.TW-150])
 summary=record('continuity-summary')
 p('El monitor registró 1.271 respuestas 200 en active de Blue Green y 1.132 respuestas 200 en Canary antes del fallo. En todo Canary hubo 1.259 respuestas 200 y 12 respuestas 503 de la prueba inducida. Las marcas temporales se conservan en el registro continuo.')
 h('Incidencias, interpretación y límites')
 p('Durante la preparación, Traefik no cargó las rutas porque su cuenta de servicio carecía de lectura de ConfigMaps. Se corrigió el RBAC y se verificó la línea base de 500 respuestas 200 por ruta antes de iniciar la demostración validada. Esa incidencia no se presenta como una caída producida por una promoción correcta.')
 p('La primera imagen preparada para simular el fallo contenía una directiva Caddy inválida en una sola línea. Sus Pods no arrancaron; Blue Green mantuvo la revisión activa. Se restauró la revisión estable, se corrigió la sintaxis y se añadió validación de configuración al compilar. Después se ejecutó una prueba distinta con Pods Ready y HTTP 503 funcional. Las etiquetas y capturas permiten distinguir ambos casos.')
 p('La decisión de aborto se tomó manualmente. No se configuraron análisis automáticos, alarmas comerciales, un service mesh ni una reconciliación GitOps automática en esta nueva práctica. Los manifiestos y scripts se conservan en Git y la ejecución de Argo Rollouts controla las revisiones. Esta separación evita atribuir a la herramienta comportamientos que no se instalaron.')
 p('El ensayo comparte el backend SARSEG local anterior y utiliza un único nodo de desarrollo. No demuestra alta disponibilidad ante pérdida del nodo, migraciones de base de datos entre versiones ni compatibilidad de nuevas funciones de negocio. Sí demuestra el cambio gradual de tráfico, la revisión manual, el cambio active/preview y la recuperación real ante una candidata defectuosa.')
 h('Conclusiones y guía para la demostración')
 p('Se cumplieron las siete condiciones obligatorias: recursos Rollout, incrementos Canary del 20 %, pausas, tiempo de validación, imágenes diferenciadas, promoción manual y rollback. También se ejecutó Blue Green, con separación de la candidata y la versión activa. La liberación correcta de v2 terminó en Healthy y los fallos posteriores se recuperaron mediante controles reales del dashboard.')
 p('Para exponer la práctica, abrir primero el listado oficial y explicar los dos Rollouts. En Canary, mostrar la secuencia de pesos y la combinación de pausa de 60 segundos con pausa manual. Contrastar las capturas de Argo y Traefik con la tabla de 500 solicitudes. Luego mostrar el error 503, Abort, el peso estable 100 y el Rollback a v1. En Blue Green, comparar preview con active y demostrar que una candidata defectuosa puede rechazarse sin cambiar la versión activa.')
 p('Los números de revisión son históricos y cambian al repetir el ejercicio. Antes de ejecutar un Rollback se debe identificar una revisión validada por su imagen y su resultado funcional. El estado final conservado para revisión es Canary v1 y Blue Green v2, ambos Healthy; las imágenes y revisiones descartadas permanecen en el historial.')
 p('La entrega reúne el repositorio público, 47 capturas originales, sus huellas de integridad, los registros HTTP y Kubernetes, la guía detallada de reproducción y este informe. Se conserva el nombre Jhoel Suarez. Se utiliza presentación estudiantil APA 7 y el logotipo institucional solicitado como adaptación de la carátula (American Psychological Association, s. f.-a, s. f.-b; Universidad de Las Américas, s. f.).')
 h('Referencias')
 for text,url in sorted(REFERENCES,key=lambda item:(item[0].split('. (')[0].casefold(),item[0])):
  S.append(KeepTogether([Paragraph(text+' <link href="'+escape(url,quote=True)+'">'+escape(url)+'</link>',a.S['reference'])]));MD.append(text+' '+url)
 OUTPUT.parent.mkdir(parents=True,exist_ok=True)
 doc=Report(str(OUTPUT),pagesize=a.letter,leftMargin=72,rightMargin=72,topMargin=72,bottomMargin=72,title=TITLE,author='Jhoel Suarez',subject='Prueba de progreso: Canary, Blue Green, promoción manual y rollback con capturas reales')
 frame=Frame(72,72,a.TW,a.TH,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0,id='apa')
 doc.addPageTemplates(PageTemplate(id='APA7',frames=[frame],onPage=a.page_number));doc.multiBuild(S)
 (ROOT/'docs/INFORME.md').write_text('\n\n'.join(MD)+'\n',encoding='utf-8',newline='\n')
 (ROOT/'docs/INDICE-FIGURAS.json').write_text(json.dumps([{**x,'page':doc.figurepages[x['figure']]} for x in CAPS],ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
 print(str(OUTPUT));print(len(CAPS),'figuras;',len(REFERENCES),'referencias')
if __name__=='__main__':main()
