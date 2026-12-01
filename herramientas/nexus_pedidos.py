# Descarga el texto de las sentencias de NexusPJ listadas en herramientas/pedido_nexus.json
# y las guarda en «Jurisprudencia constitucional (Sala Constitucional)/NexusPJ pedidos/».
import json, re, os, asyncio, datetime
from playwright.async_api import async_playwright
PED = 'herramientas/pedido_nexus.json'
OUT = 'Jurisprudencia constitucional (Sala Constitucional)/NexusPJ pedidos'
os.makedirs(OUT, exist_ok=True)
urls = json.load(open(PED, encoding='utf-8'))['urls']
informe = []
async def una(page, url):
    did = url.rstrip('/').split('/')[-1]
    for intento in range(3):
        try:
            await page.goto(url, wait_until='domcontentloaded', timeout=60000)
            for _ in range(40):
                txt = await page.evaluate('document.body.innerText')
                if 'Texto de la resolución' in txt or 'POR TANTO' in txt.upper() and len(txt) > 3000:
                    break
                await page.wait_for_timeout(1000)
            txt = await page.evaluate('document.body.innerText')
            print(did, 'intento', intento, len(txt), repr(txt[:200]), flush=True)
            if len(txt) < 1500:
                raise Exception('texto corto: ' + txt[:300].replace(chr(10), ' '))
            m = re.search(r'Resolución N[º°o]\s*(\d+)\s*-\s*(\d{4})', txt)
            num = f'{m.group(2)}-{int(m.group(1)):06d}' if m else did
            name = f'{OUT}/{num} ({did}).txt'
            open(name, 'w', encoding='utf-8').write(f'Fuente: {url}\nDescargado: {datetime.date.today()}\n\n' + txt)
            informe.append(f'- {num} | {did} | {len(txt)} caracteres')
            return
        except Exception as e:
            err = str(e)[:150]
            await page.wait_for_timeout(5000)
    informe.append(f'- ERROR {did}: {err}')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        page = await b.new_page(locale='es-CR')
        for u in urls:
            await una(page, u)
        await b.close()
    open('herramientas/ultimo_nexus.md', 'w', encoding='utf-8').write('# Último pedido NexusPJ\n\n' + '\n'.join(informe) + '\n')
    print('\n'.join(informe))
asyncio.run(main())
