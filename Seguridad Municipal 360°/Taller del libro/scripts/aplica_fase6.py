import sys
B=sys.argv[1]
def ed(path,pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,a[:60],s.count(a)); s=s.replace(a,b)
    open(path,'w').write(s)
T7="La séptima es que no basta con medir qué tan bien hacen las municipalidades lo que hacen; también hay que determinar si hacen todo lo que jurídicamente les corresponde. Lo local es indeterminado, pero determinable, y por eso puede medirse: cada instrumento lo mide dentro del objeto que eligió, y sus resultados valen para ese objeto, no para lo que quedó fuera. Los instrumentos vigentes evalúan con validez la gestión de los servicios que cada municipalidad presta; el artículo 169 le encarga también los que le corresponde prestar, y lo que nunca se empezó no aparece en ellos. Por eso la medición del mandato municipal empieza por el deber, su titular y su exigibilidad, y solo después elige el indicador. Cada tema compara ese deber con lo que hoy se mide, y el anexo A reúne las treinta y seis brechas (capítulo 3, temas y anexos A y B)."
ed(B+'/intro/src/intro.md',[("La séptima es que lo que hoy se mide no coincide con lo que es exigible. Cada tema compara el deber jurídico con los instrumentos que evalúan a las municipalidades, y el anexo A reúne esas treinta y seis brechas en una sola matriz.",T7)])
SEC=open('/home/claude/medicion/seccion_cap03.md').read().strip()
ed(B+'/cap03/src/cap03.md',[
 ("Cuarto, convierte cada tema en una comparación entre lo exigible y lo que hoy se mide.","Cuarto, convierte cada tema en una comparación entre lo exigible y lo que hoy se mide, por las razones que expone el apartado *Lo que se mide y lo que corresponde*."),
 ("\n## Cómo se construyó el libro","\n"+SEC+"\n\n## Cómo se construyó el libro")])
P4=open('/home/claude/medicion/parrafo_cap04.md').read().strip()
ed(B+'/cap04/src/cap04.md',[("\n\nLa literatura más reciente sobre gestión por procesos confirma ese orden.","\n\n"+P4+"\n\nLa literatura más reciente sobre gestión por procesos confirma ese orden.")])
print('ok')
