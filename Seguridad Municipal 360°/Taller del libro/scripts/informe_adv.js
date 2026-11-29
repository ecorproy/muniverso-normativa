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
c.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120, line: LINE }, children: [new TextRun({ text: 'Informe de auditoría adversarial final: el fundamento de la medición municipal', font: FONT, size: 30, bold: true })] }));
c.push(P('Versión del libro: final101 · 29 de noviembre de 2026', { center: true }));

c.push(H1('Alcance'));
c.push(P('Se sometió la nueva argumentación de ambos tomos a las trece perspectivas y a las quince objeciones del encargo, en su versión más fuerte. Se buscaron contradicciones, generalizaciones, errores jurídicos, problemas de atribución e inconsistencias entre tomos. Las correcciones demostradas se hicieron en las versiones final99 y final100; las que afectaban texto aprobado se consultaron antes con el autor. La auditoría la hizo el mismo asistente que redactó los textos: una lectura independiente sigue siendo recomendable.'));

c.push(H1('Errores encontrados y corregidos'));
c.push(tabla([['Ubicación', 1.3], ['Problema', 2.6], ['Corrección', 2.6]], [
 ['Anexo A y cap. 3', 'Decían que cada tema «termina» con la sección _Lo que hoy se mide_; va antes de la conclusión.', '«incluye, antes de su conclusión».'],
 ['Cap. 3', 'Generalizaba que la Sala mide el cumplimiento por la solución material.', 'Limitado a los votos sobre servicios que recorre el libro.'],
 ['Cap. 3', 'Afirmaba que ningún otro instrumento parte de las obligaciones; el índice del Estado de la Nación mide la gestión de residuos desde su ley (tema 29).', 'Excepción expresa.'],
 ['Cap. 4', '«Los instrumentos vigentes» no pueden ver la omisión: solo está demostrado para el IGSM.', '«el índice de gestión de servicios».'],
 ['Introducción y conclusión', 'La séptima tesis atribuía a todos los índices vigentes la regla que solo consta para el IGSM.', '«el principal de ellos»; «la nota del índice de gestión de servicios» (aprobado por el autor).'],
 ['Introducción, conclusión, figura 17, mapa del viaje', '«Séptima pregunta» y «séptima tesis» podían confundirse.', 'La pregunta de la regeneración pasa a «una más» (aprobado).'],
 ['Conclusión, «El mapa abierto»', 'Pedía a la Contraloría incorporar una pregunta a sus índices; podía leerse como más control externo.', '«si lo estima pertinente para su objeto» (aprobado).'],
 ['Mapa del cap. 3', 'Desde versiones anteriores listaba 10 de los 14 apartados y tenía dos renglones montados.', 'Regenerado con los 15 apartados actuales.'],
 ['Tomo II, numeración de figuras', 'Al actualizar los campos, la figura 16 se renumeraba como 1.', 'El campo reinicia en 16; índice del Tomo II con las figuras 16 a 19.'],
]));

c.push(H1('Las trece perspectivas'));
c.push(tabla([['Perspectiva', 1.4], ['Objeción más fuerte', 2.6], ['Resultado', 2.6]], [
 ['Magistrado constitucional', '¿Se atribuye a la Sala un estándar general de resultado?', 'Fundada en parte: corregido el alcance a los votos de servicios del libro. Las citas de 1997 y 1999 se usan en su contenido.'],
 ['Especialista en Derecho Municipal', '¿Se confunde necesidad con competencia?', 'No: el parámetro es el deber determinable; el anexo B separa titularidad, ejercicio y cumplimiento.'],
 ['Defensor de la posición de Leiva Poveda', 'Un catálogo de omisiones reproduce la definición que Leiva advirtió como peligrosa.', 'Se responde con su segunda trampa: nunca la comparación con otra municipalidad; mapa incompleto; herramienta propia y no control externo. Se matizó la frase sobre la Contraloría.'],
 ['Especialista de la Contraloría', 'El libro atribuye al IGSM una pretensión que no tiene.', 'Se cita el objetivo declarado y la regla de la guía; el texto dice que la nota «no está equivocada: responde a otra pregunta». Precisada la séptima tesis.'],
 ['Auditor de gestión pública', 'Medir omisiones genera indicadores sin línea de base.', 'Reconocido: la línea de base la fija cada municipalidad; el anexo B la exige antes de aplicar.'],
 ['Ingeniero industrial', '¿Cómo se mide un proceso que no existe?', 'El cap. 4 lo resuelve: el inventario de procesos parte del deber (Ley 10159, art. 28); la omisión aparece como proceso que falta.'],
 ['Especialista en estadística', 'Los indicadores de omisión no tienen denominador estable.', 'Las fichas usan valores absolutos y medianas cuando no hay denominador, y advierten sobre denominadores pequeños.'],
 ['Epistemólogo', 'Se trasladan conceptos psicométricos a índices administrativos.', 'Se toma solo la idea de que la validez es de la interpretación, con la cautela escrita en el texto.'],
 ['Investigador de políticas públicas', 'La circularidad se afirma sin evidencia.', 'No se afirma: figura como riesgo, con evidencia documental de efectos y una pregunta abierta en la conclusión.'],
 ['Persona titular de una alcaldía', 'El modelo agrega cargas.', 'No crea órganos ni plataformas; aplicación gradual. Su costo real no se ha medido.'],
 ['Especialista en planificación municipal', '¿Cómo entra al plan y al presupuesto?', 'Anexo B, paso 3, y figura 19: plan de desarrollo, plan anual operativo, presupuesto y ciclo legal del trabajo.'],
 ['Editor científico', 'Inconsistencias de numeración, mapas y anuncios.', 'Corregidas (tabla anterior). Las referencias tienen tres diferencias conocidas y justificadas.'],
 ['Crítico que considera innecesaria la obra', 'Basta con los índices oficiales.', 'Diferencia doctrinal legítima: los índices miden con validez su objeto; el libro responde a otra pregunta, la del deber completo. No se busca unanimidad.'],
]));

c.push(H1('Las quince objeciones'));
c.push(tabla([['Objeción', 2.4], ['¿Fundada?', 0.9], ['Respuesta', 3]], [
 ['1. Lo local es indeterminado, pero determinable.', 'Sí', 'El libro la adopta: es el núcleo epistemológico de la séptima tesis.'],
 ['2. No se necesita una definición universal para medir.', 'Sí', 'Adoptada en el cap. 3.'],
 ['3. Los instrumentos oficiales tienen objetos delimitados.', 'Sí', 'Adoptada; se citan objetivo y regla del IGSM; precisión de la tesis.'],
 ['4. La obra podría confundir evaluación parcial con integral.', 'Riesgo', 'Atendido: el texto distingue lo que la nota prueba y lo que no.'],
 ['5. Los 36 temas podrían no ser exhaustivos.', 'Sí', 'El libro lo dice: mapa incompleto; la matriz es universo examinado.'],
 ['6. Una necesidad no implica competencia.', 'Sí', 'Anexo B, paso 2; matriz con titular y naturaleza de la obligación.'],
 ['7. La ausencia de un indicador no demuestra omisión.', 'Sí', 'Anexo A y conclusión: la brecha es de medición.'],
 ['8. La ausencia de información no demuestra incumplimiento.', 'Sí', 'Deberes «no verificados» en el anexo B; fichas con códigos para dato faltante.'],
 ['9. Los resultados dependen de varias instituciones.', 'Sí', 'Factores externos en cada ficha; indicadores de contexto (18.2).'],
 ['10. Validez jurídica no es efectividad empírica.', 'Sí', 'Anexo B: el modelo no está validado; siete elementos de validación.'],
 ['11. La argumentación podría estar ya en la doctrina.', 'En parte', 'Los elementos existen (Leiva, Bonnefoy y Armijo, Campbell); el aporte es su sistematización y aplicación. No se declara inédita.'],
 ['12. Cargas administrativas innecesarias.', 'No demostrada', 'Sin órganos nuevos; registros existentes. Pendiente de medir.'],
 ['13. Costos superiores a beneficios.', 'No demostrable hoy', 'Requiere la validación empírica del anexo B.'],
 ['14. Comparación histórica con metodologías incompatibles.', 'No aplica', 'Por decisión del autor no se hizo historia; no se comparan calificaciones.'],
 ['15. Atribuir a la Contraloría pretensiones que no formuló.', 'Riesgo', 'Atendido con las precisiones A y C y la cita literal del objetivo del IGSM.'],
]));

c.push(H1('Limitaciones que subsisten'));
for (const s of [
 'La hipótesis de circularidad sigue sin evidencia causal costarricense.',
 'El modelo no tiene validación empírica en una municipalidad.',
 'La clasificación de algunos temas en la matriz de contrastación quedó pendiente de revisión del autor.',
 'Las fichas de los indicadores de los temas 1 a 18 conservan campos generales, salvo 9.2 y 18.2.',
 'La vinculación expresa del IGSM con su norma habilitante y la fuente directa de Leiva Poveda (2018) quedan pendientes.',
 'El Word del libro completo supera los 50 MB; conviene usar almacenamiento para archivos grandes en el repositorio.',
 'No se declara una calificación de la obra: este informe dice qué se corrigió y con qué fundamento.',
]) c.push(B(s));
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
