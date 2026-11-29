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
c.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120, line: LINE }, children: [new TextRun({ text: 'Seguridad Municipal 360° — Tomo II', font: FONT, size: 28, bold: true })] }));
c.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120, line: LINE }, children: [new TextRun({ text: 'Informe de auditoría científica y editorial', font: FONT, size: 32, bold: true })] }));
c.push(P('Etapa 1 de 3: anexos A y B y conclusión · versión del libro: final94 · 29 de noviembre de 2026', { center: true }));
c.push(H1('Alcance de esta etapa'));
c.push(P('La intervención se hizo sobre el anexo A, el anexo B y la conclusión, que cierran el Tomo II. Los temas 19 a 36 se auditan en las etapas 2 y 3. El Tomo I no se modificó: la conclusión y el anexo B lo usan como referencia, en especial la figura 13 del capítulo 4. Se conservaron la tesis, la definición de lo local, el modelo de la célula y la red, los cuadrantes, los treinta y seis temas, las metáforas y la voz del autor.'));
c.push(P('Las fichas técnicas de los indicadores quedaron fuera del libro, como decidió el autor, en la matriz de operacionalización. El anexo A remite a ella por código.'));
c.push(H1('Problemas encontrados y correcciones'));
c.push(tabla([['Ubicación', 1.3], ['Problema', 3], ['Corrección', 3], ['Fundamento', 2]], [
 ['Anexo A, introducción', 'No identificaba la edición de los instrumentos examinados; no distinguía ausencia de medición de ausencia de prestación.', 'Se nombra el IGSM 2025 de la Contraloría, sus fichas y su tabla de datos. Se añade que la falta de registro no prueba que la prestación falte ni que el deber se incumpla.', 'Prompt 7.1. Edición verificada en las fuentes del libro (informe DFOE-LOC-SGP-00002-2025).'],
 ['Anexo A, encabezados', '«Lo que hoy se mide» y «Lo que queda sin medir» sugerían una afirmación sobre todo el país.', '«Lo que miden los instrumentos examinados» y «Lo que esos instrumentos no registran».', 'Prompt 7.1.'],
 ['Anexo A, filas 3, 6, 9, 30 y 31', '«Nada», «Casi nada».', '«Ningún indicador», «No lo examinan como servicio», «Solo…».', 'Falta de evidencia no es evidencia de inexistencia.'],
 ['Anexo A, cuarta columna', 'Indicadores sin código ni clase; seis indicadores del texto no tenían fila en la matriz de operacionalización (9.2, 18.2, 29.2, 30.3, 31.3, 32.1).', 'Cada indicador lleva código y clase. La matriz pasa de 74 a 80 filas, con los mismos códigos.', 'Prompt 7.2 y 7.3; trazabilidad.'],
 ['Anexo A, clasificación', '15.2 (ejecución presupuestaria), 21.2 (casos recibidos por el Patronato) y 22.1 (propuestas ejecutadas) figuraban como resultados.', 'Se clasifican como proceso (ejecución presupuestaria), producto (referencia efectiva) y producto.', 'Ejecución no es eficacia; una salida entregada no es un resultado.'],
 ['Anexo A, reglas', 'La tercera regla afirmaba que un indicador bien formulado no puede mejorar mientras empeora el servicio.', 'Se reformula: ningún indicador se lee solo; cada fila combina indicadores que se controlan entre sí; se dan ejemplos de riesgo. La primera regla incorpora qué prueba cada clase.', 'Prompt 7.3 y 7.4.'],
 ['Anexo A, cierre', '«Casi todos salen de registros que la municipalidad ya lleva».', '«La mayoría puede construirse con registros…».', 'Afirmación empírica no demostrada.'],
 ['Anexo B', 'No conectaba con la planificación y el presupuesto municipales ni con el ciclo legal del trabajo; el diagnóstico podía leerse como prueba de incumplimiento; la validación no tenía criterios de refutación.', 'Se integran, dentro de los cuatro pasos: necesidades, competencias, brechas, priorización, riesgos, plan de desarrollo y PAO, presupuesto, definición de procesos, asignación con metas, plazos y tiempos, registro diario en jornada laboral, seguimiento, evaluación objetiva, informe de labores y mejora. Se añade la adaptabilidad y una validación en siete elementos con criterios de confirmación, revisión y refutación.', 'CM, arts. 13, inciso l, y 17, incisos a, g e i; Ley 2166, art. 47; Ley 10159, arts. 27-29; prompt 9.'],
 ['Conclusión, recorrido', 'No mencionaba la relación entre los dos tomos.', 'Una oración que la explica.', 'Prompt 13.'],
 ['Conclusión, sexta regularidad', 'Definía el producto como lo que recibe la persona, en contradicción con la figura 13.', 'El producto se entrega a un destinatario que, al final de la cadena, es la persona.', 'Coherencia con el Tomo I.'],
 ['Conclusión, seis preguntas', 'Los indicadores de deterioro podían producir falsos positivos.', 'Se precisa cuándo cuentan (restricción legal, naturaleza del caso, competencia municipal) y se distingue señal de alerta, deficiencia demostrada e incumplimiento acreditado.', 'Prompt 10.'],
 ['Conclusión, volver a las dos personas', 'Atribuía lo prestado a «la persona servidora»; no contemplaba la denegatoria fundada.', 'Nombra el proceso y las personas servidoras, y reconoce la denegatoria fundada.', 'Prompt 8; LGAP, arts. 11 y 136.'],
 ['Conclusión, mapa abierto', 'No enunciaba preguntas abiertas.', 'Tres preguntas abiertas.', 'Prompt 13.'],
]));
c.push(H1('Fuentes verificadas en esta etapa'));
for (const s of ['Código Municipal, arts. 13 (incisos a, b y l) y 17 (incisos a, g e i): texto vigente en la colección normativa del proyecto.','Ley 2166, arts. 47 y 48; Ley 10159, arts. 27, 28 y 29: texto vigente.','LGAP, arts. 11 y 136: texto vigente.','Índice de Gestión de Servicios Municipales 2025 (Contraloría): edición y número de informe según las fuentes del libro.']) c.push(B(s));
c.push(P('El verificador del libro cotejó las citas de los anexos (2 citas, sin errores) y de la conclusión (28 citas, sin errores).'));
c.push(H1('Cambios en la extensión'));
c.push(P('El Tomo II pasó de 506 a 509 páginas en LibreOffice (unas 469 en Word). Los tres párrafos nuevos del anexo B y las precisiones de la conclusión justifican el aumento: integran el ciclo legal del trabajo, la adaptabilidad y la validación que pide el protocolo.'));
c.push(H1('Integridad'));
c.push(P('El texto, el XML y las imágenes de los tomos son idénticos a los del libro completo; los índices conservan sus 1548 relaciones (una más: la Ley 2166 ahora figura también en los anexos).'));
c.push(H1('Pendientes y limitaciones'));
for (const s of ['Las fichas de los indicadores de los temas 19 a 36 se completan en las etapas 2 y 3, con su fundamento jurídico específico, factores externos y riesgos propios. Los campos genéricos de la matriz quedan marcados como tales.','Las seis filas nuevas de la matriz están marcadas «Pendiente de ficha específica» en riesgos y control.','No se consultó el texto oficial de ninguna norma ISO.','El modelo sigue sin validación empírica; el anexo B lo dice expresamente.']) c.push(B(s));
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
