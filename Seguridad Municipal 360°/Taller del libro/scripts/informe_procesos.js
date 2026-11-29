const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, AlignmentType,
  HeadingLevel, WidthType, ShadingType, BorderStyle, LevelFormat, PageNumber, Footer } = require('docx');

const FONT = 'Times New Roman';
const LINE = 288; // 1,2
const P = (t, o = {}) => new Paragraph({ spacing: { after: 120, line: LINE }, alignment: o.center ? AlignmentType.CENTER : AlignmentType.JUSTIFIED,
  children: runs(t, o) });
function runs(t, o = {}) {
  // **negrita** y _cursiva_
  const out = []; const re = /(\*\*[^*]+\*\*|_[^_]+_)/g; let last = 0, m;
  while ((m = re.exec(t))) {
    if (m.index > last) out.push(new TextRun({ text: t.slice(last, m.index), font: FONT, size: o.size || 24, italics: o.italics }));
    const s = m[0];
    if (s.startsWith('**')) out.push(new TextRun({ text: s.slice(2, -2), bold: true, font: FONT, size: o.size || 24 }));
    else out.push(new TextRun({ text: s.slice(1, -1), italics: true, font: FONT, size: o.size || 24 }));
    last = m.index + s.length;
  }
  if (last < t.length) out.push(new TextRun({ text: t.slice(last), font: FONT, size: o.size || 24, italics: o.italics }));
  return out;
}
const H1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 360, after: 160, line: LINE }, keepNext: true, children: [new TextRun({ text: t, font: FONT })] });
const H2 = t => new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: 240, after: 120, line: LINE }, keepNext: true, children: [new TextRun({ text: t, font: FONT })] });
const B = t => new Paragraph({ numbering: { reference: 'vi', level: 0 }, spacing: { after: 80, line: LINE }, alignment: AlignmentType.JUSTIFIED, children: runs(t) });
const border = { style: BorderStyle.SINGLE, size: 4, color: '8A94A3' };
const borders = { top: border, bottom: border, left: border, right: border };
function tabla(cols, filas) {
  const W = 9360; const tot = cols.reduce((a, c) => a + c[1], 0);
  const ws = cols.map(c => Math.round(c[1] / tot * W)); ws[ws.length - 1] += W - ws.reduce((a, b) => a + b, 0);
  const cell = (t, w, head) => new TableCell({ borders, width: { size: w, type: WidthType.DXA },
    shading: head ? { fill: 'DCE8F4', type: ShadingType.CLEAR } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: String(t).split('\n').map(x => new Paragraph({ spacing: { after: 40, line: 264 }, children: runs(head ? `**${x}**` : x, { size: 19 }) })) });
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: ws,
    rows: [new TableRow({ tableHeader: true, children: cols.map((c, i) => cell(c[0], ws[i], true)) }),
      ...filas.map(f => new TableRow({ children: f.map((x, i) => cell(x, ws[i], false)) }))] });
}
const img = (f, wcm) => { const { w, h } = JSON.parse(fs.readFileSync(f + '.json')); const px = wcm / 2.54 * 96;
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 }, children: [new ImageRun({ type: 'png', data: fs.readFileSync(f), transformation: { width: px, height: px * h / w }, altText: { title: 'Figura', description: 'Figura', name: 'Figura' } })] }); };
const PIE = t => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240, line: LINE }, children: runs(t, { size: 22, italics: true }) });

const par = JSON.parse(fs.readFileSync('/tmp/parrafos.json', 'utf8'));
const c = [];
c.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120, line: LINE }, children: [new TextRun({ text: 'Seguridad Municipal 360°', font: FONT, size: 28, bold: true })] }));
c.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120, line: LINE }, children: [new TextRun({ text: 'Revisión jurídica, técnica, metodológica y gráfica de la gestión por procesos (figuras 9 y 13 del capítulo 4)', font: FONT, size: 32, bold: true })] }));
c.push(P('Edward Cortés García · versión del libro: final92 · 29 de noviembre de 2026', { center: true }));

c.push(H1('Alcance y método'));
c.push(P('La revisión se limita al régimen municipal costarricense y a tres piezas del capítulo 4: la figura 9, la figura 13 y los párrafos que las introducen o explican. No toca familias de puestos, declaratorias de funciones exclusivas y excluyentes, escalas salariales ni metodologías de remuneración. Los artículos 31 y 33 de la Ley 10159 se leyeron solo por lo que dicen del trabajo real.'));
c.push(P('Cada norma se leyó en su texto vigente en la colección normativa del proyecto y cada cita doctrinal se cotejó contra el texto completo de la obra, con su página. Las citas textuales del capítulo pasaron por el verificador del libro: 177 citas, ninguna con error de texto ni de página; las únicas sin cotejo automático son las de la obra propia del autor (2026), el dictamen C-131-2026 en su estudio general y Vílchez Ordoñez y Sánchez Davila (2021), cuyo texto no está en el proyecto. La auditoría que se presenta al final la hizo el mismo equipo que corrigió: no equivale a la validación de un especialista humano.'));
c.push(P('En las tablas, cada afirmación lleva su naturaleza: **mandato** (lo dice una norma), **interpretación** (lectura jurídica del autor), **definición técnica** (consolidada en la literatura consultada), **propuesta** (método del autor) o **ilustración** (representación gráfica sin valor normativo).'));

c.push(H1('1. Diagnóstico de las figuras y los textos anteriores'));
c.push(tabla([['Pieza', 1.1], ['Error', 3], ['Por qué es un error', 3.2]], [
  ['Figura 9 (v3)', 'La persona aparecía al final con la leyenda «recibe la salida: lo que este libro llama producto».', 'Ata la existencia del producto a su recepción directa por un habitante y deja fuera los destinatarios internos, que la literatura reconoce (Beltrán Sanz et al., 2002, p. 31; Bravo Carrasco, 2009, pp. 28-29).'],
  ['Figura 9 (v3)', 'Las entradas mezclaban solicitudes, información y recursos; no había proveedores.', 'Confunde lo que se transforma con lo que transforma (Mallar, 2010, sección Elementos del proceso) y omite el primer eslabón del esquema proveedores–entradas–proceso–salidas–usuarios (Función Pública, 2020, p. 56).'],
  ['Figura 9 (v3)', 'Faltaban objetivo, alcance, requisitos, riesgos, recursos e indicadores con retroalimentación; el ciclo de Deming era un recinto sin flechas.', 'El PHVA quedaba como adorno: no mostraba cómo la medición vuelve a corregir el proceso (Beltrán Sanz et al., 2002, p. 46).'],
  ['Figura 9 (v3)', 'Producto → resultado → impacto como secuencia cerrada.', 'Presentaba el impacto como consecuencia automática y omitía factores externos, que el propio método reconoce como no controlables (Beltrán Sanz et al., 2002, p. 38).'],
  ['Figura 9 (v3), mapa', 'Todo el presupuesto en apoyo; «Auditar» dentro de evaluación y mejora; flechas sin significado.', 'Formular y aprobar el presupuesto con el plan es decisión de gobierno (CM, art. 13, inciso b; art. 17, inciso i). La auditoría interna tiene independencia funcional y de criterio (Ley 8292, art. 25). Una flecha sin significado no comunica nada.'],
  ['Figura 13 (v2)', '«La persona la recibe: eso es lo que este libro llama producto».', 'Mismo defecto de la figura 9: niega los productos internos e intermedios.'],
  ['Figura 13 (v2)', '«Actividad interna … solo cuenta si el expediente termina en algo que una persona recibió».', 'Desconoce que un producto intermedio bien definido y asignado puede ser la meta evaluable de una persona (Ley 10159, art. 29), y lo presentaba como regla.'],
  ['Figura 13 (v2)', 'Proceso «ordena la labor» y proyecto «una meta con plazo», como cajas separadas.', 'Definiciones incompletas y aparentemente excluyentes; un proyecto usa procesos y puede crearlos o mejorarlos.'],
  ['Figura 13 (v2)', 'Sin resultados, impactos, valor público ni niveles de medición.', 'No distinguía desempeño individual, del proceso e institucional, que la ley y el método separan.'],
  ['Texto, cap. 4', '«Cuando el proceso no sale de una dependencia, las dos figuras coinciden en su superior … la municipalidad debe designarlo».', 'Afirmaba una coincidencia necesaria y presentaba como deber legal lo que es una recomendación de gestión.'],
  ['Texto, cap. 4', '«Lo que este libro llama producto es esa salida … cuando efectivamente llega a la persona»; «lo que se registra es lo que llega a término».', 'La primera frase repite el defecto de las figuras; la segunda deducía de la omisión de «servicios» en el registro diario una regla que la ley no dice.'],
  ['Texto, cap. 4', '«La meta se cumple cuando lo prestado llega a la persona».', 'Excluye las salidas intermedias como metas legítimas.'],
  ['Texto, cap. 4', 'LGAP citada en orden 10, 114 y luego Ley 10159.', 'No respetaba el orden argumentativo de la obra (LGAP 113, 114, 10; luego Ley 10159).'],
]));

c.push(H1('2. Matriz de correcciones'));
c.push(tabla([['N.°', 0.5], ['Corrección', 2.6], ['Fundamento jurídico', 2.3], ['Fundamento técnico', 2.3], ['Naturaleza', 1.1]], [
  ['1', 'Producto definido como salida conforme entregada a su destinatario, interno o externo; la persona es el beneficiario final.', 'Ley 10159, arts. 1 y 5, inciso w; LGAP, arts. 113 y 114.', 'Bravo Carrasco (2009, pp. 28-29, 32); Beltrán Sanz et al. (2002, p. 31).', 'Interpretación y propuesta'],
  ['2', 'Bienes, servicios, información, documentos y decisiones como clases de salida; ningún servicio como etapa previa al producto.', 'Ley 2166, art. 48; Ley 10159, art. 29 (enumeran sin jerarquía).', 'Mallar (2010, sección Elementos del proceso); Bravo Carrasco (2009, p. 27).', 'Definición técnica'],
  ['3', 'Separar recursos (lo que ejecuta) de entradas (lo que se trata o transforma).', '—', 'Mallar (2010, sección Elementos del proceso); Función Pública (2020, pp. 54, 56).', 'Definición técnica'],
  ['4', 'Superior jerárquico y responsable del proceso: pueden coincidir o no; coordinación transversal sin alterar la jerarquía.', 'Ley 10159, art. 28; Ley 2166, art. 47; CM, art. 17, inciso a.', 'Bravo Carrasco (2009, p. 30); Beltrán Sanz et al. (2002, p. 30).', 'Mandato e interpretación'],
  ['5', 'Mapa con cuatro grupos, verbos en infinitivo y flechas con significado; presupuesto en dos niveles; auditoría interna independiente.', 'CM, arts. 13, inciso b, y 17, incisos a e i; CP, art. 175; Ley 8292, art. 25.', 'Bravo Carrasco (2009, p. 32); Beltrán Sanz et al. (2002, p. 22); Función Pública (2020, p. 59).', 'Ilustración'],
  ['6', 'Riesgos y controles como insumo de control del proceso.', 'Ley 8292, arts. 14 y 18.', 'Beltrán Sanz et al. (2002, p. 30).', 'Mandato'],
  ['7', 'Indicadores de entrada, proceso y salida, con retroalimentación al PHVA.', 'Ley 10159, art. 28.', 'Beltrán Sanz et al. (2002, pp. 34-35, 38, 46).', 'Definición técnica'],
  ['8', 'Cadena productos → resultados → impactos → contribución al valor público, con factores externos y la definición legal del art. 5, inciso w.', 'Ley 10159, art. 5, inciso w.', 'Beltrán Sanz et al. (2002, p. 38).', 'Mandato e ilustración'],
  ['9', 'Tres niveles de medición: individual, del proceso e institucional.', 'Ley 2166, arts. 47-48; Ley 10159, arts. 28-29.', 'Beltrán Sanz et al. (2002, pp. 34-35).', 'Interpretación'],
  ['10', 'Registrar una actividad no acredita, por sí solo, el cumplimiento de una meta; una evaluación desfavorable no es responsabilidad disciplinaria automática.', 'Ley 10159, arts. 21 y 29; LGAP, art. 211.', '—', 'Mandato e interpretación'],
  ['11', 'Caso de validación: licencia municipal otorgada o denegada y contratación interna.', 'CM, arts. 88, 89 y 90.', 'Función Pública (2020, p. 56).', 'Propuesta'],
  ['12', 'Orden de citas en el texto: LGAP 113, 114 y 10, y luego Ley 10159, arts. 1 y 5, inciso w.', 'Orden argumentativo de la obra.', '—', 'Propuesta'],
]));

c.push(H1('3. Fundamento jurídico en el orden de la obra'));
const F = [
  ['Primer bloque. Constitución Política', [
    '**Artículo 9.** El Gobierno de la República es «popular, representativo, participativo, alternativo y responsable». La gestión municipal rinde cuentas porque el gobierno es responsable.',
    '**Artículo 191.** El estatuto de servicio civil existe «con el propósito de garantizar la eficiencia de la administración».',
    '**Artículo 192.** Idoneidad comprobada para el nombramiento y, como causa de remoción, la reducción forzosa de servicios «para conseguir una mejor organización de los mismos».',
    '**Artículo 11.** Legalidad estricta del funcionario y sometimiento de la Administración a «un procedimiento de evaluación de resultados y rendición de cuentas», con responsabilidad personal.',
    '**Artículo 51.** Protección especial del Estado a la familia, la madre, la niñez, las personas adultas mayores y las personas con discapacidad.',
    '**Artículo 50.** El Estado procura «el mayor bienestar a todos los habitantes del país»; derecho a un ambiente sano y al agua potable.',
    '**Artículo 56.** El trabajo es derecho del individuo y obligación con la sociedad, y no puede degradarse «a la condición de simple mercancía».']],
  ['Segundo bloque. Ley General de la Administración Pública', [
    '**Artículo 113.** El servidor público debe desempeñar sus funciones de modo que satisfagan «primordialmente el interés público».',
    '**Artículo 114.** El servidor es servidor de los administrados y es irregular ocasionarles «trabas u obstáculos injustificados o arbitrarios».',
    '**Artículo 10.** La norma administrativa se interpreta en la forma que mejor garantice «la realización del fin público a que se dirige».',
    '**Artículo 9.** El ordenamiento jurídico administrativo es independiente; las lagunas se integran por su orden con jurisprudencia, principios generales del derecho público, costumbre y derecho privado. Por eso los conceptos de la ingeniería industrial entran como técnica, no como fuente que desplace la norma administrativa.']],
  ['Tercer bloque. Ley 8422', [
    '**Artículo 3.** El deber de probidad obliga a identificar y atender las necesidades colectivas prioritarias «de manera planificada, regular, eficiente, continua y en condiciones de igualdad», con imparcialidad, y a administrar los recursos con apego a la legalidad, la eficacia, la economía y la eficiencia, rindiendo cuentas.']],
  ['Cuarto bloque. Ley Marco de Empleo Público, Ley 10159', [
    '**Artículo 1.** Finalidad: «asegurar la eficiencia y eficacia en la prestación de los bienes y servicios públicos».',
    '**Artículo 4, inciso d).** Excelencia en el servicio: mejor desempeño y máxima calidad en funciones, actividades, operaciones, procesos y procedimientos, y en los productos y servicios.',
    '**Artículo 4, inciso g).** Modernidad: el cambio orientado a los objetivos de la Administración y «la generación de valor público».',
    '**Artículo 4, inciso h).** Prevalencia del interés general, con personas idóneas sujetas al principio de legalidad.',
    '**Artículo 4, inciso i).** Participación ciudadana, rendición de cuentas y evaluación de resultados como fundamentos de la ley.',
    '**Artículo 5, inciso w).** Valor público: «capacidad de la Administración Pública para dar respuesta a problemas relevantes de la población en el marco del desarrollo sostenible, ofreciendo bienes y servicios eficientes, de calidad e inclusivos, promoviendo oportunidades, dentro de un contexto democrático».']],
  ['Quinto bloque. Especialización municipal', [
    '**Constitución, artículos 169 a 175.** La administración de los intereses y servicios locales corresponde al Gobierno Municipal (art. 169); las corporaciones municipales son autónomas (art. 170); regidores, síndicos y concejos de distrito (arts. 171 y 172); veto y recursos contra los acuerdos (art. 173); autorización legislativa para empréstitos y enajenaciones (art. 174); presupuestos aprobados por la Contraloría, que fiscaliza su ejecución (art. 175).',
    '**Código Municipal, artículo 17.** La alcaldía administra y es jefa de las dependencias, vigila «la organización, el funcionamiento, la coordinación» (inciso a), presenta el presupuesto coherente con el plan (inciso i) y rinde cuentas a los vecinos (inciso g).',
    '**Código Municipal, artículo 13.** El Concejo fija la política y las prioridades del municipio con participación de los habitantes (inciso a, reformado por la Ley 10974 del 7 de octubre de 2026), acuerda los presupuestos (inciso b) y organiza por reglamento la prestación de los servicios (inciso d).',
    '**Código Municipal, artículo 156.** Deberes de los servidores: prestar los servicios «con absoluta dedicación, intensidad y calidad», atender al público con diligencia y sugerir mejoras ante la instancia correspondiente.',
    '**Código Municipal, artículo 157.** Prohibiciones, entre ellas actuar con fines distintos de los encomendados y usar los bienes municipales en fines privados.']],
  ['Sexto bloque. Materialización operativa del trabajo', [
    '**Ley 2166, artículos 47 y 48, y Ley 10159, artículos 28 y 29.** El superior define los procesos, proyectos, productos y servicios; la jefatura asigna al inicio del año con plazos de entrega y tiempo estimado; el seguimiento es obligatorio; el sistema informático se alimenta con las actividades diarias vinculadas a «dichos procesos, proyectos y productos».',
    '**Ley 10159, artículo 27.** La evaluación es un mecanismo de mejora continua y debe ser objetiva.',
    '**Ley 10159, artículo 13, último párrafo.** Cada entidad debe contar con el diagnóstico de sus condiciones de trabajo, el programa de salud ocupacional y, si hay condiciones adversas, protocolos de seguridad. Se usa solo por eso: el proceso se diseña con condiciones de trabajo seguras.',
    '**Ley 10159, artículos 31 y 33.** Entre los factores del trabajo están el margen de discrecionalidad, la necesidad de planificar y organizar el trabajo y su complejidad (art. 31), y las descripciones de puestos deben reflejar «los deberes realmente desempeñados» (art. 33). Se usan para entender el trabajo real, no para valorarlo salarialmente.']],
];
for (const [t, items] of F) { c.push(H2(t)); for (const i of items) c.push(B(i)); }

c.push(H1('4. Definiciones verificadas'));
c.push(P('Las definiciones marcadas como «operativa» son del libro: no se encontraron en las fuentes consultadas con una formulación verificable. Las de ISO 9000:2000 se citan como las recoge Beltrán Sanz et al. (2002); la versión vigente de la norma no se consultó.'));
c.push(tabla([['Concepto', 1.2], ['Definición', 3.6], ['Fuente', 2], ['Tipo', 1]], [
  ['Función', 'Conjunto de atribuciones y deberes que el ordenamiento asigna a un órgano o a un puesto.', 'Uso legal en Ley 10159, art. 13 («según las funciones que ejecute su personal»).', 'Operativa'],
  ['Actividad', 'Tiene sentido dentro del proceso, se asocia a un cargo y, sola, no tiene objetivo propio; puede entregar una salida a un cliente interno o externo.', 'Bravo Carrasco (2009, pp. 28-29).', 'Técnica'],
  ['Tarea', 'Desarrollo de la actividad en acciones muy específicas.', 'Bravo Carrasco (2009, p. 29).', 'Técnica'],
  ['Operación', 'Acción elemental de una tarea: transformar, verificar, trasladar o esperar.', '—', 'Operativa'],
  ['Procedimiento', 'Forma especificada o detallada para llevar a cabo una actividad o un proceso.', 'Función Pública (2020, p. 87); Bravo Carrasco (2009, p. 29).', 'Técnica'],
  ['Proceso', 'Conjunto de actividades e interacciones que transforma entradas en salidas que agregan valor a sus destinatarios.', 'Bravo Carrasco (2009, p. 27); ISO 9000:2000, como se citó en Beltrán Sanz et al. (2002, p. 14).', 'Técnica'],
  ['Proyecto', 'Esfuerzo temporal organizado para alcanzar objetivos y resultados específicos dentro de un plazo; puede usar, crear o mejorar procesos.', '—', 'Operativa'],
  ['Entrada', 'Lo que el proceso trata o transforma: solicitudes, documentos, información del caso, materiales.', 'Mallar (2010, sección Elementos del proceso); Función Pública (2020, p. 54).', 'Técnica'],
  ['Recurso', 'Factor que ejecuta la transformación sin ser su objeto: personas, infraestructura, tecnología, información de apoyo.', 'Mallar (2010, sección Elementos del proceso).', 'Técnica'],
  ['Insumo', 'Entrada que se consume o se incorpora a la salida.', 'Función Pública (2020, pp. 54, 84).', 'Técnica'],
  ['Salida', 'Resultado de la transformación que hace el proceso; puede ser intermedia o final.', 'Función Pública (2020, p. 54); Beltrán Sanz et al. (2002, p. 31).', 'Técnica'],
  ['Producto', 'Salida conforme que un proceso o proyecto entrega a su destinatario, interno o externo.', 'Uso legal en Ley 2166, art. 47, y Ley 10159, art. 28.', 'Operativa'],
  ['Bien', 'Salida tangible, almacenable y transportable; su producción se separa de su consumo.', 'Mallar (2010, sección Elementos del proceso).', 'Técnica'],
  ['Servicio', 'Salida intangible que actúa sobre la persona; producción y consumo son simultáneos.', 'Mallar (2010, sección Elementos del proceso).', 'Técnica'],
  ['Resultado', 'Cambio en la situación de las personas al que contribuyen los productos y servicios entregados.', '—', 'Operativa'],
  ['Impacto', 'Efecto más amplio y duradero en el cantón, en el que influyen factores externos.', '—', 'Operativa'],
  ['Valor público', '«Capacidad de la Administración Pública para dar respuesta a problemas relevantes de la población…».', 'Ley 10159, art. 5, inciso w.', 'Mandato'],
  ['Indicador', 'Soporte de información, habitualmente numérico, que representa una magnitud y permite decidir sobre las variables del proceso.', 'Beltrán Sanz et al. (2002, p. 35).', 'Técnica'],
  ['Meta', 'Cantidad de una salida asignada a una persona o unidad para un periodo, medible con indicadores cuantitativos.', 'Ley 10159, arts. 28 y 29.', 'Mandato y operativa'],
  ['Plazo', 'Fecha de entrega de la salida asignada.', 'Ley 10159, art. 29 («plazos de entrega»).', 'Mandato'],
  ['Tiempo estimado de ejecución', 'Duración prevista para elaborar la salida asignada.', 'Ley 10159, art. 29 («tiempo estimado para su elaboración»).', 'Mandato'],
  ['Calidad', 'Grado en que una salida cumple sus requisitos legales, técnicos y de servicio.', 'Ley 10159, art. 4, inciso d (excelencia y máxima calidad).', 'Operativa'],
  ['Eficacia', 'Extensión en que se realizan las actividades planificadas y se alcanzan los resultados planificados.', 'ISO 9000:2000, como se citó en Beltrán Sanz et al. (2002, p. 34).', 'Técnica'],
  ['Eficiencia', 'Relación entre el resultado alcanzado y los recursos utilizados.', 'ISO 9000:2000, como se citó en Beltrán Sanz et al. (2002, p. 34).', 'Técnica'],
  ['Economía', 'Obtener los recursos en la cantidad y calidad debidas al menor costo razonable.', 'Principio enunciado en Ley 8422, art. 3, sin definición legal.', 'Operativa'],
  ['Productividad', 'Relación entre las salidas conformes y el tiempo o los recursos empleados.', '—', 'Operativa'],
]));
c.push(P('Ninguna de estas definiciones establece una jerarquía universal. Una actividad puede producir una salida intermedia, un proceso puede tener varias salidas, y una salida intermedia bien definida y asignada puede ser la meta evaluable de una persona.'));

c.push(H1('5. Figura 9 corregida'));
c.push(P('La figura ocupa dos páginas. El panel A reúne lo que las fuentes dicen que es un proceso, cómo funciona y su ciclo de gestión; el panel B, el fundamento jurídico en el orden de la obra, el sistema de procesos y los criterios de evaluación con su base legal.'));
c.push(img('/tmp/inf/c4_proceso_a.png', 16));
c.push(img('/tmp/inf/c4_proceso_b.png', 16));
c.push(PIE('Figura 9. Anatomía de un proceso y mapa de procesos de una municipalidad costarricense.'));
c.push(H1('6. Figura 13 corregida'));
c.push(P('La figura ocupa dos páginas. El panel A va de la actividad a los productos, servicios y resultados. El panel B dibuja una por una las obligaciones operativas de la Ley 2166 (arts. 47 y 48) y de la Ley 10159 (arts. 27, 28 y 29): quién las cumple (superior de la dependencia, jefatura y superior jerárquico, cada persona servidora incluido el nivel directivo, administración municipal), en qué momento del año, con qué base en cada ley y con qué consecuencia.'));
c.push(img('/tmp/inf/c4_contraste_a.png', 16));
c.push(img('/tmp/inf/c4_contraste.png', 16));
c.push(tabla([['N.°', 0.4], ['Obligación', 2.6], ['Sujeto', 1.6], ['Momento', 1.1], ['Base', 1.9], ['Consecuencia', 1.2]], [
 ['1', 'Definir procesos, proyectos, productos y servicios, conforme a la normativa y a los planes', 'Superior de la dependencia', 'Inicio del año', 'L2166, art. 47; L10159, art. 28', '—'],
 ['2', 'Distribuir a todo el personal entre procesos, proyectos, productos y servicios', 'Jefatura', 'Inicio del año', 'L2166, art. 48; L10159, art. 29', '—'],
 ['3', 'Fijar metas individuales de productos y servicios vinculadas a procesos y proyectos', 'Jefatura', 'Inicio del año', 'L2166, art. 47; L10159, art. 28', '—'],
 ['4', 'Indicadores cuantitativos, plazos de entrega y tiempo estimado', 'Jefatura', 'Inicio del año', 'L2166, arts. 47-48; L10159, arts. 28-29', '—'],
 ['5', 'Ejecutar el trabajo asignado', 'Persona servidora', 'Durante el año', 'L10159, art. 29; CM, art. 156, inciso b', '—'],
 ['6', 'Registrar a diario las actividades vinculadas a procesos, proyectos y productos', 'Persona servidora', 'Cada día', 'L2166, art. 48; L10159, art. 29', '—'],
 ['7', 'Mantener al día la información para la evaluación', 'Persona servidora, incluido el nivel directivo', 'Cada día', 'L2166, art. 48; L10159, art. 29', 'Incumplimiento tipificado como falta grave; su determinación requiere procedimiento y responsabilidad acreditada'],
 ['Condición de 6 y 7', 'El registro se hace exclusivamente durante la jornada laboral', 'Persona servidora', 'Cada día', 'L10159, art. 29 (no figura en L2166)', '—'],
 ['—', 'Establecer y poner a disposición el sistema informático', 'Administración', 'Inicio y durante el año', 'L2166, art. 48; L10159, art. 29', '—'],
 ['8', 'Dar seguimiento al plan de trabajo anual', 'Superior jerárquico', 'Durante el año', 'L2166, art. 48; L10159, art. 29', 'Incumplimiento tipificado como falta grave; su determinación requiere procedimiento y responsabilidad acreditada'],
 ['9', 'Evaluar objetivamente: metas individuales y, en los niveles directivos, metas y objetivos institucionales. Al servicio de la mejora continua y del desarrollo integral de las personas servidoras (L10159, art. 27)', 'Jefatura y superior jerárquico', 'Durante el año y al cierre', 'L10159, arts. 27-28; L2166, art. 47', '—'],
]));
c.push(PIE('Figura 13. De la actividad municipal a los productos, servicios y resultados.'));

c.push(H1('7. Pies de figura definitivos'));
c.push(B('Figura 9. Anatomía de un proceso y mapa de procesos de una municipalidad costarricense.'));
c.push(B('Figura 13. De la actividad municipal a los productos, servicios y resultados.'));
c.push(P('Las fuentes y las notas aclaratorias van dentro de cada figura, al pie, como en el resto del libro.'));

c.push(H1('8. Texto explicativo corregido'));
c.push(P('Estos son los párrafos del capítulo 4 que cambiaron, tal como quedan en el libro (versión final87). El resto del capítulo se conservó.'));
for (const p of par) c.push(P(p));

c.push(H1('9. Validación con dos casos municipales'));
c.push(H2('Licencia municipal para una actividad lucrativa'));
c.push(tabla([['Elemento', 1.3], ['Solicitud aprobada', 3], ['Solicitud denegada', 3]], [
  ['Necesidad', 'Ejercer una actividad lucrativa (CM, art. 88).', 'La misma.'],
  ['Requisitos legales', 'Requisitos legales y reglamentarios; ubicación permitida (CM, art. 90).', 'La actividad es contraria a la ley, no llena requisitos o no se permite en esa ubicación (CM, art. 90).'],
  ['Proveedores', 'Persona solicitante; instituciones que emiten los documentos exigidos.', 'Los mismos.'],
  ['Entradas', 'Solicitud, documentos, información del local.', 'Las mismas.'],
  ['Actividades y decisiones', 'Revisar requisitos, inspeccionar, pedir criterio técnico, decidir; si falta algo, prevenir y volver a revisar.', 'Las mismas; la decisión es denegar con motivación.'],
  ['Recursos', 'Personal, sistema de información, vehículos de inspección.', 'Los mismos.'],
  ['Controles', 'Ley, reglamento, plazo de treinta días naturales (CM, art. 89).', 'Los mismos.'],
  ['Responsabilidades', 'Superior de la dependencia: define el proceso (Ley 10159, art. 28); jefatura: asigna y da seguimiento (art. 29); responsable del proceso: coordina con inspección y criterio técnico.', 'Las mismas.'],
  ['Salidas intermedias', 'Informe de inspección; criterio técnico (destinatario inmediato: la dependencia que resuelve).', 'Las mismas.'],
  ['Salida final', 'Resolución que otorga la licencia.', 'Resolución denegatoria motivada: salida conforme aunque la persona quede insatisfecha.'],
  ['Destinatarios', 'Persona solicitante (inmediato); comunidad (beneficiario final).', 'Los mismos.'],
  ['Indicadores, plazos y tiempos', 'Días hábiles de respuesta; proporción resuelta en plazo; tiempo estimado por expediente.', 'Los mismos, más la proporción de denegatorias que se mantienen al ser recurridas.'],
  ['Resultado y valor público', 'Actividades que funcionan con seguridad jurídica; contribución al valor público condicionada por factores externos.', 'Protección del interés público y de terceros; misma condición.'],
]));
c.push(P('El modelo funciona en ambos casos sin cambiar de estructura: la decisión desfavorable es una salida conforme, la satisfacción de la persona mide la calidad del servicio y no su validez, y el tiempo de respuesta se mide igual. Si el plazo vence sin respuesta y se cumplieron los requisitos, la ley permite al solicitante establecer su actividad (CM, art. 89): el proceso falló aunque la persona obtenga lo que pidió.'));
c.push(H2('Contratación de materiales para el mantenimiento vial'));
c.push(P('Proveedores: la unidad técnica, que formula la necesidad, y las empresas oferentes. Entradas: la solicitud con especificaciones y el contenido presupuestario. Actividades: preparar el pliego, recibir y evaluar ofertas, adjudicar, formalizar. Salidas intermedias: el pliego y el informe de evaluación. Salida final: el contrato o la orden de compra, que recibe la unidad técnica. Es un producto interno, con destinatario inmediato interno, y su finalidad pública se cumple más adelante, cuando el camino queda en buen estado. El modelo reconoce ese producto sin exigir que un habitante lo reciba y sin perder de vista para qué existe.'));
c.push(H2('Caso de Bravo Carrasco'));
c.push(P('Se verificó en la obra (Bravo Carrasco, 2009, pp. 182-183). El autor relata la renovación de su licencia de conducir en una municipalidad chilena: tres visitas y esperas de cien minutos, con personal que hacía su mejor esfuerzo, bajo el título «Es problema del proceso, no de las personas». Se conserva en el libro con esa descripción. No es un caso de licencia comercial; por eso la validación de arriba usa el régimen costarricense.'));

c.push(H1('10. Auditoría adversarial'));
c.push(H2('Desde la ingeniería industrial'));
c.push(B('El panel A recoge la definición de proceso de las fuentes (actividades ordenadas y repetitivas que transforman entradas en salidas que agregan valor, realizadas por personas con tecnología e información), sus rasgos (responsable, ciclo de Deming, cruza dependencias, responde al qué, tiempo como variable crítica), los niveles de macroproceso a tarea y el ciclo de gestión: identificar, describir, ejecutar y controlar, seguir y medir, mejorar o rediseñar.'));
c.push(B('El proceso se dibuja atravesando dependencias, con decisión y retorno, y la leyenda advierte que es de alto nivel.'));
c.push(B('Las flechas tienen cuatro significados distintos y una leyenda. El PHVA tiene entrada (lo que se mide) y salida (al proceso).'));
c.push(B('La figura 13 separa salida, conformidad, entrega, uso y efectos, y declara que las flechas de resultados significan «contribuye a». Su panel B atribuye cada obligación de la ley a un sujeto y a un momento; «ejecutar el trabajo» no está expresado como deber en esos artículos y se funda en el art. 29 de la Ley 10159 (lo asignado particularmente) y en el art. 156, inciso b, del Código Municipal.'));
c.push(H2('Desde el derecho municipal'));
c.push(B('Ningún órgano ni oficina aparece como proceso; la leyenda lo dice. El responsable del proceso no recibe potestades: coordina con las atribuciones que se le confieran, y la jerarquía queda en la alcaldía (CM, art. 17, inciso a).'));
c.push(B('La auditoría interna está fuera del ciclo de gestión y con su independencia expresa (Ley 8292, art. 25).'));
c.push(B('El presupuesto aparece en dos niveles, sin contradecir las competencias del Concejo y de la alcaldía ni el control de la Contraloría (CP, art. 175).'));
c.push(B('Ninguna corrección toca familias de puestos, funciones exclusivas y excluyentes, escalas ni metodologías salariales.'));
c.push(H2('Desde la evaluación académica'));
c.push(B('Cada cita textual del capítulo se cotejó contra su fuente con número de página; Zaratiegui (1999) y Medina León et al. (2009) se descargaron de repositorios abiertos y todas sus citas coinciden con su página.'));
c.push(B('Las normas técnicas ISO se citan solo como las recoge una fuente consultada y no se presentan como obligatorias para las municipalidades.'));
c.push(B('Las definiciones sin fuente verificable están marcadas como operativas.'));
c.push(H2('Comprobaciones finales'));
c.push(tabla([['Comprobación', 4], ['Resultado', 1.4]], [
  ['Ningún servicio aparece como etapa previa a un producto.', 'Cumple'],
  ['Ningún producto depende de su recepción directa por la ciudadanía.', 'Cumple'],
  ['Ninguna oficina se confunde con un proceso.', 'Cumple'],
  ['Ningún responsable técnico recibe potestades jurídicas inexistentes.', 'Cumple'],
  ['Ningún resultado se confunde con una actividad.', 'Cumple'],
  ['Ningún impacto se presenta como consecuencia automática.', 'Cumple'],
  ['Ningún indicador de proceso se confunde con una evaluación individual.', 'Cumple'],
  ['Ninguna norma técnica se presenta como obligación legal.', 'Cumple'],
  ['Ninguna modificación afecta escalas salariales municipales.', 'Cumple'],
  ['Las disposiciones del texto corregido siguen el orden argumentativo.', 'Cumple en los párrafos corregidos'],
]));

c.push(H1('11. Referencias consultadas'));
const R = [
  'Beltrán Sanz, J., Carmona Calvo, M. A., Carrasco Pérez, R., Rivas Zapata, M. A., & Tejedor Panchon, F. (2002). _Guía para una gestión basada en procesos_. Instituto Andaluz de Tecnología.',
  'Bravo Carrasco, J. (2009). _Gestión de procesos_ (Ed. rev. y act.). Editorial Evolución.',
  'Código Municipal [CM]. Ley N.° 7794 de 1998. Arts. 13, 17, 88, 89, 90, 156 y 157.',
  'Constitución Política de la República de Costa Rica [CP]. 7 de noviembre de 1949. Arts. 9, 11, 50, 51, 56, 169 a 175, 191 y 192.',
  'Departamento Administrativo de la Función Pública. (2020). _Guía para la gestión por procesos en el marco del modelo integrado de planeación y gestión (MIPG)_ (Versión 1).',
  'Ley contra la Corrupción y el Enriquecimiento Ilícito en la Función Pública. Ley N.° 8422 de 2004. Art. 3.',
  'Ley de Salarios de la Administración Pública. Ley N.° 2166 de 1957. Arts. 47 y 48.',
  'Ley General de Control Interno. Ley N.° 8292 de 2002. Arts. 14, 18 y 25.',
  'Ley General de la Administración Pública [LGAP]. Ley N.° 6227 de 1978. Arts. 9, 10, 113, 114 y 211.',
  'Ley Marco de Empleo Público. Ley N.° 10159 de 2022. Arts. 1, 4, 5, 13, 21, 27, 28, 29, 31 y 33.',
  'Mallar, M. Á. (2010). La gestión por procesos: Un enfoque de gestión eficiente. _Visión de Futuro_, _13_(1). https://www.redalyc.org/articulo.oa?id=357935475004',
  'Medina León, A., Nogueira Rivera, D., & Hernández Nariño, A. (2009). Relevancia de la gestión por procesos en la planificación estratégica y la mejora continua. _Eídos_, (2), 65-72.',
  'Zaratiegui, J. R. (1999). La gestión por procesos: Su papel e importancia en la empresa. _Economía Industrial_, (330), 81-88.',
];
for (const r of R) c.push(new Paragraph({ spacing: { after: 100, line: LINE }, indent: { left: 720, hanging: 720 }, children: runs(r) }));

c.push(H1('12. Cuestiones pendientes de validación profesional'));
c.push(B('**Ingeniería industrial.** Revisión de las dos figuras por una persona profesional en la materia, en particular la notación de flechas (dirección y control arriba, recursos abajo). Bravo Carrasco (2009, p. 32) recomienda mapas sin flechas salvo lo excepcional; el panel B sigue a Beltrán Sanz et al. y a Función Pública, que muestran interacciones.'));
c.push(B('**Normas ISO.** Las definiciones de ISO 9000 vienen de la edición 2000, citada por Beltrán Sanz et al. (2002). Conviene cotejarlas con la edición vigente, y verificar contra el texto oficial cualquier uso de ISO 9001, ISO 18091, ISO 21502 o BPM CBOK, que no se consultaron.'));
c.push(B('**Definiciones operativas.** Función, operación, proyecto, producto, resultado, impacto, calidad, economía y productividad quedaron como definiciones del libro. La de proyecto es la que más gana con una fuente técnica verificada.'));
c.push(B('**Derecho municipal.** Que el caso de la licencia refleje la práctica del reglamento de licencias de cada municipalidad, y que la clasificación del presupuesto en dos niveles no contradiga la normativa presupuestaria de la Contraloría.'));
c.push(B('**Fuentes sin cotejo automático.** Vílchez Ordoñez y Sánchez Davila (2021) no está en el proyecto; sus dos citas textuales del capítulo 4 no se pudieron cotejar.'));
c.push(B('**Paginación.** El Tomo I queda en 619 páginas en LibreOffice (unas 571 en Word). Conviene confirmar en Word que no hay huecos alrededor de las figuras 9 y 13.'));

const doc = new Document({
  styles: { default: { document: { run: { font: FONT, size: 24 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 30, bold: true, color: '1F4E79' }, paragraph: { spacing: { before: 360, after: 160 }, outlineLevel: 0, keepNext: true } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 26, bold: true, color: '1E2A38' }, paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 1, keepNext: true } }] },
  numbering: { config: [{ reference: 'vi', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 300 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1417, bottom: 1417, left: 1417, right: 1417 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 20 })] })] }) },
    children: c }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2], b); console.log('ok'); });
