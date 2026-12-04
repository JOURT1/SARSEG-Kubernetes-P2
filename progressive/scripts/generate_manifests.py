from pathlib import Path
import yaml
R=Path('progressive');NS='sarseg-rollouts'
def save(p,data):
 p=R/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(yaml.safe_dump_all(data,sort_keys=False,allow_unicode=True),encoding='utf-8',newline='\n')
def obj(kind,name,spec=None,api='v1',ns=NS,**kw):
 d={'apiVersion':api,'kind':kind,'metadata':{'name':name}}
 if ns:d['metadata']['namespace']=ns
 if spec is not None:d['spec']=spec
 d.update(kw);return d
save(Path('platform/traefik.yml'),[
 obj('Namespace',NS,ns=None),obj('ServiceAccount','traefik'),
 obj('ClusterRole','sarseg-traefik',api='rbac.authorization.k8s.io/v1',ns=None,rules=[{'apiGroups':[''],'resources':['services','endpoints','secrets','nodes','configmaps'],'verbs':['get','list','watch']},{'apiGroups':['discovery.k8s.io'],'resources':['endpointslices'],'verbs':['get','list','watch']},{'apiGroups':['networking.k8s.io'],'resources':['ingressclasses'],'verbs':['get','list','watch']},{'apiGroups':['traefik.io'],'resources':['ingressroutes','ingressroutetcps','ingressrouteudps','middlewares','middlewaretcps','tlsoptions','tlsstores','traefikservices','serverstransports','serverstransporttcps'],'verbs':['get','list','watch']}]),
 obj('ClusterRoleBinding','sarseg-traefik',api='rbac.authorization.k8s.io/v1',ns=None,roleRef={'apiGroup':'rbac.authorization.k8s.io','kind':'ClusterRole','name':'sarseg-traefik'},subjects=[{'kind':'ServiceAccount','name':'traefik','namespace':NS}]),
 obj('Deployment','traefik',{'replicas':1,'selector':{'matchLabels':{'app':'sarseg-traefik'}},'template':{'metadata':{'labels':{'app':'sarseg-traefik'}},'spec':{'serviceAccountName':'traefik','containers':[{'name':'traefik','image':'traefik:v3.8.0','args':['--providers.kubernetescrd=true','--providers.kubernetescrd.namespaces='+NS,'--entrypoints.web.address=:8000','--entrypoints.bgactive.address=:8001','--entrypoints.bgpreview.address=:8002','--entrypoints.traefik.address=:9000','--api.dashboard=true','--api.insecure=true','--metrics.prometheus=true','--metrics.prometheus.addserviceslabels=true','--ping=true','--ping.entrypoint=web','--accesslog=true'],'ports':[{'name':'web','containerPort':8000},{'name':'dashboard','containerPort':9000},{'name':'bgactive','containerPort':8001},{'name':'bgpreview','containerPort':8002}],'resources':{'requests':{'cpu':'50m','memory':'64Mi'},'limits':{'cpu':'500m','memory':'256Mi'}},'readinessProbe':{'httpGet':{'path':'/ping','port':'web'}}}]}}},api='apps/v1'),
 obj('Service','traefik',{'selector':{'app':'sarseg-traefik'},'ports':[{'name':'web','port':80,'targetPort':'web'},{'name':'dashboard','port':9000,'targetPort':'dashboard'},{'name':'bgactive','port':81,'targetPort':'bgactive'},{'name':'bgpreview','port':82,'targetPort':'bgpreview'}]}),
 obj('Service','api',{'type':'ExternalName','externalName':'api.sarseg-dev.svc.cluster.local'})])
services=[]
for name,app in [('sarseg-canary-stable','sarseg-canary'),('sarseg-canary-preview','sarseg-canary'),('sarseg-bg-active','sarseg-bluegreen'),('sarseg-bg-preview','sarseg-bluegreen')]:
 services.append(obj('Service',name,{'selector':{'app':app},'ports':[{'name':'http','port':80,'targetPort':'http'}]}))
services.append(obj('TraefikService','sarseg-canary-traffic',{'weighted':{'services':[{'name':'sarseg-canary-stable','port':80},{'name':'sarseg-canary-preview','port':80}]}},api='traefik.io/v1alpha1'))
for name,host,svc,kind in [('canary','canary.sarseg.local','sarseg-canary-traffic','TraefikService'),('bluegreen','bluegreen.sarseg.local','sarseg-bg-active','Service'),('preview','preview.sarseg.local','sarseg-bg-preview','Service')]:
 services.append(obj('IngressRoute','sarseg-'+name,{'entryPoints':[{'canary':'web','bluegreen':'bgactive','preview':'bgpreview'}[name]],'routes':[{'kind':'Rule','match':('Host(`'+host+'`) || Host(`127.0.0.1`)' if name=='canary' else 'PathPrefix(`/`)'),'services':[{'name':svc,'kind':kind,**({'port':80} if kind=='Service' else {})}]}]},api='traefik.io/v1alpha1'))
save(Path('k8s/services-routing.yml'),services)
for name,strategy in [('sarseg-canary','canary'),('sarseg-bluegreen','blueGreen')]:
 strategySpec={'canaryService':'sarseg-canary-preview','stableService':'sarseg-canary-stable','maxSurge':'100%','maxUnavailable':0,'scaleDownDelaySeconds':30,'trafficRouting':{'traefik':{'weightedTraefikServiceName':'sarseg-canary-traffic'}},'steps':sum(([{'setWeight':w},{'pause':{'duration':'60s'}},{'pause':{}}] for w in [20,40,60,80,100]),[])} if strategy=='canary' else {'activeService':'sarseg-bg-active','previewService':'sarseg-bg-preview','autoPromotionEnabled':False,'scaleDownDelaySeconds':60,'scaleDownDelayRevisionLimit':2,'previewReplicaCount':2}
 save(Path('k8s/'+('canary' if strategy=='canary' else 'bluegreen')+'-rollout.yml'),[obj('Rollout',name,{'replicas':5 if strategy=='canary' else 2,'revisionHistoryLimit':6,'rollbackWindow':{'revisions':3},'minReadySeconds':3,'progressDeadlineSeconds':600,'selector':{'matchLabels':{'app':name}},'template':{'metadata':{'labels':{'app':name}},'spec':{'containers':[{'name':'web','image':'sarseg-progressive:v1','imagePullPolicy':'IfNotPresent','ports':[{'name':'http','containerPort':8080}],'resources':{'requests':{'cpu':'25m','memory':'32Mi'},'limits':{'cpu':'250m','memory':'128Mi'}},'readinessProbe':{'httpGet':{'path':'/readyz','port':'http'},'periodSeconds':3},'livenessProbe':{'httpGet':{'path':'/readyz','port':'http'},'periodSeconds':10}}]}},'strategy':{strategy:strategySpec}},api='argoproj.io/v1alpha1')])
print('Generated platform and both Rollout strategies')
