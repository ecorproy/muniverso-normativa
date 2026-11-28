import json,sys,re
sys.path.insert(0,'/home/claude/division/fase1')
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
from notas_temas import N
from indicadores_spec import I
A=json.load(open('/home/claude/division/aportes.json'))
H=Font(name='Arial',bold=True,color='FFFFFF'); F=Font(name='Arial',size=10); FILL=PatternFill('solid',fgColor='2C4A6E')
def hoja(ws,cab,filas,anchos):
    ws.append(cab)
    for c in ws[1]: c.font=H; c.fill=FILL; c.alignment=Alignment(wrap_text=True,vertical='top')
    for f in filas: ws.append(f)
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font=F; c.alignment=Alignment(wrap_text=True,vertical='top')
    for i,w in enumerate(anchos,1): ws.column_dimensions[get_column_letter(i)].width=w
    ws.freeze_panes='B2'; ws.auto_filter.ref=ws.dimensions
def leyenda(ws,lineas):
    ws.column_dimensions['A'].width=120
    for l in lineas: ws.append([l])
    ws['A1'].font=Font(name='Arial',bold=True,size=12)
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font=Font(name='Arial',size=10); c.alignment=Alignment(wrap_text=True)
CORR={30:'Tesis delimitada a las potestades municipales (28-11-2026).',15:'Tesis delimitada a la audiencia del plan regulador y la consulta de reglamentos (27-11-2026).',18:'Tesis ampliada a las cuatro vías del tema (27-11-2026).',33:'Tesis ampliada al espacio público (27-11-2026).',29:'Páginas de las fichas del IGSM corregidas (27-11-2026).',13:'Oración de encuadre reformulada (28-11-2026).',14:'Oración de encuadre reformulada (28-11-2026).',16:'Oración de encuadre reformulada (28-11-2026).',23:'Oración de encuadre reformulada (28-11-2026).',24:'Oración de encuadre reformulada (28-11-2026).'}
REVIS={30,12,8,2,14,13,20,21,22,23,26,27}
# ---------- Documento 4
wb=Workbook(); ws=wb.active; ws.title='Aportaciones por tema'
fil=[]
for k,a in enumerate(A,1):
    op,preg=N[k]
    fil.append([a['tema'],a['problema'] or '(La pregunta se formula en la síntesis del tema)',a['tesis'],a['preexistente'],a['sistematizadora'],op,
        'Aplica la definición de lo local (cap. 3), con titularidad, ejercicio y cumplimiento; la tesis particular es una regla de lectura del régimen del tema.',
        a['metodologica'],a['comparado'],a['diferenciacion'],a['profesional'],'Pregunta sugerida por el auditor: '+preg,
        a['debilidad'] or 'Sin debilidad detectada en esta fase',CORR.get(k,'—'),
        'Revisado por el auditor contra el texto (tesis, síntesis y pasajes citados)' if k in REVIS else 'Extracción documentada (tesis, estructura, síntesis, fuentes y anexo A); lectura integral pendiente'])
hoja(ws,['Tema','Problema jurídico','Tesis','Conocimiento preexistente (fuentes únicas citadas)','Aportación sistematizadora','Aportación interpretativa (operación principal)','Aportación doctrinal','Aportación metodológica (anexo A)','Antecedente comparado o doctrinal citado en el tema','Evidencia de diferenciación','Utilidad profesional','Utilidad académica','Debilidad detectada','Corrección realizada','Estado de verificación'],fil,[24,40,48,34,34,48,34,48,28,30,30,36,26,30,30])
leyenda(wb.create_sheet('Cómo leer',0),['Matriz de aportaciones científicas de los treinta y seis temas — Seguridad Municipal 360°',
 'Fuente: Word final78 y fuentes verificadas del libro (28-11-2026).',
 'Conocimiento preexistente: número de fuentes únicas citadas en el tema, por clase, tomado de la matriz de trazabilidad. Mide la base documental, no la falta de originalidad.',
 'Aportación interpretativa: la operación principal que el tema realiza sobre sus fuentes (distinguir, delimitar, generalizar, aplicar una regla a reglamentos concretos, deducir un deber). Es juicio del auditor, formulado a partir de la tesis y la síntesis del tema.',
 'Utilidad académica: pregunta de investigación sugerida por el auditor. No es una afirmación del libro.',
 'Estado de verificación: los temas marcados como revisados se contrastaron con su texto; los demás requieren lectura integral en una fase posterior.'])
wb.save('/home/claude/division/Matriz de aportaciones científicas de los treinta y seis temas.xlsx')
# ---------- Documento 5
wb=Workbook(); ws=wb.active; ws.title='Indicadores'
TIT={int(a['tema'].split('.')[0]):a['tema'] for a in A}
LIM={'Resultado':'El resultado también depende de factores externos y de otras instituciones; no atribuirlo solo a la municipalidad ni a una persona servidora.',
 'Oportunidad':'Reportar mediana y percentil 90; incluir casos abiertos con su antigüedad para evitar el sesgo de casos resueltos.',
 'Cobertura':'Requiere un denominador de población o necesidad con fuente y fecha; sin él, el indicador no es comparable.',
 'Cumplimiento jurídico':'Mide conformidad con la norma, no calidad del servicio; debe leerse junto a un indicador de resultado.',
 'Calidad':'Depende de la existencia de un canal de queja accesible; pocas quejas no prueban buena calidad.',
 'Continuidad':'Distinguir interrupciones por causa externa documentada.','Equidad':'Requiere desagregación suficiente y protección de datos personales.',
 'Producto':'Mide entregas; relacionarlo con el resultado que debe producir.','Riesgo':'Señal de alerta, no meta.'}
fil=[]
for (t,nom,tipo,num,den,fuente,resp,per,sent,des,riesgo) in I:
    formula=f'{num} / {den}' if den not in ('Días','Años','Sí/No','Número (meta: cero)','Número','Personas; días','Horas/días','Eventos') else num
    unidad='Porcentaje' if formula.count('/')==1 and den not in ('Días',) else den
    fil.append([TIT[t],nom,tipo,f'Deber examinado en el tema {t} (véase su tesis y su sección de normas).',num,formula,num if '/' in formula else '',den if '/' in formula else '',unidad,
        'Personas, casos o unidades del cantón comprendidos en el numerador',fuente,resp,per,'No disponible: el libro no reporta datos de aplicación (anexo B).',sent,des,LIM.get(tipo,''),riesgo,
        'Comparable entre cantones solo ajustando población, competencias efectivamente ejercidas y características del servicio.','Mide lo que recibe la persona o el tiempo que espera, según la regla 1 del anexo A.' if tipo in ('Resultado','Oportunidad','Cobertura','Calidad','Continuidad','Equidad') else 'Indicador de apoyo: debe leerse junto al resultado del mismo tema.'])
hoja(ws,['Tema','Indicador','Tipo','Obligación jurídica de referencia','Definición operativa','Fórmula','Numerador','Denominador','Unidad de medida','Universo de observación','Fuente de datos','Responsable institucional','Periodicidad','Línea de base','Sentido esperado','Desagregaciones','Limitaciones','Riesgos de manipulación y control','Condiciones de comparabilidad','Relación con la prestación efectiva'],fil,[24,34,14,30,40,40,30,26,14,26,26,24,12,26,16,22,40,40,32,34])
ws2=wb.create_sheet('Resumen por tipo')
ws2.append(['Tipo','Indicadores'])
for tipo in sorted({x[2] for x in I}): ws2.append([tipo,f'=COUNTIF(Indicadores!C:C,"{tipo}")'])
ws2.append(['Total','=SUM(B2:B%d)'%(ws2.max_row)])
for row in ws2.iter_rows():
    for c in row: c.font=Font(name='Arial',size=10,bold=(c.row==1))
ws2.column_dimensions['A'].width=26
leyenda(wb.create_sheet('Cómo leer',0),['Matriz de operacionalización de los indicadores municipales — Seguridad Municipal 360°',
 'Cada fila separa uno de los indicadores propuestos en la cuarta columna del anexo A (74 indicadores para 36 temas).',
 'La operacionalización (fórmula, fuente, responsable, periodicidad, riesgos) es propuesta del auditor para aplicar el anexo B; no forma parte del texto del libro.',
 'Línea de base: no existe; el anexo B exige levantarla antes de aplicar el protocolo.',
 'Reglas del anexo A que se protegen: medir lo que recibe la persona; ninguna cifra de sanciones es meta; un indicador no puede mejorar mientras la persona recibe menos.',
 'Distinción de datos faltantes: cero, dato inexistente, no registrado, no disponible y servicio no aplicable deben registrarse con códigos distintos.'])
wb.save('/home/claude/division/Matriz de operacionalización de los indicadores municipales.xlsx')
print('ok',len(fil))
