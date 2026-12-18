"""Teste completo do app: calculadora, arquivo do Bambu Studio, lápis, vendas, troca de preço, pedidos, telefone, foto, medidas, código MakerWorld e PIN.

Como rodar (na pasta do repositório):
  1. pip install playwright pillow && playwright install chromium
  2. Em outro terminal, sirva o app em modo local:
       python3 -m http.server 8766
     (com firebase-config.js = null, para não mexer nos dados da nuvem)
  3. python3 tests/regressao.py
"""
import os, tempfile, zipfile
URL = os.environ.get('APP_URL', 'http://localhost:8766/')
import asyncio, urllib.parse
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
FOTO = os.path.join(tempfile.gettempdir(), 'teste-foto.jpg')
im = Image.new('RGB', (3000, 4000), '#e9e4dc'); ImageDraw.Draw(im).rounded_rectangle([700, 1300, 2300, 2700], radius=300, fill='#ff6a00'); im.save(FOTO, quality=92)
ok=[];falhas=[]
def check(n,c,x=''): (ok if c else falhas).append(n+('' if c else f' -> {x}'))
R=lambda v:'R$\xa0'+f'{v:.2f}'.replace('.',',')
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script("window.__o=[];window.open=u=>window.__o.push(u)")
        await pg.goto(URL); await pg.wait_for_timeout(500)
        async def money(sel,v):
            await pg.tap(sel)
            for _ in range(8): await pg.keyboard.press('Backspace')
            await pg.keyboard.type(v); await pg.wait_for_timeout(80)
        # --- calculadora
        check('abre limpo', await pg.text_content('#price')==R(0))
        # --- botão Pegar do Bambu Studio (arquivos fatiados montados aqui; 2 mesas em 2 arquivos)
        def fatiado(nome, mesas):
            caminho=os.path.join(tempfile.gettempdir(), nome)
            pl=''.join(f'<plate><metadata key="prediction" value="{s}"/><metadata key="weight" value="{g}"/>'+''.join(f'<object identify_id="{i}" name="p" skipped="false" />' for i in range(o))+'</plate>' for s,g,o in mesas)
            with zipfile.ZipFile(caminho,'w',zipfile.ZIP_DEFLATED) as z: z.writestr('Metadata/slice_info.config', f'<?xml version="1.0"?><config><header/>{pl}</config>')
            return caminho
        await pg.set_input_files('#bambuArq',[fatiado('Teste_Bambu_plate_1.gcode.3mf',[(23108,75.77,15)]),fatiado('Teste_Bambu_plate_2.gcode.3mf',[(9072,29.51,5)])]); await pg.wait_for_timeout(300)
        vals=[await pg.input_value(f'#{i}') for i in ('nome','peso','qtd','horas','minutos')]
        check('Bambu preenche os campos', vals==['Teste Bambu','105.28','20','8','56'], vals)
        check('Bambu mostra aviso', 'Pronto! 2 mesas, 20 peças' in await pg.text_content('#bambuMsg') and await pg.is_visible('#bambuMsg'), await pg.text_content('#bambuMsg'))
        with zipfile.ZipFile(os.path.join(tempfile.gettempdir(),'Projeto.3mf'),'w') as z: z.writestr('Metadata/slice_info.config','<config><header/></config>')
        await pg.set_input_files('#bambuArq',os.path.join(tempfile.gettempdir(),'Projeto.3mf')); await pg.wait_for_timeout(300)
        check('Bambu avisa projeto sem fatiar', 'não foi fatiado' in await pg.text_content('#bambuMsg') and await pg.input_value('#qtd')=='20', await pg.text_content('#bambuMsg'))
        await pg.click('#limpar'); await pg.wait_for_timeout(100)
        check('Limpar some o aviso do Bambu', await pg.is_hidden('#bambuMsg') and await pg.input_value('#peso')=='')
        await pg.fill('#nome','Chaveiro'); await pg.fill('#peso','76'); await pg.fill('#qtd','15'); await pg.fill('#horas','6'); await pg.fill('#minutos','25')
        await pg.click('#extras'); await pg.keyboard.type('30'); await pg.click('#presets button[data-v="200"]')
        check('preço 3,50', await pg.text_content('#price')==R(3.5))
        await pg.fill('#peso','12.5'); check('peso decimal', 'Filamento R$\xa00,08' in await pg.text_content('#legend'), await pg.text_content('#legend')); await pg.fill('#peso','76')
        # --- lápis
        await pg.click('#editarPreco'); await money('#precoManual','400'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(100)
        check('lápis 4,00', await pg.text_content('#price')==R(4) and await pg.is_visible('#sugerido'))
        await pg.click('#editarPreco'); await money('#precoManual','80'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(100)
        check('alerta abaixo do custo', 'perdem' in await pg.text_content('#alertaTag') and await pg.is_visible('#alertaTag'))
        await pg.click('#editarPreco'); await money('#precoManual','105'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(100)
        check('alerta só custo (1,05)', 'só pagam o custo' in await pg.text_content('#alertaTag'), await pg.text_content('#alertaTag'))
        await pg.click('#voltarSugerido'); check('volta sugerido', await pg.text_content('#price')==R(3.5) and await pg.is_hidden('#alertaTag'))
        await pg.click('#save'); await pg.wait_for_timeout(200); await pg.click('#save'); await pg.wait_for_timeout(200)
        # --- catálogo e vendas
        await pg.click('#tabs a[data-v="pecas"]'); await pg.wait_for_timeout(200)
        check('não duplica', (await pg.text_content('#listaPecas')).count('Chaveiro')==1)
        # olho: custo e lucro escondidos do cliente por padrão
        cat=await pg.text_content('#listaPecas'); tot=await pg.text_content('#totPecas')
        check('custo escondido no catálogo', 'custo' not in cat and '••••' in tot, (cat[:80],tot))
        await pg.click('#listaPecas button[data-a="varias"]'); await pg.wait_for_timeout(80)
        check('venda sem custo com olho fechado', 'custo' not in await pg.text_content('#vendaCatalogo') and await pg.text_content('#vendaAviso')=='')
        await pg.tap('#vendaPreco')
        for _ in range(8): await pg.keyboard.press('Backspace')
        await pg.keyboard.type('50'); await pg.wait_for_timeout(80)
        check('aviso de prejuízo sem números', await pg.text_content('#vendaAviso')=='Atenção: esse preço é menor que o custo!')
        await pg.click('#vendaCancelar')
        await pg.click('#olho'); await pg.wait_for_timeout(80)
        check('olho mostra custo e lucro', 'custo R$' in await pg.text_content('#listaPecas') and '••••' not in await pg.text_content('#totPecas'))
        await pg.click('#listaPecas button[data-a="varias"]'); await pg.tap('#vendaQtd'); await pg.keyboard.type('10'); await pg.wait_for_timeout(80)
        check('venda 10 = 35', await pg.text_content('#vendaTotal')==R(35) and 'ganham' in await pg.text_content('#vendaAviso'))
        await money('#vendaPreco','50'); check('venda prejuízo', 'PERDEM' in await pg.text_content('#vendaAviso'))
        await money('#vendaPreco','350'); await pg.click('#formVenda button[type=submit]'); await pg.wait_for_timeout(300)
        check('total recebido 35', R(35) in await pg.text_content('#totPecas'))
        vend = lambda v: pg.text_content(f'#totPecas .vend:has-text("{v}")')
        check('venda do Davi no total do Davi', R(35) in await vend('Davi') and R(0) in await vend('Theo'), (await vend('Davi'), await vend('Theo')))
        # --- quem está vendendo: troca no topo
        await pg.click('#vendedor button[data-k="Theo"]'); await pg.wait_for_timeout(100)
        check('topo marca Theo', await pg.get_attribute('#vendedor button[data-k="Theo"]','aria-pressed')=='true')
        await pg.click('#listaPecas button[data-a="vendi"]'); await pg.wait_for_timeout(200)
        check('vendi uma vai para o Theo', R(3.5) in await vend('Theo') and R(35) in await vend('Davi'), await vend('Theo'))
        await pg.click('#listaPecas button[data-a="desfazer"]'); await pg.wait_for_timeout(200)
        check('desfazer 1', R(35) in await pg.text_content('#totPecas') and R(0) in await vend('Theo'))
        # Vendi várias com o vendedor trocado na janela
        await pg.click('#listaPecas button[data-a="varias"]'); await pg.wait_for_timeout(100)
        check('janela já vem com o Theo', await pg.get_attribute('#vendaQuem button[data-k="Theo"]','aria-pressed')=='true')
        await pg.click('#vendaQuem button[data-k="Davi"]'); await pg.click('#formVenda button[type=submit]'); await pg.wait_for_timeout(300)
        check('trocar na janela registra para o Davi', R(38.5) in await vend('Davi'), await vend('Davi'))
        await pg.click('#listaPecas button[data-a="desfazer"]'); await pg.wait_for_timeout(200)
        await pg.click('#vendedor button[data-k="Davi"]')
        # --- olho fecha sozinho ao sair da aba
        await pg.click('#tabs a[data-v="calcular"]'); await pg.click('#tabs a[data-v="pecas"]'); await pg.wait_for_timeout(100)
        check('olho fecha ao trocar de aba', 'custo' not in await pg.text_content('#listaPecas'))
        # --- pedido: telefone, preço combinado, desconto
        await pg.click('#listaPecas button[data-a="orcar"]'); await pg.wait_for_timeout(200)
        await pg.fill('#cliente','João'); await pg.click('#formPedido button[type=submit]')
        check('telefone obrigatório', 'WhatsApp' in await pg.text_content('#formErro'))
        await pg.tap('#fone'); await pg.keyboard.type('19998765432'); check('fone formatado', await pg.input_value('#fone')=='(19) 99876-5432')
        await money('#itensForm .preco','800'); check('boa negociação', 'Boa negociação' in await pg.text_content('#formLucro'))
        await money('#desconto','100'); check('desconto aviso ok', await pg.eval_on_selector('#formLucro','e=>e.className')=='aviso ok' and await pg.text_content('#formTotal')==R(7))
        await money('#itensForm .preco','50'); await money('#desconto','0')
        check('item abaixo do custo', await pg.eval_on_selector('#formLucro','e=>e.className')=='aviso neg')
        await money('#itensForm .preco','800')
        await pg.click('#formPedido button[type=submit]'); await pg.wait_for_timeout(200); await pg.click('#dlgSim'); await pg.wait_for_timeout(150); await pg.click('#dlgSim'); await pg.wait_for_timeout(200)
        o=await pg.evaluate('window.__o'); msg=urllib.parse.unquote(o[-1].split('text=')[1])
        check('abre conversa do cliente', o[-1].startswith('https://wa.me/5519998765432?'), o[-1][:40])
        await pg.wait_for_timeout(2600)
        check('pedido mostra quem vendeu', 'vendido por Davi' in await pg.text_content('#listaPedidos'))
        check('mensagem 8,00', '1x Chaveiro — R$\xa08,00' in msg, msg[:150])
        await pg.wait_for_timeout(2600)
        await pg.click('#listaPedidos button[data-a="sinal"]'); await pg.click('#dlgSim'); await pg.wait_for_timeout(200)
        await pg.click('#listaPedidos button[data-a="entregue"]'); await pg.click('#dlgSim'); await pg.wait_for_timeout(2600)
        check('entregue com lucro', 'Entregue' in await pg.text_content('#listaPedidos'))
        # --- pagamento: tudo de uma vez
        async def novo_pedido(cliente):
            await pg.click('#novoPedido'); await pg.wait_for_timeout(150); await pg.fill('#cliente', cliente)
            await pg.tap('#fone'); await pg.keyboard.type('19998765432')
            await pg.click('#formPedido button[type=submit]'); await pg.wait_for_timeout(200); await pg.click('#dlgNao'); await pg.wait_for_timeout(2600)
        card = lambda c: f'#listaPedidos > li:has-text("{c}")'
        await novo_pedido('Maria')
        antes = await pg.text_content('#totPedidos')
        await pg.click(card('Maria')+' button[data-a="tudo"]'); await pg.wait_for_timeout(150)
        check('pergunta pagou tudo', 'pagou tudo' in await pg.text_content('#dlgTexto')); await pg.click('#dlgSim'); await pg.wait_for_timeout(300)
        txt = await pg.text_content(card('Maria'))
        check('etiqueta Pago e falta zero', 'Pago' in txt and 'Falta: R$\xa00,00' in txt, txt[:200])
        check('botão só Entreguei', await pg.text_content(card('Maria')+' button[data-a="entregue"]') == 'Entreguei')
        check('sem botão pagou o resto', await pg.eval_on_selector_all(card('Maria')+' button[data-a="resto"]','b=>b.length') == 0)
        tot = await pg.text_content('#totPedidos'); check('a receber não conta pedido pago', 'A receber na entregaR$\xa00,00' in tot, tot)
        await pg.click(card('Maria')+' button[data-a="msgConf"]'); msg = urllib.parse.unquote((await pg.evaluate('window.__o'))[-1].split('text=')[1])
        check('mensagem pagamento total', 'pagamento total' in msg and 'Nada a pagar na entrega' in msg, msg)
        await pg.click(card('Maria')+' button[data-a="voltar"]'); await pg.wait_for_timeout(300)
        check('ainda não pagou volta a esperar', 'Esperando pagar a metade' in await pg.text_content(card('Maria')))
        # --- pagou a metade e depois o resto antes da entrega
        await novo_pedido('Ana')
        await pg.click(card('Ana')+' button[data-a="sinal"]'); await pg.click('#dlgSim'); await pg.wait_for_timeout(300)
        check('com metade aparece pagou o resto', await pg.eval_on_selector_all(card('Ana')+' button[data-a="resto"]','b=>b.length') == 1)
        await pg.click(card('Ana')+' button[data-a="resto"]'); await pg.wait_for_timeout(150); await pg.click('#dlgSim'); await pg.wait_for_timeout(300)
        txt = await pg.text_content(card('Ana'))
        check('resto pago: Pago e falta zero', 'Pago' in txt and 'Falta: R$\xa00,00' in txt)
        await pg.click(card('Ana')+' button[data-a="voltar"]'); await pg.wait_for_timeout(300)
        txt = await pg.text_content(card('Ana'))
        check('desfazer resto volta à metade', 'Imprimindo' in txt and 'Metade paga' in txt, txt[:200])
        await pg.click(card('Ana')+' button[data-a="entregue"]'); await pg.wait_for_timeout(150)
        check('entrega com metade cobra o resto', 'recebeu o resto' in await pg.text_content('#dlgTexto')); await pg.click('#dlgNao'); await pg.wait_for_timeout(150)
        # --- foto
        await pg.click('#tabs a[data-v="pecas"]'); await pg.wait_for_timeout(200)
        async with pg.expect_file_chooser() as fc: await pg.click('#listaPecas .foto')
        await (await fc.value).set_files(FOTO); await pg.wait_for_timeout(1500)
        check('foto aparece', await pg.eval_on_selector_all('#listaPecas .foto img','i=>i.length')==1)
        # --- código MakerWorld: só aparece com o olho aberto
        peca = '#listaPecas > li:has-text("Chaveiro")'
        check('MK escondido com olho fechado', await pg.eval_on_selector_all(peca+' button[data-a="mk"]','b=>b.length')==0)
        await pg.click('#olho'); await pg.wait_for_timeout(100)
        await pg.click(peca+' button[data-a="mk"]'); await pg.wait_for_timeout(100)
        await pg.fill('#mkCampo','chaveiro'); await pg.click('#formMK button[type=submit]')
        check('MK inválido avisa', 'Não entendi' in await pg.text_content('#mkAviso') and await pg.evaluate("document.getElementById('dlgMK').open"))
        await pg.fill('#mkCampo','https://makerworld.com/pt/models/3165354-our-lady-of-the-rosary#profileId-3577775')
        await pg.click('#formMK button[type=submit]'); await pg.wait_for_timeout(300)
        href = await pg.get_attribute(peca+' a.mk','href')
        check('MK salvo com link do perfil', href=='https://makerworld.com/pt/models/3165354#profileId-3577775' and 'MK 3165354' in await pg.text_content(peca+' a.mk'), href)
        await pg.click('#olho'); await pg.wait_for_timeout(100)
        check('MK some ao esconder', await pg.eval_on_selector_all(peca+' a.mk','a=>a.length')==0 and '3165354' not in await pg.text_content('#listaPecas'))
        # --- medidas: sempre à vista, na frente do nome
        await pg.click(peca+' button[data-a="medidas"]'); await pg.wait_for_timeout(100)
        await pg.fill('#medCampo','  8 × 6   × 3 cm '); await pg.click('#formMedidas button[type=submit]'); await pg.wait_for_timeout(300)
        check('medidas na frente do nome (olho fechado)', '8 × 6 × 3 cm' in await pg.text_content(peca+' .nm'), await pg.text_content(peca+' .nm'))
        # --- trocar preço: só com o olho aberto; muda o preço de tabela, não as vendas já feitas
        check('trocar preço escondido com olho fechado', await pg.eval_on_selector_all(peca+' button[data-a="preco"]','b=>b.length')==0)
        await pg.click('#olho'); await pg.wait_for_timeout(100)
        tot_antes = await pg.text_content('#totPecas')
        await pg.click(peca+' button[data-a="preco"]'); await pg.wait_for_timeout(100)
        check('trocar preço abre com o preço atual', await pg.input_value('#precoNovo')=='3,50' and 'custo de cada' in await pg.text_content('#precoInfo'))
        await money('#precoNovo','001'); await pg.click('#formPreco button[type=submit]'); await pg.wait_for_timeout(150)
        check('preço abaixo do custo pede confirmação', 'abaixo do custo' in await pg.text_content('#dlgTexto'))
        await pg.click('#dlgNao'); await pg.wait_for_timeout(150)
        check('voltar mantém o preço antigo', R(3.5) in await pg.text_content(peca+' .pr') and await pg.evaluate("document.getElementById('dlgPreco').open"))
        await money('#precoNovo','500'); await pg.click('#formPreco button[type=submit]'); await pg.wait_for_timeout(300)
        check('preço novo no catálogo', await pg.text_content(peca+' .pr')==R(5), await pg.text_content(peca+' .pr'))
        check('vendas antigas não mudam com o preço novo', await pg.text_content('#totPecas')==tot_antes)
        await pg.click(peca+' button[data-a="preco"]'); await pg.wait_for_timeout(100)
        await money('#precoNovo','350'); await pg.click('#formPreco button[type=submit]'); await pg.wait_for_timeout(300)
        check('preço volta para 3,50', await pg.text_content(peca+' .pr')==R(3.5))
        await pg.click('#olho'); await pg.wait_for_timeout(100)
        # --- Marketplace (Mercado Livre, valores padrão: 12%, R$ 6,75 abaixo de R$ 79, metade abaixo de R$ 12,50)
        await pg.click('#tabs a[data-v="mercado"]'); await pg.wait_for_timeout(200)
        ml = '#listaML li:has-text("Chaveiro")'
        txt = await pg.text_content(ml)
        check('marketplace: 1 un de R$ 3,50 anuncia por R$ 9,50', R(9.5) in txt and 'Vocês recebem' in txt and R(3.61) in txt, txt[:300])
        check('marketplace: avisa metade abaixo de R$ 12,50 e sugere kit de 20', 'metade do preço' in txt and 'Com 20 unidades' in txt, txt[-300:])
        await pg.fill(ml+' .kit', '10'); await pg.wait_for_timeout(100)
        txt = await pg.text_content(ml)
        check('marketplace: kit de 10 anuncia por R$ 47,50', R(47.5) in txt and R(4.75)+' cada' in txt, txt[:300])
        await pg.fill(ml+' .kit', '20'); await pg.wait_for_timeout(100)
        txt = await pg.text_content(ml)
        check('marketplace: kit de 20 passa de R$ 79 sem custo por unidade', R(80) in txt and 'não tem custo por unidade' in txt, txt[:300])
        await pg.click('#tabs a[data-v="pecas"]'); await pg.wait_for_timeout(900); await pg.click('#tabs a[data-v="mercado"]'); await pg.wait_for_timeout(200)
        check('marketplace: kit fica salvo na peça', await pg.input_value(ml+' .kit') == '20')
        # --- PIN
        await pg.click('#tabs a[data-v="ajustes"]'); await pg.fill('#pin','1234'); await pg.fill('#pin2','1234'); await pg.click('#pinOk'); await pg.wait_for_timeout(300)
        check('PIN abre ajustes', await pg.is_visible('#ajustesConteudo'))
        # --- Pix Copia e Cola: sem nome e cidade o app avisa; com tudo preenchido, manda o código com o valor certo
        def crc16(t):
            c = 0xFFFF
            for ch in t:
                c ^= ord(ch) << 8
                for _ in range(8): c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
            return f'{c:04X}'
        def campos(t):
            r, i = {}, 0
            while i < len(t): n = int(t[i+2:i+4]); r[t[i:i+2]] = t[i+4:i+4+n]; i += 4 + n
            return r
        await pg.fill('#pix', 'f2ed92c9-112e-4def-abcc-8dfe3862dd40'); await pg.wait_for_timeout(700)
        await pg.click('#tabs a[data-v="pedidos"]'); await pg.wait_for_timeout(200)
        await pg.click('#listaPedidos > li:has-text("Maria") button[data-a="pixSinal"]'); await pg.wait_for_timeout(150)
        check('pix sem nome e cidade avisa o que falta', 'o nome do recebedor, a cidade' in await pg.text_content('#dlgTexto')); await pg.click('#dlgNao')
        await pg.click('#tabs a[data-v="ajustes"]'); await pg.fill('#pin','1234'); await pg.click('#pinOk'); await pg.wait_for_timeout(200)
        await pg.fill('#pixNome', 'José da Silva'); await pg.fill('#pixCidade', 'São Paulo'); await pg.wait_for_timeout(700)
        await pg.click('#tabs a[data-v="pedidos"]'); await pg.wait_for_timeout(200)
        n0 = len(await pg.evaluate('window.__o'))
        await pg.click('#listaPedidos > li:has-text("Maria") button[data-a="pixSinal"]'); await pg.wait_for_timeout(150)
        o = await pg.evaluate('window.__o'); codigo = urllib.parse.unquote(o[-1].split('text=')[1])
        c = campos(codigo)
        check('pix abre o WhatsApp do cliente só com o código', len(o) == n0 + 1 and o[-1].startswith('https://wa.me/5519998765432?') and codigo.startswith('000201'), codigo[:40])
        check('pix: chave, nome e cidade sem acento', campos(c['26'])['01'] == 'f2ed92c9-112e-4def-abcc-8dfe3862dd40' and c['59'] == 'JOSE DA SILVA' and c['60'] == 'SAO PAULO', c)
        check('pix: valor da metade e CRC válido', c['54'] == '1.75' and codigo[-4:] == crc16(codigo[:-4]), (c.get('54'), codigo[-8:]))
        await pg.click('#listaPedidos > li:has-text("Ana") button[data-a="pixResto"]'); await pg.wait_for_timeout(150)
        cr = campos(urllib.parse.unquote((await pg.evaluate('window.__o'))[-1].split('text=')[1]))
        check('pix do resto com o valor que falta', cr['54'] == '1.75', cr.get('54'))
        await pg.click('#listaPedidos > li:has-text("Maria") button[data-a="msgOrc"]'); await pg.wait_for_timeout(150)
        msg = urllib.parse.unquote((await pg.evaluate('window.__o'))[-1].split('text=')[1])
        check('orçamento leva as medidas da peça', 'Chaveiro (8 × 6 × 3 cm)' in msg, msg[:200])
        check('orçamento avisa que o Pix Copia e Cola vem na próxima mensagem', 'Pix Copia e Cola' in msg and 'Se preferir, a chave Pix:' in msg, msg[-300:])
        await pg.click('#tabs a[data-v="ajustes"]'); await pg.wait_for_timeout(100)
        await pg.reload(); await pg.wait_for_timeout(600)
        check('dados persistem (3 pedidos)', await pg.eval_on_selector_all('#listaPedidos > li','l=>l.length')==3)
        check('sem rolagem lateral', await pg.evaluate('document.documentElement.scrollWidth')==390)
        check('sem erros', not errs, errs)
        await b.close()
asyncio.run(m())
print(f'PASSOU {len(ok)}/{len(ok)+len(falhas)}'); [print(' FALHOU:',f) for f in falhas]
