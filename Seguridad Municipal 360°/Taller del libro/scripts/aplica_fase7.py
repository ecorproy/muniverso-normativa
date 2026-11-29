import sys
B=sys.argv[1]
def ed(path,pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,a[:60],s.count(a)); s=s.replace(a,b)
    open(path,'w').write(s)
ed(B+'/conclusion/src/conclusion.md',[
 ("Las tres respuestas forman una sola construcción. La primera dice dónde actúa la municipalidad, la segunda dice para qué y la tercera dice con quién y cómo.",
  "Las tres respuestas forman una sola construcción. La primera dice dónde actúa la municipalidad, la segunda dice para qué y la tercera dice con quién y cómo. Queda saber cómo se comprueba que la construcción funciona, y esa es la séptima tesis: no basta con medir qué tan bien se hace lo que se hace, porque lo que nunca se empezó no aparece en la nota de los índices vigentes; hay que partir de lo que jurídicamente corresponde."),
 ("La sexta es que lo que hoy se mide no siempre coincide con lo que importa.","La sexta es que lo que hoy se mide no abarca todo lo que es exigible."),
 ("Cumplir una disposición puede mejorar un servicio, pero el índice registra el cumplimiento. El libro pregunta además si el servicio llegó a alguien.",
  "Cumplir una disposición puede mejorar un servicio, pero el índice registra el cumplimiento. Ninguno de los dos índices pretende otra cosa: el de servicios evalúa solo los servicios que cada municipalidad ofrece [[O:IGSMG:p. 6]], de modo que lo que nunca se empezó no aparece en él, como explica el capítulo 3. El libro pregunta además si el servicio llegó a alguien."),
 ("cómo se reparte la responsabilidad cuando un servicio depende de varias instituciones, y qué parte de la brecha",
  "cómo se reparte la responsabilidad cuando un servicio depende de varias instituciones, si las municipalidades concentran recursos en lo que se mide y descuidan lo que no se mide, posibilidad que el capítulo 3 deja planteada como riesgo, y qué parte de la brecha")])
ed(B+'/anexos/src/anexos.md',[
 ("La línea de base y la meta dependen de cada municipalidad, y el libro no las fija.",
  "La línea de base y la meta dependen de cada municipalidad, y el libro no las fija. Otra matriz, también fuera del libro, compara los treinta y seis temas con el Índice de Gestión de Servicios Municipales 2025 y clasifica la cobertura de cada uno como parcial, indirecta o sin cobertura identificada en ese instrumento; ninguna de esas categorías prueba un incumplimiento."),
 ("La revisión deja una lista de deberes cumplidos, incumplidos y no verificados, y separa,",
  "La revisión deja una lista de deberes cumplidos, incumplidos y no verificados, incluidos los que hoy no tienen servicio, proceso ni registro, y separa,")])
print('ok')
