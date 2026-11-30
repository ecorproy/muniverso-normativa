"""Correcciones autorizadas por el autor (27-11-2026) a los índices especializados:
dos entradas con unidades omitidas y catorce fuentes citadas sin entrada."""
import re,copy,unicodedata
from docx.oxml.ns import qn
from indices import lee,T,S
UNIDADES_FALTANTES={'Decreto Ejecutivo N.° 43952':'capítulo 4','Voto N.° 2003-011382':'capítulo 3','Voto N.° 2021-024259':'capítulo 3','Ley N.° 9329,':'capítulo 3','Voto N.° 2024-032380':'capítulo 3','Voto N.° 2025-012894':'capítulo 3','Voto N.° 2026-000643':'capítulo 3','Voto N.° 2026-009053':'capítulo 3','Ley N.° 2166,':'anexos','Cortés García, E. (2026)':'capítulo 3','Programa Estado de la Nación. (2026). Armonía':'capítulo 3','Instituto de Fomento y Asesoría Municipal. (2025)':'capítulo 3','Ministerio de Planificación Nacional y Política Económica. (2025)':'capítulo 3','Consejo para la Promoción de la Competitividad. (2026)':'capítulo 3','Ley N.° 9848,':'capítulo 3','Índice de Gestión de Servicios Municipales 2025 (informe':'capítulo 3'}
EXTRA=[('Ley N.° 6227,', 'capítulo 1'), ('Ley N.° 8422,', 'capítulo 1'), ('Voto N.° 2003-011382', 'capítulo 1'), ('Ley N.° 7794,', 'capítulo 1'), ('Constitución Política', 'capítulo 1'), ('Ley N.° 6227,', 'capítulo 5'), ('Ley N.° 7755,', 'capítulo 5'), ('Ley N.° 7794,', 'capítulo 5'), ('Ley N.° 8828,', 'capítulo 5'), ('Ley N.° 9329,', 'capítulo 5'), ('Reglamento de financiamiento del Instituto de Fomento', 'capítulo 5'), ('Opinión jurídica OJ-103-1999', 'capítulo 5'), ('Dictamen C-032-2004', 'capítulo 5'), ('Opinión jurídica OJ-017-2010', 'capítulo 5'), ('Dictamen C-045-2012', 'capítulo 5'), ('Dictamen C-197-2012', 'capítulo 5'), ('Dictamen C-082-2015', 'capítulo 5'), ('Dictamen C-218-2020', 'capítulo 5'), ('Dictamen C-286-2021', 'capítulo 5'), ('Dictamen C-172-2023', 'capítulo 5'), ('Voto N.° 2025-041927', 'capítulo 5'), ('Oficio N.° 10500', 'capítulo 5'), ('Oficio N.° 11530', 'capítulo 5'), ('Dictamen C-007-2017', 'tema 21'), ('Dictamen C-182-2021', 'tema 21'), ('Dictamen C-126-2023', 'tema 21'), ('Dictamen C-169-2023', 'tema 21'), ('Ley N.° 7552,', 'tema 21'), ('Dictamen C-066-2024', 'tema 35'), ('Dictamen C-059-2025', 'tema 35'), ('Dictamen C-023-2026', 'tema 35'), ('Dictamen C-035-2026', 'tema 35'), ('Dictamen C-226-2019', 'tema 22'), ('Dictamen C-237-2019', 'tema 22'), ('Dictamen C-116-2025', 'tema 22'), ('Dictamen C-062-2020', 'tema 20'), ('Opinión jurídica OJ-157-2001', 'tema 25'), ('Ley N.° 8839,', 'tema 31'), ('Campbell, D. T. (2011)', 'capítulo 6'), ('Bonnefoy, J. C., & Armijo, M. (2005)', 'capítulo 6'), ('American Educational Research Association', 'capítulo 6'), ('Opinión jurídica OJ-157-2001', 'anexos'), ('Dictamen C-079-2022', 'anexos'), ('Dictamen C-066-2024', 'anexos'), ('Ley N.° 4240,', 'anexos'), ('Ley N.° 7509,', 'anexos'), ('Ley N.° 7935,', 'anexos'), ('Ley N.° 7794,', 'anexos'), ('Ley N.° 10159,', 'tema 25'), ('Ley N.° 7509,', 'tema 19'), ('Ley N.° 7739,', 'tema 21'), ('Ley N.° 7794,', 'tema 19'), ('Ley N.° 7794,', 'tema 22'), ('Ley N.° 7794,', 'tema 25'), ('Ley N.° 8495,', 'tema 31'), ('Ley N.° 8809,', 'tema 20'), ('Ley N.° 9047,', 'tema 36'), ('Voto N.° 2011-007502', 'tema 28'), ('Conan Doyle, A. (s. f.)', 'tema 4'), ('Conan Doyle, A. (s. f.)', 'tema 14'), ('Conan Doyle, A. (s. f.)', 'tema 15'), ('Conan Doyle, A. (s. f.)', 'tema 16'), ('Conan Doyle, A. (s. f.)', 'tema 34'), ('Conan Doyle, A. (s. f.)', 'tema 36'), ('Conan Doyle, A. (s. f.)', 'introducción')]
NUEVAS=[ # (índice, categoría, nombre, unidades)
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-008-2017', ['tema 25']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-023-2021', ['tema 34']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-034-2026', ['tema 35']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-035-1999', ['tema 24']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-037-2023', ['tema 35']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-047-2026', ['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-049-2021', ['tema 19']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-051-2015', ['tema 35']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-058-2025', ['tema 35']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-063-2013', ['tema 29']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-064-2020', ['tema 28']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-065-2009', ['tema 34']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-066-2016', ['tema 29']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-071-2018', ['tema 35']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-078-2018', ['tema 36']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-093-2005', ['tema 23']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-130-1999', ['tema 21']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-133-2026', ['tema 29']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-134-2017', ['tema 21']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-134-2022', ['tema 20']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-135-2006', ['tema 20']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-135-2024', ['tema 25']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-147-2026', ['tema 19']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-148-2017', ['tema 34']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-163-2017', ['tema 36']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-187-2025', ['tema 20']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-194-2021', ['tema 25']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-197-2008', ['tema 34']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-197-2020', ['tema 25']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-214-2025', ['tema 19']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-226-2011', ['tema 31']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-230-2017', ['tema 36']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-237-2012', ['tema 34']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-241-2016', ['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-246-2022', ['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-264-2016', ['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-266-2017', ['tema 36']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-286-2014', ['tema 35']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-286-2022', ['tema 24']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-299-2014', ['tema 34']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-303-2003', ['tema 31']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-304-2012', ['tema 34']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-313-2017', ['tema 23']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-348-2021', ['tema 21']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Opinión jurídica OJ-071-2024', ['tema 24']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Ley N.° 7764,', ['tema 24']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 1993-002153', ['tema 32']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 1993-003705', ['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 1993-005305', ['tema 32']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 1994-003494', ['tema 36']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 1995-002277', ['tema 29']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 1995-002671', ['tema 29']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2000-006653', ['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2001-005737', ['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2004-012242', ['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2005-007158', ['tema 34']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2006-007994', ['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2007-013583', ['tema 21']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2008-011739', ['tema 28']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2011-012886', ['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2012-002021', ['tema 34']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2012-008000', ['tema 22']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2014-020143', ['tema 28']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2015-010541', ['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2015-010900', ['tema 35']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2016-004621', ['tema 28']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2018-008599', ['tema 28']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2018-011414', ['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2019-012270', ['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2019-012745', ['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2019-020994', ['tema 29']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2020-014753', ['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2020-020109', ['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2022-004588', ['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2022-010613', ['tema 27']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2023-011483', ['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2023-018910', ['tema 23', 'tema 27']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2023-018966', ['tema 32']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2024-003959', ['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2024-010951', ['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2024-023383', ['tema 32']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2024-026300', ['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2025-018866', ['tema 22']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2025-022755', ['tema 27']),
 ('Índice de jurisprudencia y criterios administrativos', 'Sala Constitucional', 'Voto N.° 2026-034745', ['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-226-2023', ['tema 20']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-358-2020', ['tema 25']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-193-2016', ['tema 31']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-307-2018', ['tema 8']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-086-2020', ['tema 11']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Opinión jurídica OJ-103-1999', ['capítulo 5']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-032-2004', ['capítulo 5']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Opinión jurídica OJ-017-2010', ['capítulo 5']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-197-2012', ['capítulo 5']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-218-2020', ['capítulo 5']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-172-2023', ['capítulo 5']),
 ('Índice de jurisprudencia y criterios administrativos', 'Contraloría General de la República', 'Oficio N.° 10500 (DFOE-LOC-0995). Emisión de criterio solicitado sobre el proceso de aprobación presupuestaria que requiere una sociedad pública de economía mixta (SPEM)', ['capítulo 5']),
 ('Índice de jurisprudencia y criterios administrativos', 'Contraloría General de la República', 'Oficio N.° 11530 (DFOE-LOC-1128). Emisión de criterio solicitado sobre las potestades de la auditoría interna en relación a una sociedad pública de economía mixta (SPEM)', ['capítulo 5']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-007-2017', ['tema 21']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-182-2021', ['tema 21']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-126-2023', ['tema 21']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-169-2023', ['tema 21']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-066-2024', ['tema 35']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-059-2025', ['tema 35']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-023-2026', ['tema 35']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-035-2026', ['tema 35']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-226-2019', ['tema 22']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-237-2019', ['tema 22']),
 ('Índice de jurisprudencia y criterios administrativos', 'Procuraduría General de la República', 'Dictamen C-116-2025', ['tema 22']),
 ('Índice de obras y documentos citados',None,'Alarcón Díaz, N., Alarcón Díaz, O., Alarcón Díaz, J. D., & Alarcón Díaz, D. S. (2023). Gestión por procesos en las entidades públicas, una revisión literaria. Podium, (44), 103-118. https://doi.org/10.31095/podium.2023.44.7',['capítulo 4']),
 ('Índice de obras y documentos citados',None,'Mallar, M. Á. (2010). La gestión por procesos: Un enfoque de gestión eficiente. Visión de Futuro, 13(1). https://www.redalyc.org/articulo.oa?id=357935475004',['capítulo 4']),
 ('Índice de obras y documentos citados',None,'Danilova, K. B. (2019). Process owners in business process management: A systematic literature review. Business Process Management Journal, 25(6), 1377-1412. https://doi.org/10.1108/BPMJ-05-2017-0123',['capítulo 4']),
 ('Índice de obras y documentos citados',None,'Kohlbacher, M. (2010). The effects of process orientation: A literature review. Business Process Management Journal, 16(1), 135-152. https://doi.org/10.1108/14637151011017985',['capítulo 4']),
 ('Índice de obras y documentos citados',None,'Departamento Administrativo de la Función Pública. (2020). Guía para la gestión por procesos en el marco del modelo integrado de planeación y gestión (MIPG) (Versión 1)',['capítulo 4']),
 ('Índice de obras y documentos citados',None,'Beltrán Sanz, J., Carmona Calvo, M. A., Carrasco Pérez, R., Rivas Zapata, M. A., & Tejedor Panchon, F. (2002). Guía para una gestión basada en procesos. Instituto Andaluz de Tecnología',['capítulo 4']),
 ('Índice de obras y documentos citados',None,'Bravo Carrasco, J. (2009). Gestión de procesos (Ed. rev. y act.). Editorial Evolución',['capítulo 4']),
 ('Índice de obras y documentos citados',None,'Denhardt, R. B., & Denhardt, J. V. (2000). The New Public Service: Serving rather than steering. Public Administration Review, 60(6), 549-559',['capítulo 3']),
 ('Índice de obras y documentos citados',None,'Heintzman, R., & Marson, B. (2005). People, service and trust: Is there a public sector service value chain? International Review of Administrative Sciences, 71(4), 549-575',['capítulo 3']),
 ('Índice de legislación','Leyes','Ley N.° 5525, Ley de Planificación Nacional (1974)',['capítulo 4']),
 ('Índice de legislación','Leyes','Ley N.° 8131, Ley de la Administración Financiera de la República y Presupuestos Públicos (2001)',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Constitucional','Voto N.° 2021-017098',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-016-2024',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-078-2025',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Contraloría General de la República','Índice de Cumplimiento para la Mejora Pública (ICM) 2026 [Infografía metodológica]',['capítulo 4','conclusión']),
 ('Índice de jurisprudencia y criterios administrativos','Contraloría General de la República','Listado de buenas prácticas del Índice de Cumplimiento para la Mejora Pública 2026',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Contraloría General de la República','Ficha técnica: indicador de eficacia [Índice de Cumplimiento para la Mejora Pública]',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Contraloría General de la República','Ficha técnica: indicador de eficiencia [Índice de Cumplimiento para la Mejora Pública]',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Contraloría General de la República','Ficha técnica: indicador de estrategia y gestión de datos [Índice de Cumplimiento para la Mejora Pública]',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Contraloría General de la República','Ficha técnica: indicador de cultura y liderazgo [Índice de Cumplimiento para la Mejora Pública]',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Contraloría General de la República','Tabla de datos del Índice de Gestión de Servicios Municipales 2025',['tema 4','tema 10','tema 29','conclusión']),
 ('Índice de jurisprudencia y criterios administrativos','Contraloría General de la República','Fichas de indicadores del Índice de Gestión de Servicios Municipales 2025',['tema '+str(n) for n in (1,2,3,4,5,6,7,8,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,29,32,33,34,35,36)]),
 ('Índice de obras y documentos citados',None,'Ortíz-Fernandez, J., Baldeón-Tovar, M., Medina-Pelaiza, L., Ortíz-Huamán, C., & Godiño-Poma, M. (2024). Gestión por procesos en las empresas. Una revisión sistémica. Gestionar: Revista de Empresa y Gobierno, 4(1), 7-22. https://doi.org/10.35622/j.rg.2024.01.001',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Constitucional','Voto N.° 2026-040747',['tema 14','tema 16']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Constitucional','Voto N.° 2005-003442',['tema 28']),
 ('Índice de obras y documentos citados',None,'Recio, P. (2026, 12 de agosto). 10 municipalidades se reparten 27% de fondos para vías cantonales. La Nación, 4',['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Constitucional','Voto N.° 1992-001739',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Primera','Resolución N.° 001293-F-S1-2025',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Primera','Resolución N.° 001571-F-S1-2025',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Primera','Resolución N.° 001668-F-S1-2026',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Primera','Resolución N.° 001732-S1-2026',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Primera','Resolución N.° 001803-F-S1-2026',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Primera','Resolución N.° 001805-F-S1-2026',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Primera','Resolución N.° 001807-F-S1-2026',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-070-1998',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-002-2002',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Opinión jurídica OJ-093-2020',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Opinión jurídica OJ-094-2020',['capítulo 4']),
 ('Índice de obras y documentos citados',None,'Gonzalez Jardon, C. (2025, 29 de agosto). ¿Gestión de producto o gestión de proyectos? La falsa batalla que está frenando a tu empresa. El Arte de Gestionar Proyectos. https://elartedegestionarproyectos.com/gestion-de-producto-o-gestion-de-proyectos-la-falsa-batalla-que-esta-frenando-a-tu-empresa/',['capítulo 4']),
 ('Índice de obras y documentos citados',None,'Gonzalez Jardon, C. (2026, 29 de noviembre). Procesos, productos y servicios: No es lo mismo, aunque lo llamemos igual. El Arte de Gestionar Proyectos. https://elartedegestionarproyectos.com/diferencias-entre-procesos-productos-y-servicios-en-las-organizaciones-enfoques-y-como-integrarlos/',['capítulo 4']),
 ('Índice de obras y documentos citados',None,'Morales Caballero, L. Y. (2025). La gestión pública como factor del desarrollo institucional en América Latina, 2025: Una revisión sistémica. Aula Virtual, 6(13), 2487-2505. https://doi.org/10.5281/zenodo.18166783',['capítulo 4']),
 ('Índice de obras y documentos citados',None,'Tello Condor, A. M., Ulloa Enríquez, M., & Allayca Guambo, F. E. (2023). Metodología Deming (PHVA) en el mejoramiento de procesos productivos en la Empresa "Inoxidables Élite" de la ciudad de Riobamba – Ecuador. LATAM Revista Latinoamericana de Ciencias Sociales y Humanidades, 4(3), 943-953. https://doi.org/10.56712/latam.v4i3.1124',['capítulo 4']),
 ('Índice de jurisprudencia y criterios administrativos','Otros tribunales','Tribunal Contencioso Administrativo y Civil de Hacienda, Resolución N.° 5767-2026',['capítulo 2']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-248-2025',['tema 33']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-351-2006',['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Opinión jurídica OJ-006-2005',['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Opinión jurídica OJ-120-2005',['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Opinión jurídica OJ-038-2015',['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos','Otros tribunales','Tribunal Contencioso Administrativo, Sección I, Resolución N.° 81-2006',['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos','Otros tribunales','Tribunal Contencioso Administrativo, Sección II, Resolución N.° 277-2008',['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos','Otros tribunales','Tribunal Contencioso Administrativo, Sección III, Resolución N.° 4163-2010',['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos','Otros tribunales','Tribunal Contencioso Administrativo, Sección V, Resolución N.° 9705-2024',['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Constitucional','Voto N.° 1999-005277',['tema 36']),
 ('Índice de jurisprudencia y criterios administrativos','Sala Constitucional','Voto N.° 2007-002411',['tema 36']),
 ('Índice de jurisprudencia y criterios administrativos','Otros tribunales','Tribunal Contencioso Administrativo, Sección III, Resolución N.° 213-2012',['tema 36']),
 ('Índice de jurisprudencia y criterios administrativos','Otros tribunales','Tribunal Contencioso Administrativo, Sección VI, Resolución N.° 79-2014',['tema 36']),
 ('Índice de jurisprudencia y criterios administrativos','Otros tribunales','Tribunal Contencioso Administrativo, Sección V, Resolución N.° 53-2015',['tema 36']),
 ('Índice de jurisprudencia y criterios administrativos','Otros tribunales','Tribunal Contencioso Administrativo, Sección VII, Resolución N.° 128-2016',['tema 36']),
 ('Índice de jurisprudencia y criterios administrativos','Otros tribunales','Tribunal Contencioso Administrativo, Sección I, Resolución N.° 192-2024',['tema 36']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-097-1997',['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-100-1995',['tema 32']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-156-2025',['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-240-2023',['tema 30']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Opinión jurídica OJ-165-2022',['tema 32']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-204-2025',['capítulo 2']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-222-2025',['tema 1']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Opinión jurídica OJ-157-2001',['tema 23']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-042-2016',['tema 23']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-262-2016',['tema 34']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Opinión jurídica OJ-069-2002',['tema 34']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-118-2021',['tema 34']),
 ('Índice de jurisprudencia y criterios administrativos','Procuraduría General de la República','Dictamen C-271-2010',['tema 34']),
 ('Índice de obras y documentos citados',None,'Solís Salazar, R. M., Salgado Guzmán, S. A. y Montiel Rodríguez, D. A. (2019). Retos de la gestión municipal: entre la autonomía y la gestión. Horizontes de la Contaduría en las Ciencias Sociales, (10), 1-22. https://doi.org/10.25009/hccs.v0i10.1',['capítulo 2']),
 ('Índice de obras y documentos citados',None,'Arias Coello, A. (s. f.). La gestión de los procesos (Unidad didáctica 3). Facultad de Ciencias de la Documentación, Universidad Complutense de Madrid. https://webs.ucm.es/centros/cont/descargas/documento10142.pdf',['capítulo 4']),
 ('Índice de obras y documentos citados',None,'American Educational Research Association, American Psychological Association, & National Council on Measurement in Education. (2014). Standards for educational and psychological testing. American Educational Research Association',['capítulo 3']),
 ('Índice de obras y documentos citados',None,'Bonnefoy, J. C., & Armijo, M. (2005). Indicadores de desempeño en el sector público (Serie Manuales N.° 45). Comisión Económica para América Latina y el Caribe, Instituto Latinoamericano y del Caribe de Planificación Económica y Social',['capítulo 3']),
 ('Índice de obras y documentos citados',None,'Organización para la Cooperación y el Desarrollo Económicos y Consejo Internacional de Museos. (2019). Cultura y desarrollo local: maximizar el impacto. Una guía para gobiernos locales, comunidades y museos. OCDE; ICOM. https://icom.museum/wp-content/uploads/2019/08/ICOM-OECD-GUIDE_ES_FINAL.pdf',['tema 34']),
 ('Índice de obras y documentos citados',None,'Campbell, D. T. (2011). Assessing the impact of planned social change. Journal of MultiDisciplinary Evaluation, 7(15), 3-43. https://doi.org/10.56645/jmde.v7i15.297 (Trabajo original publicado en 1976)',['capítulo 3']),
 ('Índice de legislación','Leyes','Ley N.° 7428, Ley Orgánica de la Contraloría General de la República (1994)',['capítulo 3']),
 ('Índice de legislación','Reglamentos y políticas municipales','Reglamento de participación ciudadana y presupuestos participativos de la Municipalidad de Alajuelita, Municipalidad de Alajuelita (2018)',['capítulo 3']),
 ('Índice de legislación','Reglamentos y políticas municipales','Reglamento de control interno de la Municipalidad de Puriscal, Municipalidad de Puriscal (2019)',['capítulo 3']),
 ('Índice de jurisprudencia y criterios administrativos','Contraloría General de la República','Instructivo para llenar el Índice de Gestión de Servicios Municipales: guía para el enlace municipal [Versión web]',['capítulo 3','conclusión']),
]
def nz(s): return re.sub(r'[^a-z0-9 ]+','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
def clave(cat,nombre):
    if cat=='Leyes': return (int(re.search(r'N\.° ([\d.]+)',nombre).group(1).replace('.','')),)
    if cat=='Sala Constitucional': return (nombre,)
    if cat=='Procuraduría General de la República':
        m=re.search(r'([A-Z]+)-(\d+)-(\d{4})',nombre); return (m.group(1),int(m.group(3)),int(m.group(2))) if m else (nombre,)
    return (nz(nombre),)
ORD=lambda et: (0,0) if et=='introducción' else (1,int(et.split()[1])) if et.startswith('cap') else (2,int(et.split()[1])) if et.startswith('tema') else (3,0) if et=='conclusión' else (4,0)
def compacta(us):
    us=sorted(set(us),key=ORD); caps=[u.split()[1] for u in us if u.startswith('cap')]; tem=[u.split()[1] for u in us if u.startswith('tema')]
    out=[]
    if 'introducción' in us: out.append('introducción')
    if caps: out.append(('capítulo ' if len(caps)==1 else 'capítulos ')+', '.join(caps))
    if tem: out.append(('tema ' if len(tem)==1 else 'temas ')+', '.join(tem))
    if 'conclusión' in us: out.append('conclusión')
    if 'anexos' in us: out.append('anexos')
    return '; '.join(out)
def pon_texto(p,txt):
    rs=p.findall(qn('w:r'))
    for r in rs[1:]: p.remove(r)
    t=rs[0].find(qn('w:t')); t.text=txt; t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
def corrige(body,unidades_de):
    """unidades_de: dict nombre-> lista de unidades (para las entradas con None)."""
    els=list(body); R=lee(els); log=[]
    for ind,cat,i,nombre,uni in R:
        for k,falta in UNIDADES_FALTANTES.items():
            if nombre.startswith(k) and falta not in uni:
                pon_texto(els[i],nombre+': '+compacta(uni+[falta])+'.'); log.append(f'{nombre}: se agrega {falta}')
    els=list(body); R=lee(els); hallados=set()
    for pref,falta in EXTRA:
        for ind,cat,i,nombre,uni in R:
            if nombre.startswith(pref):
                hallados.add(pref)
                if falta not in uni:
                    uni.append(falta); pon_texto(els[i],nombre+': '+compacta(uni)+'.'); log.append(f'{nombre}: se agrega {falta}')
    for pref,falta in EXTRA:
        if pref not in hallados and not any(n.startswith(pref) for _,_,n,_ in NUEVAS): log.append(f'SIN ENTRADA: {pref} ({falta})')
    for ind,cat,nombre,uni in NUEVAS:
        uni=uni or unidades_de[nombre]
        els=list(body); R=lee(els)
        grupo=[(i,n) for (x,c,i,n,u) in R if x==ind and c==cat]
        k=clave(cat,nombre); ref=None
        for i,n in grupo:
            try: menor=clave(cat,n)<k
            except TypeError: menor=nz(n)<nz(nombre)
            if menor: ref=i
        nuevo=copy.deepcopy(els[grupo[0][0]]); pon_texto(nuevo,nombre+': '+compacta(uni)+'.')
        if ref is None: els[grupo[0][0]].addprevious(nuevo)
        else: els[ref].addnext(nuevo)
        log.append(f'Nueva entrada ({cat or ind}): {nombre}: {compacta(uni)}')
    return log
