-- Funciones de la base del buscador (Supabase), copiadas de la base el 30 de diciembre de 2026.
-- Si se cambia una en la base, volver a copiarla aquí.

CREATE OR REPLACE FUNCTION public.cerebro_abrir(z bytea)
 RETURNS smallint[]
 LANGUAGE plpgsql
 IMMUTABLE PARALLEL SAFE STRICT
AS $function$
-- Inversa de cerebro_cerrar.
declare r smallint[] := '{}'; n int := 0; p int := -32769; d int := 0; k int := 0; b int;
begin
  for i in 0 .. length(z) - 1 loop
    b := get_byte(z, i); d := d | ((b & 127) << k);
    if b > 127 then k := k + 7; else p := p + d; n := n + 1; r[n] := p; d := 0; k := 0; end if;
  end loop;
  return r;
end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_acortar(e text)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE PARALLEL SAFE
AS $function$
-- Enlace oficial en clave corta. Inversa: cerebro_alargar. Lo que no calza con un patrón queda completo.
select case
 when e ~ '^https://sinalevi\.go\.cr/ResultadosNormativa/Informacion\?param1=[0-9]+&param2=[0-9]+&param3=[0-9]+$' then regexp_replace(e, '^.*param1=([0-9]+)&param2=([0-9]+)&param3=([0-9]+)$', 'N\1.\2.\3')
 when e ~ '^https://sinalevi\.go\.cr/ResultadosPronunciamiento/Informacion\?param1=[0-9]+&param2=[0-9]+$' then regexp_replace(e, '^.*param1=([0-9]+)&param2=([0-9]+)$', 'P\1.\2')
 when e like 'https://nexuspj.poder-judicial.go.cr/document/sen-%' then 'X'||substr(e, 51)
 when e ~ '^https://objectstorage\.us-ashburn-1\.oraclecloud\.com/n/idgw2meh0jqi/b/cgr_docs_pub_pro/o/([0-9]{4})/SIGYD_D/SIGYD_D_\1[0-9]+\.pdf$' then regexp_replace(e, '^.*SIGYD_D_([0-9]+)\.pdf$', 'C\1')
 when e like 'https://www.tse.go.cr/juris/%' then 'T'||substr(e, 29)
 else e end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_al_borrar()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'extensions'
AS $function$
begin perform public.cerebro_quitar((select array_agg(id::int) from viejos)); return null; end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_alargar(c text)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE PARALLEL SAFE
AS $function$
select case left(c, 1)
 when 'N' then 'https://sinalevi.go.cr/ResultadosNormativa/Informacion?param1='||split_part(substr(c,2),'.',1)||'&param2='||split_part(c,'.',2)||'&param3='||split_part(c,'.',3)
 when 'P' then 'https://sinalevi.go.cr/ResultadosPronunciamiento/Informacion?param1='||split_part(substr(c,2),'.',1)||'&param2='||split_part(c,'.',2)
 when 'X' then 'https://nexuspj.poder-judicial.go.cr/document/sen-'||substr(c,2)
 when 'C' then 'https://objectstorage.us-ashburn-1.oraclecloud.com/n/idgw2meh0jqi/b/cgr_docs_pub_pro/o/'||substr(c,2,4)||'/SIGYD_D/SIGYD_D_'||substr(c,2)||'.pdf'
 when 'T' then 'https://www.tse.go.cr/juris/'||substr(c,2)
 else c end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_buscar_v4(consulta text, frases text[] DEFAULT NULL::text[], consulta_emb halfvec DEFAULT NULL::halfvec, cuantos integer DEFAULT 12, solo_fuente text DEFAULT NULL::text)
 RETURNS TABLE(ruta text, fuente text, serie text, titulo text, numero text, fecha text, materia text, municipalidad text, estado text, enlace text, extracto text, puntaje double precision, por_texto integer, por_sentido integer, por_fragmento integer, frag_ini integer, frag_fin integer)
 LANGUAGE sql
 STABLE
 SET search_path TO 'public', 'extensions'
AS $function$ select * from public.cerebro_buscar_v5(consulta, frases, consulta_emb, cuantos, solo_fuente); $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_buscar_v5(consulta text, frases text[] DEFAULT NULL::text[], consulta_emb halfvec DEFAULT NULL::halfvec, cuantos integer DEFAULT 12, solo_fuente text DEFAULT NULL::text, pt double precision DEFAULT 1.0, ps double precision DEFAULT 1.0, pf double precision DEFAULT 1.3, nfrag integer DEFAULT 300)
 RETURNS TABLE(ruta text, fuente text, serie text, titulo text, numero text, fecha text, materia text, municipalidad text, estado text, enlace text, extracto text, puntaje double precision, por_texto integer, por_sentido integer, por_fragmento integer, frag_ini integer, frag_fin integer)
 LANGUAGE plpgsql
 STABLE
 SET search_path TO 'public', 'extensions'
AS $function$
declare
  tamiz constant int := 1500; vec constant int := 40; porprop constant int := 8;
  v vector(256) := consulta_emb::vector(256); vb bit(256); vn vector(256); p0 bit(256); p1 bit(256); p2 bit(256); p3 bit(256); esc float8; e0 float8; e1 float8; e2 float8; e3 float8;
  total int := (select count(*) from public.cerebro_docs);
  qs tsquery[] := '{}'; ids int[] := '{}'; pesos float8[] := '{}'; h int[]; w float8;
  lex_ids int[]; f text; q tsquery; df int; celdas smallint[]; con_sentido boolean;
begin
  foreach f in array coalesce(frases, '{}') loop
    q := plainto_tsquery('public.es_muni', f);
    if q is null or querytree(q) in ('', 'T') or q = any(qs) then continue; end if;
    h := public.cerebro_docs_con(tsvector_to_array(to_tsvector('public.es_muni', f))); df := cardinality(h);
    if df between 1 and 4000 then qs := qs || q; w := 1.3 * ln(total::float8 / (1 + df)); ids := ids || h; pesos := pesos || array_fill(w, array[df]); end if;
  end loop;
  for f, df in select c.palabra, c.ndoc from (select l.palabra, coalesce(t.ndoc, cardinality(public.cerebro_docs_con(array[l.palabra]))) ndoc
      from unnest(tsvector_to_array(to_tsvector('public.es_muni', consulta))) l(palabra) left join public.cerebro_terminos t using (palabra)) c
      where c.ndoc between 1 and 4000 order by c.ndoc limit 8 loop
    q := quote_literal(f)::tsquery;
    if q = any(qs) then continue; end if;
    h := public.cerebro_docs_con(array[f]);
    qs := qs || q; w := ln(total::float8 / (1 + df)); ids := ids || h; pesos := pesos || array_fill(w, array[cardinality(h)]);
  end loop;
  select array_agg(y.id order by y.s desc, y.dd, y.id) into lex_ids from (
    select r.id, r.s, case when v is not null then coalesce(((e2.q::int[])::vector(256) <=> v)::float8, 2) end dd from public.cerebro_puntos(ids, pesos, solo_fuente) r left join public.cerebro_docs_vec e2 on e2.id = r.id order by r.s desc, 3, r.id limit 60) y;
  if v is null and lex_ids is not null then
    select avg(l2_normalize((d.q::int[])::vector(256))) into v from public.cerebro_docs_vec d where d.id = any(lex_ids[1:3]);
  end if;
  if v is not null then
    vn := l2_normalize(v); vb := binary_quantize(v)::bit(256);
    -- La pregunta en 4 planos de bits (16 niveles) para el tamiz.
    select 2.5 * stddev(u) / 8 into esc from unnest(vn::real[]) u;
    select string_agg((n & 1)::text, '' order by i)::bit(256), string_agg(((n >> 1) & 1)::text, '' order by i)::bit(256), string_agg(((n >> 2) & 1)::text, '' order by i)::bit(256), string_agg(((n >> 3) & 1)::text, '' order by i)::bit(256)
      into p0, p1, p2, p3 from (select i, least(15, greatest(0, floor(u / esc) + 8))::int n from unnest(vn::real[]) with ordinality t(u, i)) z;
    esc := esc / (16 * 0.7979); e0 := 1792 * esc; e1 := 2 * esc; e2 := 4 * esc; e3 := 8 * esc;
    select array_agg(z.celda) into celdas from (select c0.celda from public.cerebro_centros c0 order by c0.centro <=> v::halfvec(256) limit vec) z;
  end if;
  return query
  with cen as materialized (select c0.celda, c0.centro::vector(256) <#> vn as g from public.cerebro_centros c0), txt as materialized (select u.id, u.r from unnest(coalesce(lex_ids, '{}')) with ordinality u(id, r)),
  sem as materialized (
    select z.id::int id, row_number() over (order by (z.q::int[])::vector(256) <=> v) as r
    from (select d.id, d.q from public.cerebro_docs_vec d where v is not null and (solo_fuente is null or exists (select 1 from public.cerebro_docs e where e.id=d.id and e.fuente = solo_fuente)) order by d.b <~> vb limit 120) z
    order by 2 limit 60
  ),
  cerca as (
    select z.doc_id, z.ini, z.fin, 1 + z.g - 5e-5::float8 * z.radio * (1 - ((z.q::int[])::vector(256) <=> vn)) as dist from
      (select f2.doc_id, f2.ini, f2.fin, f2.q, f2.radio, c9.g from public.cerebro_frag f2 join cen c9 on c9.celda = f2.celda where v is not null and f2.celda = any(celdas) order by c9.g + 5e-5::float8 * f2.radio * (e1 * (f2.b <~> p1) + e2 * (f2.b <~> p2) + e3 * (f2.b <~> p3) - e0) limit tamiz) z
    order by 4 limit nfrag
  ),
  propios as (
    select z.doc_id, z.ini, z.fin, 1 + z.g - 5e-5::float8 * z.radio * (1 - ((z.q::int[])::vector(256) <=> vn)) as dist
    from (select id from txt where r <= 40 union select id from sem where r <= 20) k cross join lateral
      (select f2.doc_id, f2.ini, f2.fin, f2.q, f2.radio, c9.g from public.cerebro_frag f2 join cen c9 on c9.celda = f2.celda where v is not null and f2.doc_id = k.id order by c9.g + 5e-5::float8 * f2.radio * (e1 * (f2.b <~> p1) + e2 * (f2.b <~> p2) + e3 * (f2.b <~> p3) - e0) limit porprop) z
  ),
  frag as (
    select x.doc_id as id, x.ini, x.fin, row_number() over (order by x.dist, x.doc_id) as r
    from (select distinct on (c.doc_id) c.doc_id, c.ini, c.fin, c.dist
          from (select * from cerca union all select * from propios) c
          where solo_fuente is null or exists (select 1 from public.cerebro_docs d where d.id = c.doc_id and d.fuente = solo_fuente)
          order by c.doc_id, c.dist, c.ini) x
    order by x.dist, x.doc_id limit 60
  ),
  fus as (
    select coalesce(txt.id, sem.id, frag.id) as id,
      coalesce(pt/(60+txt.r),0) + coalesce(ps/(60+sem.r),0) + coalesce(pf/(60+frag.r),0) as p,
      txt.r::int as rt, sem.r::int as rs, frag.r::int as rf, frag.ini, frag.fin
    from txt full join sem on txt.id = sem.id full join frag on frag.id = coalesce(txt.id, sem.id)
  )
  select d.ruta, d.fuente, d.serie, d.titulo, d.numero, d.fecha, d.materia, d.municipalidad, d.estado, d.enlace, d.extracto, fus.p::float, fus.rt, fus.rs, fus.rf, fus.ini, fus.fin
  from fus join public.cerebro_docs d on d.id = fus.id
  order by fus.p desc, d.id limit least(cuantos, 50);
end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_buscar_x_doc(consulta text, frases text[] DEFAULT NULL::text[], consulta_emb halfvec DEFAULT NULL::halfvec, cuantos integer DEFAULT 36, solo_fuente text DEFAULT NULL::text)
 RETURNS TABLE(titulo text)
 LANGUAGE sql
 STABLE
 SET search_path TO 'public', 'extensions'
AS $function$
  select d.titulo from public.cerebro_docs_vec e join public.cerebro_docs d on d.id = e.id order by (e.q::int[])::vector(256) <=> consulta_emb::vector(256) limit cuantos;
$function$
;

CREATE OR REPLACE FUNCTION public.cerebro_buscar_x_frag(consulta text, frases text[] DEFAULT NULL::text[], consulta_emb halfvec DEFAULT NULL::halfvec, cuantos integer DEFAULT 36, solo_fuente text DEFAULT NULL::text)
 RETURNS TABLE(titulo text)
 LANGUAGE sql
 STABLE
 SET search_path TO 'public', 'extensions'
AS $function$
  select r.titulo from public.cerebro_buscar_v5('', null, consulta_emb, cuantos, null, 0, 0, 1, 1000) r where r.por_fragmento is not null order by r.por_fragmento;
$function$
;

CREATE OR REPLACE FUNCTION public.cerebro_cerrar(a smallint[])
 RETURNS bytea
 LANGUAGE plpgsql
 IMMUTABLE PARALLEL SAFE STRICT
AS $function$
-- Lista creciente de números de palabra → diferencias en 1 a 3 bytes (7 bits por byte; el bit alto dice que sigue otro).
declare s text := ''; u int; p int := -32769; d int;
begin
  foreach u in array a loop
    d := u - p; if d <= 0 then raise exception 'la lista debe ser creciente y sin repetidos'; end if; p := u;
    while d > 127 loop s := s || lpad(to_hex((d & 127) | 128), 2, '0'); d := d >> 7; end loop;
    s := s || lpad(to_hex(d), 2, '0');
  end loop;
  return decode(s, 'hex');
end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_comprimir(e vector)
 RETURNS "char"[]
 LANGUAGE sql
 IMMUTABLE PARALLEL SAFE
 SET search_path TO 'public', 'extensions'
AS $function$
  -- 1 byte por dimensión, a escala del valor mayor del vector.
  select (((e * array_fill((127/(select max(abs(u)) from unnest(e::real[]) u))::real, array[256])::vector(256))::real[])::int[])::"char"[] $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_consolidar()
 RETURNS integer
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'extensions'
AS $function$
-- Pasa lo recién cargado (cerebro_palabras) a las listas y mapas de cerebro_terminos y a cerebro_raras, y vacía cerebro_palabras. Los resultados de la búsqueda no cambian.
declare pend int[]; l0 int; l1 int;
begin
  lock table public.cerebro_palabras in share row exclusive mode;
  -- Extractos recién cargados: a bloques de 64.
  select coalesce(max(bloque),-1)+1 into l0 from public.cerebro_extractos;
  with o as materialized (select id, extracto_nuevo t, l0*64 + row_number() over (order by d0.fuente, d0.serie, d0.titulo, d0.id)::int - 1 n from public.cerebro_docs d0 where extracto_nuevo is not null),
       i as (insert into public.cerebro_extractos select n/64, array_agg(t order by n) from o group by 1 returning 1)
  update public.cerebro_docs d set ext = o.n, extracto_nuevo = null from o where o.id = d.id;
  select array_agg(doc_id) into pend from public.cerebro_palabras;
  if pend is null then return 0; end if;
  if (select max(u) from unnest(pend) u) > 65535 then raise exception 'cerebro: hay documentos con id mayor que 65535; hay que renumerar antes de consolidar'; end if;
  select coalesce(max(length(mapa)), 0) into l0 from public.cerebro_terminos where mapa is not null;
  l1 := greatest(l0, ((select max(u) from unnest(pend) u) / 2048 + 1) * 2048);
  if l1 > l0 then update public.cerebro_terminos set mapa = public.cerebro_marcar(mapa, '{}', l1) where mapa is not null; end if;
  with x as materialized (select u.n, array_agg((p.doc_id-32768)::smallint order by p.doc_id) ds from public.cerebro_palabras p, unnest(public.cerebro_abrir(p.comunes)) u(n) group by u.n)
  update public.cerebro_terminos t set
    mapa = case when t.mapa is not null then public.cerebro_marcar(t.mapa, x.ds, l1) when cardinality(public.cerebro_abrir(t.docs))+cardinality(x.ds) > 1400 then public.cerebro_marcar(null, public.cerebro_abrir(t.docs)||x.ds, l1) end,
    docs = case when t.mapa is null and cardinality(public.cerebro_abrir(t.docs))+cardinality(x.ds) <= 1400 then public.cerebro_cerrar((select array_agg(u order by u) from unnest(public.cerebro_abrir(t.docs)||x.ds) u)) end
  from x where x.n = t.n;
  with x as (select (r.h & 1023)::smallint cubeta, array_agg(r.h) h, array_agg((p.doc_id-32768)::smallint) d from public.cerebro_palabras p, unnest(p.raras) r(h) group by 1)
  insert into public.cerebro_raras as q select cubeta, h, d from x on conflict (cubeta) do update set
    h = (select array_agg(z.h order by z.h, z.d) from unnest(q.h||excluded.h, q.d||excluded.d) z(h,d)), d = (select array_agg(z.d order by z.h, z.d) from unnest(q.h||excluded.h, q.d||excluded.d) z(h,d));
  delete from public.cerebro_palabras;
  return cardinality(pend);
end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_cupo_buscar(p_ip text, p_lim_ip integer DEFAULT 100, p_lim_total integer DEFAULT 1500)
 RETURNS boolean
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare hoy date := (now() at time zone 'America/Costa_Rica')::date; a int; b int;
begin
  insert into public.muniverso_uso_ia (dispositivo, fecha, llamadas, proveedor) values ('b:' || left(p_ip, 64), hoy, 1, 'buscar')
    on conflict (dispositivo, fecha) do update set llamadas = muniverso_uso_ia.llamadas + 1 returning llamadas into a;
  if a > p_lim_ip then return false; end if;
  insert into public.muniverso_uso_ia (dispositivo, fecha, llamadas, proveedor) values ('b:*', hoy, 1, 'buscar')
    on conflict (dispositivo, fecha) do update set llamadas = muniverso_uso_ia.llamadas + 1 returning llamadas into b;
  return b <= p_lim_total;
end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_docs_con(lex text[])
 RETURNS integer[]
 LANGUAGE plpgsql
 STABLE
 SET enable_seqscan TO 'off'
 SET search_path TO 'public', 'extensions'
AS $function$
-- Documentos que tienen todas las palabras. Las frecuentes traen un mapa (un bit por documento); las demás, una lista; las raras están en cerebro_raras. Lo recién cargado se busca en cerebro_palabras.
declare t record; m bit varying; acum smallint[] := '{}'; k int := 0; o int[]; p int[]; c smallint[]; r bigint[]; hh bigint; lm int;
begin
 for t in select l.palabra, v.n, v.docs, v.mapa from (select distinct u from unnest(lex) u) l(palabra) left join public.cerebro_terminos v on v.palabra=l.palabra loop
  if t.n is null then
   hh := hashtextextended(t.palabra,0); r := r || hh; k := k+1;
   acum := acum || (select array_agg(x.d) from public.cerebro_raras q, unnest(q.h,q.d) x(h,d) where q.cubeta=(hh & 1023)::smallint and x.h=hh);
  else
   c := c || t.n;
   if t.mapa is null then acum := acum || public.cerebro_abrir(t.docs); k := k+1; elsif m is null then m := t.mapa || ''::bit varying; /* descomprime una sola vez */ else m := m & t.mapa; end if;
  end if;
 end loop;
 if c is null and r is null then return '{}'; end if;
 lm := length(m);
 if k = 0 then select array_agg(i) into o from generate_series(0,lm-1) i where get_bit(m::"bit",i)=1;
 elsif k = 1 and m is null then select array_agg(u::int+32768) into o from unnest(acum) u;
 else select array_agg(z.i) into o from (select u::int+32768 i from unnest(acum) u group by u having count(*)=k) z where m is null or (z.i<lm and get_bit(m::"bit",z.i)=1); end if;
 if exists (select 1 from public.cerebro_palabras) then
  if r is null then select array_agg(q.doc_id) into p from public.cerebro_palabras q where public.cerebro_abrir(q.comunes) @> c;
  elsif c is null then select array_agg(q.doc_id) into p from public.cerebro_palabras q where q.raras @> r;
  else select array_agg(q.doc_id) into p from public.cerebro_palabras q where q.raras @> r and public.cerebro_abrir(q.comunes) @> c; end if;
 end if;
 return coalesce(o,'{}') || coalesce(p,'{}');
end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_extracto(e integer)
 RETURNS text
 LANGUAGE sql
 STABLE PARALLEL SAFE COST 1000
 SET search_path TO 'public'
AS $function$ select x.textos[(e & 63) + 1] from public.cerebro_extractos x where x.bloque = e >> 6 $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_ingestar(filas jsonb)
 RETURNS integer
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'extensions'
AS $function$
declare n int; k int;
begin
  -- Documento nuevo o actualizado: metadatos y extracto en cerebro_docs, palabras numeradas en cerebro_palabras. Los vectores se cargan aparte con cerebro_poner_emb2.
  -- La fuente y la serie no se guardan: salen de la ruta. El enlace se guarda en clave corta (cerebro_acortar).
  -- Si el documento ya estaba integrado, se sacan sus palabras viejas antes de cargar las nuevas.
  perform public.cerebro_quitar(array(select d.id::int from public.cerebro_docs d join jsonb_array_elements(filas) f on d.ruta = f->>'ruta' where not exists (select 1 from public.cerebro_palabras p where p.doc_id = d.id)));
  update public.cerebro_docs d set titulo=f->>'titulo', numero=f->>'numero', fecha=f->>'fecha', materia=f->>'materia', municipalidad=f->>'municipalidad', estado=f->>'estado',
    enl=public.cerebro_acortar(f->>'enlace'), largo=(f->>'largo')::int, extracto_nuevo=left(f->>'texto',700), ext=null, actualizado=now()
    from jsonb_array_elements(filas) f where d.ruta = f->>'ruta';
  get diagnostics n = row_count;
  insert into public.cerebro_docs (ruta, titulo, numero, fecha, materia, municipalidad, estado, enl, largo, extracto_nuevo)
  select f->>'ruta', f->>'titulo', f->>'numero', f->>'fecha', f->>'materia', f->>'municipalidad', f->>'estado', public.cerebro_acortar(f->>'enlace'), (f->>'largo')::int, left(f->>'texto', 700)
  from jsonb_array_elements(filas) f where not exists (select 1 from public.cerebro_docs d where d.ruta = f->>'ruta');
  get diagnostics k = row_count; n := n + k;
  insert into public.cerebro_palabras as p (doc_id, largo, comunes, raras)
  select w.id, w.largo, public.cerebro_cerrar(array_agg(t.n order by t.n) filter (where t.n is not null)), array_agg(hashtextextended(w.l, 0)) filter (where t.n is null)
  from (select d.id, d.largo, unnest(tsvector_to_array(to_tsvector('public.es_muni', coalesce(f->>'titulo','')||' '||coalesce(f->>'numero','')||' '||coalesce(f->>'materia',''))
           || to_tsvector('public.es_muni', left(coalesce(f->>'texto',''), 400000)))) l
        from jsonb_array_elements(filas) f join public.cerebro_docs d on d.ruta = f->>'ruta') w
  left join public.cerebro_terminos t on t.palabra = w.l group by w.id, w.largo
  on conflict (doc_id) do update set largo=excluded.largo, comunes=excluded.comunes, raras=excluded.raras;
  return n;
end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_marcar(m bit varying, ids smallint[], largo integer)
 RETURNS bit varying
 LANGUAGE plpgsql
 IMMUTABLE
 SET search_path TO 'public', 'extensions'
AS $function$
-- Mapa de una palabra con los documentos agregados; lo alarga hasta «largo» casillas.
declare r bit varying := coalesce(m, ''::bit varying) || ''::bit varying; i smallint;
begin
  if length(r) < largo then r := r || repeat('0', largo - length(r))::bit varying; end if;
  foreach i in array ids loop r := set_bit(r::"bit", i::int + 32768, 1); end loop;
  return r;
end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_pasajes(rutas text[], consulta_emb halfvec, por_doc integer DEFAULT 3)
 RETURNS TABLE(ruta text, orden integer, ini integer, fin integer, dist double precision)
 LANGUAGE sql
 STABLE
 SET search_path TO 'public', 'extensions'
AS $function$
  -- Los fragmentos de cada documento más cercanos a la pregunta (para armar el pasaje que lee el modelo).
  select x.ruta, x.orden::int, x.ini, x.fin, x.dist from (
    select y.*, row_number() over (partition by y.id order by y.dist) k from (
      select d.id, d.ruta, f.orden, f.ini, f.fin, 1 + (c.centro::vector(256) <#> z.v) - 5e-5::float8 * f.radio * (1 - ((f.q::int[])::vector(256) <=> z.v)) dist
      from (select l2_normalize(consulta_emb::vector(256)) v) z, public.cerebro_docs d join public.cerebro_frag f on f.doc_id = d.id join public.cerebro_centros c on c.celda = f.celda
      where d.ruta = any(rutas)) y) x
  where x.k <= por_doc order by x.ruta, x.ini;
$function$
;

CREATE OR REPLACE FUNCTION public.cerebro_poner_emb2(lote jsonb)
 RETURNS integer
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'extensions'
AS $function$
declare n int := 0; k int;
begin
  -- lote: [{"ruta", "orden": null|int, "ini"?, "fin"?, "e": [256]}]. El pasaje se guarda como diferencia con el centro de su vecindario.
  insert into public.cerebro_docs_vec as o (id, b, q)
  select y.id, binary_quantize(y.e)::bit(256), public.cerebro_comprimir(y.e)
  from (select d.id, (x->>'e')::vector(256) e from jsonb_array_elements(lote) x join public.cerebro_docs d on d.ruta = x->>'ruta' where x->>'orden' is null) y
  on conflict (id) do update set b = excluded.b, q = excluded.q;
  get diagnostics k = row_count; n := n + k;
  -- cerebro_frag no tiene índice único (ahorra espacio): esta función evita los repetidos. El candado impide dos cargas a la vez.
  perform pg_advisory_xact_lock(hashtext('cerebro_frag'));
  with y as materialized (
    select z.id, z.orden, z.celda, z.ini, z.fin, round(vector_norm(z.r) * 20000)::smallint radio, binary_quantize(z.r)::bit(256) b, public.cerebro_comprimir(z.r) q
    from (select w.id, w.orden, w.ini, w.fin, c.celda, w.e - c.centro::vector(256) r
          from (select distinct on (d.id, (x->>'orden')::smallint) d.id::int id, (x->>'orden')::smallint orden, (x->>'ini')::int ini, (x->>'fin')::int fin, l2_normalize((x->>'e')::vector(256)) e
                from jsonb_array_elements(lote) x join public.cerebro_docs d on d.ruta = x->>'ruta' where x->>'orden' is not null) w
          cross join lateral (select c0.celda, c0.centro from public.cerebro_centros c0 order by c0.centro <=> w.e::halfvec(256) limit 1) c offset 0) z),
  u as (update public.cerebro_frag f set celda = y.celda, radio = y.radio, b = y.b, q = y.q, ini = coalesce(y.ini, f.ini), fin = coalesce(y.fin, f.fin)
        from y where f.doc_id = y.id and f.orden = y.orden returning f.doc_id, f.orden),
  i as (insert into public.cerebro_frag (doc_id, orden, celda, ini, fin, radio, b, q)
        select y.id, y.orden, y.celda, y.ini, y.fin, y.radio, y.b, y.q from y where not exists (select 1 from u where u.doc_id = y.id and u.orden = y.orden) returning 1)
  select (select count(*) from u) + (select count(*) from i) into k;
  return n + k;
end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_poner_subtemas(lote jsonb)
 RETURNS integer
 LANGUAGE sql
 SECURITY DEFINER
 SET search_path TO 'public', 'extensions'
AS $function$
  with x as (insert into public.cerebro_subtemas (archivo, n, titulo, texto, rutas, emb2)
    select e->>'archivo', (e->>'n')::int, e->>'titulo', e->>'texto', array(select jsonb_array_elements_text(e->'rutas')), (e->>'e')::extensions.halfvec(256)
    from jsonb_array_elements(lote) e
    on conflict (archivo, n) do update set titulo = excluded.titulo, texto = excluded.texto, rutas = excluded.rutas, emb2 = excluded.emb2 returning 1)
  select count(*)::int from x;
$function$
;

CREATE OR REPLACE FUNCTION public.cerebro_puntos(ids integer[], pesos double precision[], solo_fuente text)
 RETURNS TABLE(id integer, s double precision)
 LANGUAGE sql
 STABLE ROWS 100
 SET enable_nestloop TO 'off'
 SET search_path TO 'public', 'extensions'
AS $function$
 select z.id, z.s from (select x.id, x.s, rank() over (order by x.s desc) rk from (
   select g.id, round(g.w / sqrt(greatest(p.largo, 15000) / 40000.0::float8) * 1e9) / 1e9 s
   from (select u.id, sum(u.w) w from unnest(ids, pesos) u(id, w) group by u.id) g join public.cerebro_docs p on p.id = g.id
   where solo_fuente is null or p.fuente = solo_fuente) x) z where z.rk <= 60 $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_quitar(ids integer[])
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'extensions'
AS $function$
-- Saca documentos de las listas, los mapas y los cajones (al borrarlos o antes de volver a cargarlos).
declare sm smallint[]; l int; q bit varying;
begin
  select array_agg((u-32768)::smallint) into sm from unnest(ids) u where u between 0 and 65535;
  if sm is null then return; end if;
  select max(length(mapa)) into l from public.cerebro_terminos where mapa is not null;
  if l is not null then
    select public.cerebro_marcar(null, coalesce(array_agg(s),'{}'), l) into q from unnest(sm) s where s::int+32768 < l;
    update public.cerebro_terminos set mapa = mapa & ~q where mapa is not null and bit_count((mapa & q)::"bit") > 0;
  end if;
  update public.cerebro_terminos set docs = public.cerebro_cerrar(array(select u from unnest(public.cerebro_abrir(docs)) u where u <> all(sm) order by u)) where docs is not null and public.cerebro_abrir(docs) && sm;
  update public.cerebro_raras r set h = array(select z.h from unnest(r.h, r.d) z(h,d) where z.d <> all(sm) order by z.h, z.d), d = array(select z.d from unnest(r.h, r.d) z(h,d) where z.d <> all(sm) order by z.h, z.d) where r.d && sm;
end $function$
;

CREATE OR REPLACE FUNCTION public.cerebro_refrescar_terminos()
 RETURNS void
 LANGUAGE sql
 SECURITY DEFINER
 SET search_path TO 'public', 'extensions'
AS $function$
  -- Recuenta en cuántos documentos está cada palabra numerada; las demás las cuenta la búsqueda en el momento. El número de una palabra nunca cambia.
  update public.cerebro_terminos t set ndoc = x.k from (select a.palabra, (coalesce(cardinality(public.cerebro_abrir(a.docs)), bit_count(a.mapa::"bit")) + coalesce(p.k, 0))::int k from public.cerebro_terminos a
    left join (select u.n, count(*) k from public.cerebro_palabras q, unnest(public.cerebro_abrir(q.comunes)) u(n) group by u.n) p on p.n = a.n) x where x.palabra = t.palabra and t.ndoc <> x.k;
$function$
;

CREATE OR REPLACE FUNCTION public.cerebro_subtemas_cercanos(consulta_emb halfvec, cuantos integer DEFAULT 3)
 RETURNS TABLE(archivo text, n integer, titulo text, rutas text[], dist double precision)
 LANGUAGE sql
 STABLE
 SET search_path TO 'public', 'extensions'
AS $function$
  select s.archivo, s.n, s.titulo, s.rutas, (s.emb2 <=> consulta_emb)::float8 from public.cerebro_subtemas s where s.emb2 is not null order by s.emb2 <=> consulta_emb limit cuantos;
$function$
;

CREATE OR REPLACE FUNCTION public.enlace(d cerebro_docs)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE PARALLEL SAFE
AS $function$ select public.cerebro_alargar(d.enl) $function$
;

CREATE OR REPLACE FUNCTION public.extracto(d cerebro_docs)
 RETURNS text
 LANGUAGE sql
 STABLE PARALLEL SAFE COST 1000
AS $function$ select coalesce(d.extracto_nuevo, public.cerebro_extracto(d.ext)) $function$
;

CREATE OR REPLACE FUNCTION public.fuente(d cerebro_docs)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE PARALLEL SAFE
AS $function$ select split_part(d.ruta, '/', 1) $function$
;

CREATE OR REPLACE FUNCTION public.serie(d cerebro_docs)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE PARALLEL SAFE
AS $function$ select substring(d.ruta from '^[^/]+/(.+)/[^/]+$') $function$
;
