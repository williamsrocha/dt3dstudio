# DT 3D STUDIO — Documentação do projeto

App de cálculo de preços, catálogo e pedidos da **DT 3D STUDIO**, uma pequena empresa de impressão 3D.

| | |
|---|---|
| **App** | https://williamsrocha.github.io/dt3dstudio/ |
| **Código** | este repositório, branch `main` (publicado pelo GitHub Pages) |
| **Dados** | Firebase Firestore, projeto `dt3dstudio-b1bc5`, plano Spark (gratuito) |
| **Instagram** | [@dt3dstudio](https://instagram.com/dt3dstudio) |

## O que o app faz

### Quem está vendendo
- No topo do app: **Vendendo agora: Davi / Theo**. Cada celular lembra o seu dono; no celular do papai, troca com um toque.
- As **peças são da loja** (DT 3D STUDIO): não existe mais "quem fez". O que conta é **quem vendeu**.
- Cada venda (Vendi uma!, Vendi várias) e cada pedido guardam **quem vendeu**; na janela do Vendi várias e no pedido dá para trocar na hora.
- Totais **por vendedor** no Catálogo (recebido e quantidade; lucro só com o olho aberto) e nos Pedidos (já recebido).
- Vendas antigas, feitas antes dessa mudança, contam para quem estava marcado na peça.

### Calcular
- Preço sugerido por peça a partir de:
  - **peso** e **tempo** da impressão **inteira** (como no fatiador), divididos pela **quantidade de peças** que saíram;
  - **extras de uma peça** (argola, ímã, tinta…), somados a cada peça;
  - **reserva para falhas** (sobre filamento, energia e desgaste; os extras não se perdem numa falha);
  - **lucro em cima do custo** (botões Metade a mais / O dobro / O triplo, ou porcentagem livre);
  - **arredondamento** para cima (ex.: de R$ 0,50 em R$ 0,50).
- **Lápis na etiqueta**: deixa escolher o preço da peça antes de salvar no catálogo (mostra o sugerido pelo app, recalcula o lucro e avisa se ficar abaixo do custo). Escolher um botão de lucro, tocar em "Usar o sugerido" ou em **Limpar** volta ao preço calculado.
- **Pegar do Bambu Studio**: escolhe um ou vários arquivos fatiados (`.gcode.3mf`, uma mesa por arquivo ou todas num só) e o app preenche nome, peso, quantidade e tempo, somando todas as mesas. Mostra uma linha só: "Pronto! 4 mesas, 50 peças. Confira a quantidade." (a quantidade conta os objetos da mesa; peça feita em partes separadas conta mais de uma vez). Projeto sem fatiar avisa para exportar o arquivo fatiado. O arquivo é lido no próprio aparelho, sem ir para servidor; funciona no notebook e no celular.
- Sempre abre limpo; botão **Limpar** volta ao começo.
- Atalho **Mandar o preço para um cliente**: salva a peça e abre o pedido.

### Catálogo
- Preço de **tabela** de cada peça e quem fez (cor da borda: Davi azul, Theo verde).
- **Foto** da peça: cortada em quadrado e reduzida a 320×320 (até ~30 KB) no próprio aparelho.
- **Vendi uma!** para vender uma peça na hora (escola), pelo preço do catálogo.
- **Vendi várias**: quantidade e preço de cada (vem do catálogo, pode mudar, por ex. preço de pacote), com total, lucro e aviso se ficar abaixo do custo.
- Cada venda guarda o **valor real recebido**; "Dinheiro recebido" e "Lucro de verdade" usam esses valores. Somas feitas no servidor: dois celulares não perdem venda.
- **Unidades em pedidos**: cada peça mostra "vendidas: X na escola · Y em pedidos". Y soma a quantidade da peça nos pedidos já pagos (metade ou tudo) ou entregues; orçamento esperando pagamento não conta. É só contagem: o dinheiro dos pedidos fica na aba Pedidos, e o "Dinheiro recebido" do catálogo continua só com as vendas na hora, para nada ser contado duas vezes. Não grava nada no Firestore (é calculado a partir dos pedidos).
- **Desfazer última venda** desfaz a venda inteira (ex.: as 10 unidades de uma vez).
- **Olho "Ver custo"**: o custo de cada peça e o "Lucro de verdade" ficam **escondidos do cliente** por padrão. Tocar no olho mostra; esconde sozinho ao trocar de aba ou quando a tela apaga. Sem PIN, porque os meninos precisam ver o custo para negociar. Na janela do Vendi várias, com o olho fechado, o aviso de prejuízo continua, mas sem valores.
- **Trocar preço**: botão em cada peça, só com o olho aberto (como o custo e o código MK), para atualizar o preço de tabela de peças cadastradas há tempo. A janela mostra o preço atual e o custo, avisa o lucro de cada peça e pede confirmação se o preço novo ficar abaixo do custo. Muda **só o preço do catálogo**: vendas já registradas continuam com o valor recebido na época (peças antigas, que só tinham a contagem de vendidas, têm o recebido gravado antes da troca) e pedidos já feitos continuam com o preço combinado. O custo da peça não muda.
- **Medidas**: campo livre e opcional na calculadora (ex.: "8 × 6 × 3 cm", "10 cm de altura", até 40 letras) e botão **Medidas** em cada peça para colocar, corrigir ou tirar (deixando vazio). Aparecem **sempre**, numa etiqueta ao lado do nome, porque são para o cliente. Também vão no **Copiar catálogo** e nas mensagens do pedido, como em "1x Mickey Christmas (8 × 6 × 3 cm)". As mensagens buscam as medidas no catálogo, então valem também para pedidos já feitos.
- **Código MakerWorld (MK)**: campo opcional na calculadora ("Código MakerWorld") e botão **Código MK** em cada peça. Aceita o link do modelo colado do MakerWorld ou só o número; guarda o número do modelo e, se o link tiver, o perfil de impressão (`#profileId-…`). No catálogo aparece **MK 3165354**, que abre o modelo no MakerWorld (já no perfil certo) para mandar imprimir. Fica **escondido junto com o custo** (só aparece com o olho aberto), para o cliente não ver de onde vem o modelo.
- **Copiar catálogo para o WhatsApp**.

### Pedidos (encomendas)
- **Nome e WhatsApp do cliente obrigatórios**; número formatado automaticamente, `(19) 99999-9999`.
- **Preço combinado por peça**: vem do catálogo e pode ser mudado para aquele cliente; o catálogo não muda.
- **Desconto** no total do pedido.
- **Avisos de negociação**: ainda ganham / só pagam o custo / prejuízo (com confirmação ao salvar).
- Fluxo: **Esperando pagar a metade → Imprimindo → Entregue**.
- Pagamento: **Cliente pagou a metade** ou **Cliente pagou tudo**; com a metade paga, **Cliente pagou o resto** antes da entrega. Pedido pago mostra a etiqueta **Pago**, "Falta: R$ 0,00" e só o botão **Entreguei**; a confirmação diz "Nada a pagar na entrega!". "Ainda não pagou" desfaz um passo (o resto ou o primeiro pagamento).
- **Entreguei, falta receber** (fiado): com a metade paga, o cliente leva a peça e paga o resto depois. O app pergunta **até quando** ele vai pagar (sugere 7 dias; campo `pagarAte`). O pedido fica **Entregue** com a etiqueta **"Falta receber R$ X"**, que vira **"Vence hoje"** no dia e **"Atrasado"** (vermelho) depois. Botões: **Lembrar o cliente no WhatsApp** (mensagem com valor e data), **Mandar Pix do resto**, **Cliente pagou o resto** (fica entregue e pago), **Mudar a data** e **Desfazer entrega**. O resto do fiado **não entra** em "A receber na entrega" e o lucro do pedido só entra em "Lucro dos entregues" quando o resto for pago.
- Mensagens prontas pelo WhatsApp: **orçamento** (com Pix e sinal de 50%) e **confirmação** (com data de entrega).
- **Pix Copia e Cola**: botões "Mandar Pix Copia e Cola (metade)" e "Mandar Pix do resto" mandam uma mensagem **só com o código**. O cliente copia a mensagem inteira, cola no banco (Pix → Pix Copia e Cola) e o valor já vem preenchido. Precisa de chave, nome do recebedor e cidade nos Ajustes.
- Totais: para imprimir, já recebido, a receber na entrega, **fiado** (só aparece quando há; mostra quantos clientes e quantos atrasados), lucro dos entregues.

### Ajustes
- Chave Pix, validade do orçamento, prazo padrão e custos da impressora (rolo, potência, tarifa, desgaste, falhas, arredondamento).
- Trancados por um **PIN** criado no próprio app. Só o *hash* do PIN é salvo. É uma tranca contra crianças, não uma proteção forte.
- Mostra o **código da família** e permite sair do aparelho.

### Marketplace (Mercado Livre)
- Para cada peça do catálogo, o **preço do anúncio** para vocês receberem no Mercado Livre **o mesmo que na escola**, já descontando a comissão e o custo por unidade.
- Mostra a conta: comissão, custo por unidade, frete, **quanto vocês recebem** e o lucro.
- **Kit:** campo "Unidades no anúncio" (fica salvo na peça). Avisa quando o preço fica abaixo de R$ 12,50 (o Mercado Livre fica com metade) e sugere quantas unidades fazem o kit passar do limite sem custo por unidade.
- **Tarifas nos Ajustes** (área do papai): comissão da categoria (padrão 12%, anúncio Clássico), custo por unidade abaixo do limite (padrão R$ 6,75), limite (R$ 79), frete e a regra dos 50% abaixo de R$ 12,50. São aproximadas: conferir no Simulador de Custos do Mercado Livre.
- Cálculo: para cada faixa de preço resolve `preço × (1 − comissão) − custo da faixa − frete ≥ valor da escola`, fica com o menor preço válido e arredonda para cima, conferindo de novo.

### Geral
- Instalável no celular (PWA), funciona sem internet e se atualiza sozinho quando há versão nova.
- Modo claro e escuro, acompanhando o celular.

## Estrutura técnica

| Arquivo | Para que serve |
|---|---|
| `index.html` | Telas, ícones (sprite SVG) e diálogos |
| `styles.css` | Visual; todas as cores vêm de variáveis em `:root` |
| `app.js` | Cálculo, catálogo, fotos, pedidos, mensagens, PIN e navegação |
| `store.js` | Dados: modo local (`localStorage`) ou nuvem (Firestore) |
| `bambu.js` | Lê o arquivo fatiado do Bambu Studio (`.gcode.3mf` é um ZIP; o tempo e o peso de cada mesa ficam em `Metadata/slice_info.config`); módulo puro, sem tela, sem biblioteca externa (usa `DecompressionStream` do navegador) |
| `mk.js` | Lê o código do MakerWorld (link ou número) e monta o link do modelo; módulo puro, sem tela |
| `pix.js` | Gera o **Pix Copia e Cola** (BR Code estático do Banco Central, com CRC16); módulo puro, sem tela |
| `firebase-config.js` | Configuração pública do Firebase (não é senha) |
| `firestore.rules` | Regras de segurança do banco: código da família + conferência de cada campo gravado (tipo e tamanho). **Campo novo no app precisa entrar aqui também** |
| `.gitignore` | Impede que segredos (`.env`), cache do Python e arquivos do sistema vão para o GitHub |
| `manifest.webmanifest`, `sw.js`, `icons/` | App instalável, offline e atualização automática |

**Dados no Firestore:** `familias/{codigo}` guarda a configuração; as subcoleções `pecas` e `pedidos` guardam o resto. As regras só aceitam códigos no formato `DT-XXXX-XXXX-XXXX`, não permitem listar códigos e não permitem apagar uma família inteira.

**Segurança da tela:** todo dado que vem da nuvem passa por `esc()` (texto), `n()` (número) ou `fotoSegura()` (foto) antes de entrar no HTML. Assim, mesmo que alguém com o código da família grave dados estranhos, nada roda como código no app.

**Regras de lucro:** um só lugar decide os avisos (`faixaLucro`: prejuízo, só o custo ou lucro) e as comparações de centavos (`iguais`), usados na etiqueta, nas vendas e nos pedidos.

**Valores de dinheiro:** campos de dinheiro usam digitação estilo app de banco (`8` → `0,08` → `0,80`); campos `type=number` (peso, tempo, quantidade) mantêm o ponto decimal.

## Testes

Na pasta `tests/` (instruções no começo de cada arquivo):

| Arquivo | O que testa |
|---|---|
| `tests/regressao.py` | O app inteiro: calculadora, botão Pegar do Bambu Studio, lápis, olho do custo, vendas e quem vendeu, pedidos (metade, tudo, resto), telefone, foto, medidas (na tela e na mensagem do orçamento), código MakerWorld (escondido com o olho fechado), Marketplace e PIN |
| `tests/seguranca.py` | Dados maliciosos vindos da nuvem não podem rodar código no app |
| `tests/bambu.test.mjs` | Leitura dos arquivos do Bambu Studio: uma e várias mesas, soma (exemplo dos 50 chaveiros), objetos pulados, projeto sem fatiar, arquivo inválido e nome da peça. Os arquivos de teste são montados no próprio teste, sem arquivos de clientes no repositório (`node --test tests/bambu.test.mjs`) |
| `tests/pix.test.mjs` | Gerador do Pix Copia e Cola: CRC conferido com o exemplo do manual do Banco Central, campos, acentos e valores (`node --test tests/pix.test.mjs`) |
| `tests/mk.test.mjs` | Código MakerWorld: link completo com perfil, só o número, "MK número", textos que não são código e link montado só com números (`node --test tests/mk.test.mjs`) |
| `tests/regras/` | Regras do Firestore no emulador: o uso normal do app passa e gravações estranhas são recusadas (`npm install` e `npm test` dentro da pasta; precisa de Node e Java) |

## Decisões

- Identidade visual **preto e laranja**, igual ao Instagram; Davi = azul, Theo = verde.
- **As peças são da loja; o que importa é quem vendeu.** Cada celular marca o seu vendedor.
- Textos **simples para as crianças** no app; mensagens ao cliente com termos formais (orçamento, sinal de 50%).
- **Chave Pix aleatória**, nunca CPF: o código é público e as mensagens podem ser encaminhadas.
- **Sem arquivo `.env`**: o app é um site estático sem build, então nada leria esse arquivo, e tudo o que vai para o navegador fica visível de qualquer jeito. A proteção real é feita pelas regras do Firestore e pela restrição da chave do Firebase ao domínio do site.
- **Chave do Firebase restrita ao site** (Google Cloud → APIs e serviços → Credenciais → *Browser key (auto created by Firebase)* → Restrições do aplicativo: Sites → `https://williamsrocha.github.io/*`). **Se o endereço do app mudar** (ex.: domínio próprio), incluir o novo endereço lá, senão a sincronização para. Para desfazer: Restrições do aplicativo → Nenhuma.
- O app usa só a marca DT; nenhum personagem ou logo de terceiros.
- Fotos guardadas na própria peça, **sem Firebase Storage** (que exige plano pago).
- **Orçamento pelo Bambu Studio**: encher cada mesa com o máximo de peças até completar a encomenda e exportar o arquivo fatiado (pasta `Downloads/BAMBU LAB/ORÇAMENTOS` no notebook). Não orçar com 1 peça sozinha na mesa: aquecimento e purga do AMS se dividem entre as peças, então o custo por peça sairia maior que o real. O botão do app fica **enxuto** (uma linha de aviso, sem tabela de mesas nem cores) para não complicar para os meninos.
- **Cada pedido é uma negociação**: o preço combinado vale só para aquele cliente; o catálogo é a tabela.

## Histórico

| Data | Mudança |
|---|---|
| 23/11/2026 | Primeira versão: calculadora, catálogo, pedidos com WhatsApp, PWA |
| 23/11/2026 | Firebase e código da família; PIN dos Ajustes |
| 23/11/2026 | Identidade preto e laranja; ícone DT; textos para crianças; ícones nos botões |
| 23/11/2026 | Campos de dinheiro estilo app de banco; atualização automática do app |
| 23/11/2026 | Revisão de código: peso decimal (12,5 g era lido como 125 g), vendas simultâneas, selo de conexão, limpeza de CSS |
| 24/11/2026 | Calculadora sempre abre limpa |
| 24/11/2026 | Desconto nos pedidos com avisos de lucro e prejuízo |
| 24/11/2026 | Dicas mais claras (peso e tempo da impressão inteira, extras de uma peça) |
| 24/11/2026 | Preço combinado por peça em cada pedido |
| 24/11/2026 | Fotos das peças no catálogo |
| 24/11/2026 | WhatsApp do cliente obrigatório e formatado |
| 24/11/2026 | Documentação do projeto em `docs/PROJETO.md` |
| 26/11/2026 | Lápis na etiqueta para escolher o preço da peça antes de salvar no catálogo |
| 26/11/2026 | **Vendi várias** (quantidade e preço por venda), valores reais recebidos e desfazer a última venda inteira |
| 26/11/2026 | Revisão de código: proteção contra dados maliciosos da nuvem (10 brechas fechadas), regra única de lucro/prejuízo, telefone com uma regra só, CSS sem regra duplicada; testes em `tests/` |
| 26/11/2026 | Vídeo de apresentação **v2** (vertical, 1 min 29 s, trilha original): lápis do preço, fotos, Vendi várias, preço combinado, WhatsApp obrigatório |
| 26/11/2026 | Olho no Catálogo: custo e lucro escondidos do cliente por padrão; testes atualizados (30 verificações) |
| 26/11/2026 | Pagamento total no pedido (**Cliente pagou tudo** e **Cliente pagou o resto**), totais e mensagem de confirmação corrigidos; testes: 41 verificações |
| 26/11/2026 | **Quem vendeu** no lugar de "quem fez": seletor no topo, vendedor em cada venda e pedido, totais por vendedor; peças passam a ser da loja; testes: 47 verificações |
| 26/11/2026 | `.gitignore` criado (`.env`, cache do Python, arquivos do sistema); cache do Python que estava no repositório foi removido |
| 26/11/2026 | Regras do Firestore reforçadas: só os campos que o app usa, com tipo e tamanho limitados (nome e cliente até 100 letras, foto só JPEG do app, vendedor só Davi ou Theo); teste no emulador em `tests/regras/` (10 cenários) |
| 27/11/2026 | Aba **Marketplace** (Mercado Livre, anúncio Clássico): preço do anúncio sem prejuízo, conta detalhada, kits e tarifas editáveis nos Ajustes; campos novos incluídos nas regras do Firestore; testes: app 52 verificações, regras 11 cenários |
| 27/11/2026 | Regras novas do Firestore **publicadas** no console do Firebase |
| 29/11/2026 | **Pix Copia e Cola** nos pedidos (metade e resto), com o valor já preenchido, porque copiar a chave do meio do texto era difícil para o cliente; nome do recebedor e cidade nos Ajustes; etiqueta do pedido não cobre mais o nome do cliente; testes: app 58, Pix 7, regras 11 |
| 30/11/2026 | Regras do Firestore (versão com Marketplace e Pix Copia e Cola) **publicadas** no console; testadas no emulador (11 cenários) e no app (venda e desfazer) |
| 30/11/2026 | Chave do Firebase (`apiKey`) restrita no Google Cloud: só funciona em `https://williamsrocha.github.io/*`; testado no app (venda e desfazer) |
| 01/12/2026 | Botão **Pegar do Bambu Studio** na calculadora: lê os arquivos fatiados (`.gcode.3mf`) e preenche nome, peso, quantidade e tempo somando as mesas; conferido com a encomenda real de 50 chaveiros (4 mesas, 256,82 g, 21 h 47 min); sem campo novo no Firestore; testes: app 62, Bambu 9, Pix 7 |
| 03/12/2026 | **Código MakerWorld (MK)** nas peças: campo na calculadora e botão em cada peça do catálogo; aceita link ou número e guarda modelo e perfil; link abre o modelo no MakerWorld; escondido junto com o custo; campos novos `mk` e `mkPerfil` nas regras do Firestore (só números, até 12 dígitos; perfil só com modelo); testes: app 66, MK 4, regras 11 (com casos novos), segurança OK |
| 03/12/2026 | Regras do Firestore com o código MakerWorld (`mk`, `mkPerfil`) **publicadas** no console |
| 03/12/2026 | **Medidas** das peças: campo livre na calculadora e botão em cada peça; etiqueta ao lado do nome, sempre visível; entram no Copiar catálogo e nas mensagens do pedido; peça repetida salva pela calculadora recebe medidas e código MK novos; campo novo `medidas` nas regras do Firestore (texto até 40 letras); testes: app 68, regras 11 (com casos novos), segurança OK |
| 03/12/2026 | Regras do Firestore com o campo `medidas` **publicadas** no console; testado no app |
| 18/12/2026 | Botão **Trocar preço** em cada peça do catálogo (só com o olho aberto): muda o preço de tabela sem mexer nas vendas já registradas nem nos pedidos; avisa lucro/prejuízo e pede confirmação abaixo do custo; peças antigas têm o recebido gravado antes da troca; sem campo novo no Firestore (nada a publicar no console); testes: app 75 |
| 18/12/2026 | **Entreguei, falta receber** (fiado) nos pedidos: entregue com só a metade paga e dia combinado para pagar o resto; etiqueta Falta receber / Vence hoje / Atrasado; lembrete e Pix do resto pelo WhatsApp; total **Fiado** separado; lucro só quando o resto é pago; campo novo `pagarAte` nas regras do Firestore (número inteiro, data em milissegundos); testes: app 83, regras 11 (com casos novos), segurança OK |
| 18/12/2026 | Regras do Firestore com o campo `pagarAte` (fiado) **publicadas** no console; app conferido |
| 18/12/2026 | Catálogo mostra as **unidades vendidas em pedidos** (pagos ou entregues) ao lado das vendidas na escola, sem misturar o dinheiro; sem campo novo no Firestore; testes: app 84, segurança OK |

## Pendências e ideias

- [ ] Criar a chave Pix aleatória e cadastrar em Ajustes.
- [x] ~~Avaliar **Vendi mais barato**~~: resolvido pelo **Vendi várias** (26/11/2026).
- [ ] Avaliar **Modo treino** (testes separados dos dados reais).
- [ ] Gerar **imagem do catálogo** com fotos e preços para Instagram e WhatsApp.
- [x] ~~Atualizar o vídeo de apresentação~~: feita a v2 em 26/11/2026.
- [ ] Vídeo: versão narrada pelo Davi ou versão curta de 30 s para Reels.
- [ ] Conferir no Simulador de Custos do Mercado Livre a comissão e o custo por unidade da categoria das peças e ajustar nos Ajustes.
- [ ] Avaliar a integração pela API do Mercado Livre (importar vendas, publicar anúncios, estoque). Precisa de um pequeno servidor para guardar a chave secreta (não pode ficar no app, que é público).
- [ ] Refazer o vídeo quando entrarem funções novas.
- [x] ~~Reforçar as regras do Firestore validando os campos gravados~~: feito em 26/11/2026.
- [x] ~~Publicar o novo `firestore.rules` no console do Firebase~~: publicado em 27/11/2026.
- [x] ~~Publicar de novo o `firestore.rules` (versão de 29/11, com nome do recebedor e cidade do Pix)~~: publicado em 30/11/2026.
- [ ] Preencher **nome do recebedor** e **cidade** da conta Pix nos Ajustes.
- [ ] Testar um Pix Copia e Cola de verdade com valor pequeno (ex.: um pedido de teste de R$ 1,00), pagando do celular do papai, antes de usar com clientes.
- [x] ~~Restringir a chave do Firebase (`apiKey`) no Google Cloud~~: feito em 30/11/2026.
- [x] ~~Publicar o `firestore.rules` de 03/12 (campos `mk` e `mkPerfil` do código MakerWorld)~~: publicado em 03/12/2026.
- [x] ~~Testar no celular se o link **MK** abre o modelo certo no MakerWorld~~: testado em 03/12/2026, tudo certo.
- [x] ~~Publicar o `firestore.rules` com o campo `medidas`~~: publicado em 03/12/2026 e testado no app (medidas continuam depois de reabrir).
- [ ] Colocar as medidas nas peças que já estão no catálogo (botão **Medidas**).
- [ ] Cadastrar o código MK nas peças que já estão no catálogo (botão **Código MK**, com o olho aberto).
- [ ] Revisar os preços das peças cadastradas há mais tempo (botão **Trocar preço**, com o olho aberto).
- [ ] Avaliar **atualizar também o custo** de uma peça antiga com o cálculo de hoje (filamento e energia mudam de preço). Hoje a calculadora, ao salvar com o mesmo nome e outro preço, cria uma **segunda peça** em vez de atualizar a existente.
- [x] ~~Publicar o `firestore.rules` com o campo `pagarAte` (fiado)~~: publicado em 18/12/2026.
- [x] ~~Marcar como Entreguei, falta receber o pedido com prazo para pagar a outra metade~~: feito em 18/12/2026, aparece no quadro Fiado.
