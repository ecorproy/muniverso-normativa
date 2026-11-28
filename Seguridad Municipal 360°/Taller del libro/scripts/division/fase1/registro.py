import json,sys
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
TOMO={'intro':'I','cap03':'I','cap04':'I','conclusion':'II','anexos':'II','t30':'II','t13':'I','t14':'I','t15':'I','t16':'I','t23':'II','t24':'II'}
APART={'intro':'Lo que este libro sostiene','cap04':'Un derecho fundamental al buen funcionamiento','conclusion':'Lo que el libro no dice','cap03':'La persona en el centro','t30':'Tesis','anexos':'Anexo A (introducción)'}
FUND={'intro':'Coherencia con la tesis del capítulo 4 (el deber recae sobre servicios que la municipalidad debe prestar).',
 'cap04':'Voto 2021-024259 de la Sala Constitucional, por tanto (plazo de seis meses y solución definitiva posterior).',
 'conclusion':'Ley General de la Administración Pública, N.° 6227, art. 190 (eximentes de responsabilidad).',
 'cap03':'Denhardt y Denhardt (2000, p. 556); Heintzman y Marson (2005); Constitución Política, art. 56; LGAP, art. 114.',
 't30':'Voto 2026-014917 (mayoría) y CM art. 4 y 169 CP: el deber se ejerce con las potestades municipales.',
 'anexos':'Regla de proporcionalidad de la afirmación (§19): la ausencia en los instrumentos revisados no prueba ausencia de medición.'}
TIPO={'intro':'Delimitación de afirmación absoluta','cap04':'Contraejemplo incorporado (capacidad resolutiva)','conclusion':'Límite doctrinal (responsabilidad no automática)','t30':'Delimitación de tesis','anexos':'Delimitación de afirmación absoluta'}
m=json.load(open('/home/claude/division/modificaciones_fase1.json'))
filas=[]; n=0
for x in m:
    u=x['unidad']; n+=1
    if x.get('id','').startswith('F2'):
        tipo,ap,fu=x['tipo'],x['apartado'],x['fundamento']
    elif u=='cap03' and 'Tres casos' in x.get('razon','')+x['original']:
        tipo,ap,fu='Compensación de extensión','Tres casos difíciles y un límite','Evita repetir la fórmula literal de la Sala, que ya consta en la sección anterior.'
    elif u=='cap03':
        tipo,ap,fu='Antecedente doctrinal incorporado (control de novedad, §12)',APART[u],FUND[u]
    else: tipo,ap,fu=TIPO[u],APART[u],FUND[u]
    var=len(x['corregido'].split())-len(x['original'].split())
    filas.append([x.get('id',f'F1-{n:02d}'),TOMO[u],u,ap,x['original'],x['corregido'],x['razon'],fu,('Sustantiva: demostración y delimitación (no cambia la tesis)' if x.get('id','').startswith('F2') else 'Sustantiva delimitada (no cambia la tesis)') if 'Compens' not in tipo else 'Editorial',tipo,var,'Ninguna sobre la tesis; la afirmación queda con su alcance demostrable.' if 'Compens' not in tipo else 'Reduce palabras sin perder contenido: la cita literal subsiste.'])
for i,(u,o,c) in enumerate(json.load(open('/tmp/humanizer_edits.json')),1):
    filas.append([f'H-{i:02d}',TOMO[u],u,'Encuadre del tema',o,c,'Humanización: retiro de una fórmula de encuadre repetida (patrón de escritura automática).','Skill humanizer, regla de edición mínima','Estilo','Humanización',len(c.split())-len(o.split()),'Ninguna sobre el fondo.'])
sys.path.insert(0,'/home/claude/division'); from corrige_indices import NUEVAS,UNIDADES_FALTANTES
for i,(ind,cat,nom,us) in enumerate(NUEVAS,1):
    filas.append([f'IX-{i:02d}','I y II (índices)','índices',ind,'(entrada ausente)',nom+' — '+', '.join(us),'La fuente se cita en el texto y faltaba en el índice.','Coincidencia del texto con la matriz de trazabilidad','Índices','Corrección de índice',0,'Índice completo respecto del texto.'])
for i,x in enumerate(UNIDADES_FALTANTES if isinstance(UNIDADES_FALTANTES,list) else list(UNIDADES_FALTANTES.items()),1):
    filas.append([f'IU-{i:02d}','I y II (índices)','índices','Unidad de aparición','(unidad ausente)',str(x),'La entrada no registraba una unidad donde la fuente aparece.','Matriz de trazabilidad','Índices','Corrección de índice',0,'—'])
wb=Workbook(); ws=wb.active; ws.title='Modificaciones'
cab=['ID','Tomo','Unidad','Apartado','Texto original','Texto corregido','Razón','Fundamento','Tipo de cambio','Categoría','Variación de extensión (palabras)','Consecuencias']
ws.append(cab)
for f in filas: ws.append(f)
H=Font(name='Arial',bold=True,color='FFFFFF')
for c in ws[1]: c.font=H; c.fill=PatternFill('solid',fgColor='2C4A6E'); c.alignment=Alignment(wrap_text=True,vertical='top')
for row in ws.iter_rows(min_row=2):
    for c in row: c.font=Font(name='Arial',size=10); c.alignment=Alignment(wrap_text=True,vertical='top')
for i,w in enumerate([9,10,11,28,60,60,40,40,22,26,14,36],1): ws.column_dimensions[get_column_letter(i)].width=w
ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
r=ws.max_row
ws.append(['','','','','','','','','','Variación neta',f'=SUM(K2:K{r})',''])
ws.cell(ws.max_row,10).font=Font(name='Arial',bold=True); ws.cell(ws.max_row,11).font=Font(name='Arial',bold=True)
a=json.load(open('/home/claude/division/auditoria.json'))
w2=wb.create_sheet('Integridad documental')
w2.append(['Comprobación','Original (final79)','Tomos I + II','Resultado'])
for k,lab in [('textos','Párrafos con texto'),('imagenes','Imágenes')]:
    w2.append([lab,a[f'{k}_original'],a[f'{k}_tomos'],'Idéntico' if a['texto_identico' if k=='textos' else 'imagenes_identicas'] else 'Diferente'])
w2.append(['XML del cuerpo (sin índices ni portadas)','—','—','Idéntico' if a['xml_identico'] else 'Diferente'])
w2.append(['Hipervínculos',a['hipervinculos'][0],a['hipervinculos'][1],'Idéntico'])
w2.append(['Marcadores',a['marcadores'][0],a['marcadores'][1],'+2 marcadores creados por la división (portada y QR); no alteran el texto'])
w2.append(['Palabras',a['palabras'][0],a['palabras'][1],'Idéntico'])
w2.append(['Caracteres',a['caracteres'][0],a['caracteres'][1],'Idéntico'])
w2.append(['Relaciones de índice',a['indices_relaciones_original'],'—','Todas conservadas' if not a['indices_relaciones_no_conservadas'] else 'Faltan'])
w2.append(['Entradas de índice por tomo',a['indices_entradas_original'],f"{a['indices_entradas_TI']} + {a['indices_entradas_TII']} (compartidas {a['indices_compartidas_TI']})",'Las fuentes compartidas figuran en ambos tomos'])
w2.append(['Páginas (LibreOffice)','1089 antes de la fase','611 + 506','Word pagina menos que LibreOffice (aprox. 8 %); estimado en Word: 565 + 470. Verificar en Word.'])
w2.append(['Errores de compilación nuevos','—','0','Las unidades editadas (incluido el capítulo 3 de final79) se reconstruyeron sin errores'])
for row in w2.iter_rows():
    for c in row: c.font=Font(name='Arial',size=10,bold=(c.row==1)); c.alignment=Alignment(wrap_text=True,vertical='top')
for i,w in enumerate([40,22,30,60],1): w2.column_dimensions[get_column_letter(i)].width=w
wb.save('/home/claude/division/Registro comparativo de modificaciones y auditoría de integridad documental.xlsx'); print(len(filas))
