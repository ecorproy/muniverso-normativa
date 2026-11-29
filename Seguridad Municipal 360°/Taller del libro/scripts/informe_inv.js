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


const c = [];
c.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120, line: LINE }, children: [new TextRun({ text: 'Seguridad Municipal 360°', font: FONT, size: 28, bold: true })] }));
c.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120, line: LINE }, children: [new TextRun({ text: 'Informe de investigación jurídica, epistemológica y metodológica sobre la medición municipal', font: FONT, size: 30, bold: true })] }));
c.push(P('Versión del libro: final101 · 29 de noviembre de 2026', { center: true }));

c.push(H1('La pregunta y el norte'));
c.push(P('La investigación partió de una pregunta del autor: si lo local es un concepto jurídico indeterminado, ¿cómo se ha decidido qué medir para evaluar la gestión de las municipalidades costarricenses, y qué puede concluirse de esas mediciones respecto del artículo 169 de la Constitución? El autor fijó el norte del trabajo en estos términos: **no basta con medir qué tan bien hacen las municipalidades lo que hacen; también hay que determinar si hacen todo lo que jurídicamente les corresponde.**'));
c.push(P('El trabajo siguió diez fases con aprobación del autor en cada una. Por decisión del autor, la reconstrucción histórica de los instrumentos quedó fuera: se examinaron solo los vigentes. Las decisiones están en la matriz de trazabilidad.'));

c.push(H1('Resultado sobre la hipótesis inicial'));
c.push(tabla([['Parte de la hipótesis', 2.2], ['Resultado', 1.2], ['Fundamento', 3]], [
 ['La indeterminación de lo local no impide medir la gestión municipal, pero exige delimitar el objeto de la medición.', 'Confirmada', 'La Sala reconoció el concepto indeterminado y su precisión por ley o caso por caso (voto 1997-006469, cons. IV). La técnica del núcleo, el halo y la zona negativa (Leiva Poveda, 2016) permite delimitar sin definir. El IGSM delimita expresamente su objeto.'],
 ['Evaluar los servicios prestados o seleccionados no equivale a evaluar el cumplimiento integral del artículo 169.', 'Confirmada documentalmente', 'Objetivo del IGSM: «determinar el estado de la gestión de los principales servicios municipales». Su guía dispone que el servicio que la municipalidad no brinda no afecta la evaluación, porque «solo se evaluarán los servicios que son ofrecidos por la institución» (guía, p. 6).'],
 ['Una evaluación que se aproxime al cumplimiento integral debe considerar lo que jurídicamente corresponde, incluidas las omisiones.', 'Propuesta doctrinal fundada, no hallazgo empírico', 'Se apoya en la lógica de la evidencia de contenido y de la validez de las interpretaciones; su utilidad práctica depende de la validación que propone el anexo B.'],
 ['Las municipalidades orientan su gestión hacia lo que se mide (circularidad).', 'Riesgo documentado, no demostrado', 'Evidencia documental de efectos (Ley 9848, art. 10; reglamentos de Alajuelita y Puriscal) y respaldo teórico (Campbell, 1976/2011; Bonnefoy y Armijo, 2005). No se halló evidencia causal costarricense.'],
]));

c.push(H1('Hallazgos jurídicos y doctrinales'));
for (const s of [
 'Lo local es indeterminado pero determinable. La Sala Constitucional lo precisa por ley o por el examen del caso (voto 1997-006469) y lo concibe como reserva genérica de competencia (voto 1999-005445). En los votos sobre servicios que recorre el libro, la Sala mide el cumplimiento por la solución que llega a la persona, no por la diligencia aparente de la oficina.',
 'Leiva Poveda (2016) advirtió dos trampas de una definición general. La segunda es directamente pertinente: tomar como parámetro a las municipalidades con más recursos haría que las demás fueran cuestionadas «por incurrir en conductas omisivas». Por decisión del autor, el parámetro de la omisión es el deber determinable de cada municipalidad, nunca la comparación con otra.',
 'Leiva Poveda (2018), como se citó en Cortés García (2026, cap. 32), actualiza los cinco controles no jerárquicos y estima que alcanzan «casi el cien por ciento de la actividad municipal». Por decisión del autor, la identificación de omisiones se presenta como herramienta de planificación de la propia municipalidad y no como un control externo.',
 'Cortés García (2026, cap. 12), con la resolución 365-2019 de la Sección Tercera, distingue el silencio negativo de la conducta omisiva, que es incumplimiento del deber legal y se rige por las reglas de la inactividad. El libro extiende esa distinción a los deberes de prestación y lo dice como extensión propia.',
 'No se halló en la colección del proyecto ninguna sentencia ni dictamen que se pronuncie sobre el alcance de los índices de la Contraloría frente al artículo 169. No se afirma que no exista.',
]) c.push(B(s));

c.push(H1('Los instrumentos examinados'));
c.push(tabla([['Instrumento', 1.5], ['Objeto declarado', 2.2], ['Qué permite inferir y qué no', 2.6]], [
 ['IGSM 2025 (CGR, informe DFOE-LOC-SGP-00002-2025; fichas; guía s. f.)', 'Estado de la gestión de los principales servicios municipales; nivel de madurez. 159 indicadores y prácticas, 10 servicios, ejes de salubridad, desarrollo urbano y servicios sociales. Planificación 50 %, ejecución 30 %, evaluación 20 %. Respuestas del enlace municipal con expediente de respaldo.', 'Permite inferir cómo se gestionan los servicios que la municipalidad presta. No permite inferir nada sobre los servicios no prestados, que por regla no afectan la nota, ni sobre los temas fuera de sus diez servicios, ni sobre el resultado en la persona.'],
 ['ICM 2026 (CGR)', 'Eficacia y eficiencia en el cumplimiento de las disposiciones de la Contraloría, más prácticas institucionales.', 'Permite inferir el cumplimiento de disposiciones del órgano contralor. No se refiere a los temas del libro.'],
 ['Estado de la Nación (residuos), IFAM, MIDEPLAN, Competitividad, seguridad ciudadana', 'Gestión de residuos desde la ley que la regula; fichas cantonales; desarrollo del cantón; condiciones para producir; tasas de delitos.', 'Válidos para su objeto. Salvo el del Estado de la Nación, ninguno parte de las obligaciones municipales para decidir qué medir.'],
]));
c.push(P('El fundamento legal del IGSM no aparece declarado en el informe ni en la guía revisados. La Ley 7428, art. 17, encarga a la Contraloría el control de eficiencia «de acuerdo con la disponibilidad de sus recursos», lo que explica que el instrumento sea selectivo; la vinculación expresa del IGSM con esa norma queda pendiente de confirmar.'));

c.push(H1('Fundamento metodológico'));
for (const s of [
 'Ancla principal, por decisión del autor: Bonnefoy y Armijo (2005), CEPAL/ILPES. Los indicadores de insumo y producto predominan porque son más fáciles de construir (p. 28); las listas de indicadores intermedios no informan sobre lo relevante (p. 74); los indicadores pueden crear incentivos perversos (p. 76).',
 'AERA, APA y NCME (2014), solo para una idea y con la cautela de su origen en las pruebas educativas y psicológicas: la validez es propiedad de la interpretación de los resultados para un uso (p. 11), y quien propone una interpretación distinta de la prevista carga con su prueba (p. 13). Aplicado al IGSM: leer su nota como evaluación del artículo 169 es una interpretación que el índice no hace.',
 'Campbell (1976/2011, p. 34): cuanto más se usa un indicador cuantitativo para decidir, más presión recibe y más puede distorsionar el proceso que vigila. Se usa como riesgo, no como hecho.',
 'No se obtuvo texto completo de Bevan y Hood (2006), y no se citó.',
]) c.push(B(s));

c.push(H1('Contrastación de los 36 temas'));
c.push(P('La matriz de contrastación, fuera del libro, compara cada tema con el IGSM 2025 en 20 columnas. Resultado: cobertura parcial en 15 temas, indirecta en 17 y sin cobertura identificada en el instrumento en 4 (alimentación, final de la vida, personas migrantes y animales). Ningún tema tiene cobertura suficiente, lo que no es un defecto del índice, cuyo objeto declarado son diez servicios. No se calculó ningún puntaje global ni porcentajes. La clasificación de algunos temas entre parcial e indirecta es discutible y quedó pendiente de revisión del autor.'));
c.push(P('Frente a un deber caben cuatro situaciones: hacer bien lo que corresponde, hacerlo mal, hacer lo que no corresponde y dejar de hacer lo que corresponde. El IGSM capta las dos primeras dentro de su objeto; la tercera no es su objeto; la cuarta no puede captarla por diseño. La prueba del cien por ciento lo muestra: una nota perfecta prueba lo que está dentro del objeto del índice y nada de lo que queda fuera.'));

c.push(H1('Respuesta al criterio de aceptación'));
c.push(P('**¿En qué medida los instrumentos utilizados para evaluar la gestión municipal costarricense permiten determinar el cumplimiento del mandato del artículo 169?** En la medida de su objeto. El IGSM permite determinar con validez cómo gestiona cada municipalidad los servicios que presta dentro de los diez que examina; permite saber solo en parte, por sus indicadores de cobertura y satisfacción, si esos servicios llegan a la persona, y no permite saber si la municipalidad hace todo lo que jurídicamente le corresponde, porque lo que nunca se empezó no entra en su nota. La indeterminación de lo local no es la causa de ese límite: lo es la delimitación del objeto, que es legítima. Para aproximarse al mandato completo hay que partir del deber determinable de cada municipalidad, su titular y su exigibilidad, y solo después elegir el indicador.'));

c.push(H1('Aportación'));
c.push(P('La argumentación es una sistematización, una crítica metodológica de las interpretaciones posibles y una propuesta de operacionalización. No se declara inédita.'));
for (const s of [
 '**Demostrado documentalmente:** el objeto declarado del IGSM y la regla de exclusión de servicios no prestados; la diferencia entre el universo medido y el exigible en los 36 temas examinados.',
 '**Posibilidad teórica:** que la omisión municipal se identifique sistemáticamente partiendo del deber; que la medición oriente la gestión hacia lo medido.',
 '**Pendiente de validación empírica:** que el modelo detecte en un cantón real lo que dice detectar y que mejore el servicio (anexo B).',
 '**Para un abogado costarricense:** puede distinguir qué prueba y qué no prueba una nota del IGSM en un litigio o en una defensa; puede plantear la omisión como inactividad frente a un deber determinable, y no como ausencia de un dato.',
 '**Para una municipalidad:** puede identificar deberes que no tienen servicio, proceso ni registro, que ningún índice vigente le mostrará, y llevarlos a su planificación y presupuesto.',
]) c.push(B(s));

c.push(H1('Fuentes'));
c.push(P('**Verificadas** (texto completo o fuente oficial en la colección): IGSM 2025, informe, fichas y guía (con reconocimiento óptico de las páginas en imagen); ICM 2026; votos 1997-006469 y 1999-005445; Ley 7428, art. 17; Ley 9848, art. 10; Ley 10159, art. 28; Código Municipal, arts. 13, 17, 88 a 90; reglamentos de Alajuelita (2018) y Puriscal (2019); Leiva Poveda (2016); Cortés García (2026), caps. 12, 32 y 33; AERA et al. (2014); Bonnefoy y Armijo (2005); Campbell (1976/2011).'));
c.push(P('**Pendientes:** vinculación expresa del IGSM con una norma habilitante; texto de Leiva Poveda (2018) en fuente directa (se cita por Cortés García, 2026); institución que publica el Índice Cantonal de Seguridad Ciudadana 2025, que el libro atribuye al Observatorio de la Violencia conforme a las fuentes de sus cuadros; Bevan y Hood (2006).'));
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
