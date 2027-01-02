# Rotina diária do blog /noticias/ (ESCUDO)

Criada em 08/11/2026. Roda todo dia de manhã na nuvem do Claude Code (Sonnet), sem o PC.
Repositórios: `escudoconcursos/escudoconcursos.github.io` (site, público) e `escudoconcursos/escudo-dados` (privado: fichas, radar, fontes, fila).
Responder e escrever sempre em português do Brasil, sem travessão. Horários sempre de Brasília.

## Regras que não mudam

1. No máximo **2 posts por dia**. Dia sem fato novo e sem pauta boa = nenhum post. Nunca encher linguiça.
2. Notícia só nasce de **documento oficial** (edital, retificação, convocação, resultado) salvo em `escudo-dados/fontes/<slug>/` como .txt. Portal (PCI, Folha Dirigida, Estratégia etc.) e busca na web só servem de alerta; nunca copiar frase deles.
3. Respeitar robots.txt e bloqueio. A VUNESP devolve 403 para script: não contornar. Para VUNESP, usar o Diário Oficial de SP ou a página do concurso no Portal de Concursos de SP.
4. Só concursos do radar (`escudo-dados/radar/radar-dados.json`) ou com curso à venda (`_config/produtos.json`). Concurso descartado pelo Mateus (ver memória do projeto) não entra.
5. Todo post passa no conferidor: `python3 _config/blog_conferir.py --dados ../escudo-dados <arquivo>`. Barrado = não publica; vai para `escudo-dados/fila/` com o motivo.
6. Nunca publicar capítulo, questão ou trecho dos livros. Nunca subir ficha para o repositório público.
7. Não mexer em páginas de curso, home, texto dos guias ou scripts de outras frentes; a rotina só cria e edita arquivos em `_config/blog/`, acrescenta linhas em `_config/guias/atualizacoes.json` e roda os geradores.
   - Exceção (Mateus 27/11/2026): a rotina PODE corrigir no texto de um guia (`_config/guias/<guia>.md` e o `concurso-<slug>/index.html` correspondente) um erro que contradiz o edital ou uma retificação oficial salva em `escudo-dados/fontes/`. Mexer só no trecho errado, aplicar a mesma troca no .md e no index.html (sem rodar os geradores só para isso), nunca apagar o bloco `simulado-cta-*` ("Simulado grátis") nem outro bloco de outra frente, conferir o diff antes de commitar e citar a correção no resumo do dia.
8. **O guia é o artigo vivo do concurso** (Mateus 08/11). Cada novidade oficial entra como linha datada no bloco "Últimas atualizações" no topo do guia `/concurso-<slug>/`, a mais nova em cima; o texto antigo continua abaixo e o guia passa a mostrar "Atualizado em" e `dateModified` da novidade mais recente.
   - **Novidade de concurso que JÁ TEM CURSO NOSSO e ainda não tem edital** (Mateus 21/12/2026, depois de a FGV da PM-PR passar quase um mês sem aparecer no site): autorização do concurso, banca definida ou contratada, número de vagas, previsão de edital, salário novo ou desenho da prova em termo de referência/contrato. É NOTÍCIA GRANDE, não pequena: no mesmo dia, (1) post próprio em `_config/blog/` com `tipo: noticia`; (2) linha em `atualizacoes.json`; (3) texto do guia atualizado (banca, resposta rápida, "o que já se sabe", FAQ "Já saiu o edital?"), como exceção à regra 7; (4) na página do curso, só o parágrafo do concurso, a frase de abertura e a pergunta "Já saiu o edital?" (HTML e JSON-LD), mais a `tag` do card em `produtos.json` trocada nas páginas por substituição de texto (sem rodar hubs.py/onda1.py, que desfazem edições de outras frentes); (5) no resumo final, uma linha "INSTAGRAM:" com o fato, para a frente de posts gerar carrossel e agendar no Meta. Conta no limite de 2 posts e passa na frente de qualquer pauta.
   - **Notícia pequena** (comissão formada, retificação pequena, prazo prorrogado, local de prova divulgado, e as novidades acima de concurso SEM curso nosso): NÃO vira post. Vira só uma linha em `_config/guias/atualizacoes.json` na chave do guia: `{"data": "AAAA-MM-DD", "texto": "1 frase com o fato", "fonte": "link oficial"}`. Não conta no limite de 2 posts.
   - **Notícia grande** (edital publicado, data da prova, gabarito, resultado, convocação): vira post próprio em `_config/blog/` com `tipo: noticia` e `guia: concurso-<slug>`; a linha no guia, com link "Leia a notícia", entra sozinha.
   - Concurso sem guia ainda (só no radar): notícia pequena fica para quando o guia existir; anotar em `escudo-dados/fila/` e seguir.

## Passo a passo

1. Clonar os dois repositórios (o site com `--depth 1`; `git fetch origin main` antes de empurrar). Instalar `pip install markdown pillow fonttools brotli`.
2. Ler `_config/blog-config.json`. Se `publicar_direto` for `false`, trabalhar no ramo `blog` (rebase em `origin/main`) em vez do `main`.
3. **Varredura dos cursos pré-edital (todo dia, antes das pautas; criada em 21/12/2026).** A rotina olhava só páginas de banca e Diário Oficial, e curso pré-edital não tem nenhuma das duas: por isso a FGV da PM-PR (anunciada em 27/11, contratada em 14/12) passou batida. Agora, para cada curso de `_config/produtos.json` com `"prova": "2099-12-31"` (pré-edital), fazer uma busca na web do tipo `concurso <sigla> <cargo> banca edital` olhando o que saiu nos últimos 7 dias, e anotar o resultado de cada um numa tabela em `escudo-dados/fila/AAAA-MM-DD-rotina.md` (curso, achado, fonte oficial, o que foi feito). Portal serve de alerta; o fato só entra no site depois de confirmado na fonte oficial (agência de notícias do governo, site do órgão, Diário Oficial, termo de referência ou contrato no PNCP). Se o `curl` não alcança o site oficial (host fora da lista do ambiente), ler a página com o WebFetch e salvar em `escudo-dados/fontes/<slug>/` os pontos do documento com data e link. Achou novidade: aplicar a regra 8 (novidade de concurso com curso nosso) antes de qualquer outra pauta. Mesmo sem nenhum achado, a tabela do dia fica na fila, para o Mateus ver que a varredura rodou.
4. **Pautas do dia**: primeiro ler a pauta prévia da semana em `escudo-dados/fila/PAUTA-SEMANA-<segunda AAAA-MM-DD>.md` (combinada com o Mateus) e seguir a linha do dia; novidade oficial passa na frente. Sem pauta da semana, nesta ordem:
   - Mudanças oficiais nos concursos com curso à venda: retificação, prorrogação, locais de prova, gabarito, resultado. Ver a página do concurso na banca (Cebraspe, FCC, FGV, Cesgranrio, AOCP, IBFC, Idecan, Consulplan, IBGP) e o Diário Oficial correspondente.
   - Edital novo de concurso do radar (prefeituras: API do Querido Diário, `https://api.queridodiario.org.br/gazettes?querystring=...`).
   - Datas que vencem nos próximos 3 dias (fim de inscrição, isenção, pagamento, prova) tiradas dos guias em `_config/guias/`: vira lembrete curto.
   - **Antes do "o que estudar" genérico: pauta de busca** (seção "Pautas de busca" no fim deste arquivo). São perguntas que já aparecem no Google para o site e ainda não têm página que responda. Uma por dia, a de cima primeiro, e riscar a usada.
   - Sem fato novo: um post "o que estudar" (por banca e matéria, a partir de `escudo-dados/fichas/`) ou "rotina de estudos" (cronograma até a prova). Não repetir assunto que já tenha post em `_config/blog/`, nem copiar o guia do concurso: o post precisa trazer ângulo novo.
5. Salvar o texto do documento oficial em `escudo-dados/fontes/<slug>/<nome>.txt` (PDF: `pdftotext -layout`).
6. Escrever o post em `_config/blog/AAAA-MM-DD-<slug>.md` com o cabeçalho descrito em `blog.py` (tipo, titulo_seo até 60 caracteres, descricao até 160, h1, publicado, atualizado_em, curso_id, guia, ficha se usar, fontes com link oficial, calculado para valores que o post calcula, resumo, capa_titulo, capa_destaque, valido_ate). Padrão editorial (benchmark de 08/11 com Gran, Estratégia, Folha Dirigida, Focus e Solução):
   - PERTENCIMENTO (Mateus 08/11): texto e imagem precisam fazer o leitor se ver dentro da corporação ou do órgão daquele concurso. Usar o nome, a farda, a sigla, a cidade e o dia a dia do cargo (ex.: "a farda cinza da PM-SP", "o Soldado PM de 2ª Classe"); falar com o candidato como futuro integrante. Foto sempre da própria corporação ou órgão do post, nunca genérica de outra polícia ou estado; sem foto da corporação certa, usar a capa padrão.
   - Título SEO e H1 dizem a mesma coisa, com o nome do concurso e o fato (ex.: "PM-SP Soldado: inscrições abrem 09/11").
   - Primeiro parágrafo = a resposta (o quê, quando, quanto). Não repetir em "Resposta rápida": a tabela `resumo` (4 a 6 linhas: órgão, banca, vagas, salário, datas) já faz esse papel.
   - Seções H2 curtas, cada uma respondendo a uma pergunta. Datas e planos semanais sempre em tabela, nunca em lista.
   - Fechar com "## Perguntas frequentes" (3 perguntas em H3, resposta de 1 a 3 frases): vira FAQPage no schema.
   - Capa: `capa_titulo` até ~45 caracteres e `capa_destaque` com o trecho que fica em rosa (data, número).
   - `valido_ate` = data em que o post perde a validade (fim de inscrição, prova): depois dela a página mostra aviso de prazo encerrado.
   - Fotos (campo `fotos`, lista JSON; a 1ª vai para a capa, as outras antes do 2º, 3º... H2): só de licença livre do Wikimedia Commons (CC BY, CC BY-SA, CC0 ou domínio público), de preferência as do Governo do estado vindas do Flickr oficial. Baixar a miniatura de 1280px de `upload.wikimedia.org` com User-Agent `EscudoBlogBot/1.0 (https://escudoconcursos.com.br)` e calma entre pedidos (o Commons devolve 429), salvar em `_config/blog/fotos/` e preencher arquivo, credito, licenca, url (página do arquivo no Commons), alt e legenda (sem números, que o conferidor não cobre). Nunca foto de portal, banca, Google Imagens ou rede social; nunca político em destaque, protesto, ocorrência ou pessoa em situação constrangedora: só formatura, desfile, viatura, treinamento. Sem foto boa = post sem foto (a capa sai no padrão).
   - O blog.py gera sozinho `noticias/<slug>/story.jpg` (1080x1920) para o story do Instagram. No resumo final, listar o link de cada story.jpg e do post com `?src=insta-story`, para quem agenda no Meta Business Suite.
   - Link do documento oficial sempre em `fontes`. No máximo 2 chamadas para o curso (a caixa automática e uma no texto).
   - Sem promessa de aprovação, sem "imperdível", sem emoji, sem afirmação genérica sem fonte.
7. Revisão: reler o post contra a fonte como um revisor exigente (afirmação sem base, data errada, frase parecida com portal, português). Corrigir.
8. Conferidor (regra 5). Barrado: mover para `escudo-dados/fila/` com o motivo e seguir.
   Linhas novas de `atualizacoes.json` também passam no conferidor: `python3 _config/blog_conferir.py --dados ../escudo-dados --atualizacoes` (documento oficial salvo em `escudo-dados/fontes/concurso-<slug>/`).
9. Gerar: `python3 _config/guias.py && python3 _config/blog.py && python3 _config/aplicar.py && python3 -I -X utf8 _config/contador.py`.
10. Commit no site (só `_config/blog/`, `_config/guias/atualizacoes.json`, `noticias/`, `concurso-*/index.html`, `llms.txt`, `sitemap.xml`, `robots.txt`) e push. Commit e push no escudo-dados (fontes e fila). Quando a regra 8 de novidade de concurso com curso nosso valer, entram também `_config/guias/<guia>.md`, a página do curso (`<curso>/index.html`) e as páginas onde a `tag` do card foi trocada; conferir no diff que nada de outra frente mudou.
11. O IndexNow é avisado sozinho pelo GitHub Actions a cada push no `main`.
12. Resumo final em 3 a 5 linhas: posts publicados (link), barrados e motivo, pautas descartadas, quantos cursos pré-edital a varredura olhou e o que achou, e as linhas "INSTAGRAM:" de novidade de concurso com curso nosso.

## Fontes que abrem neste ambiente (28/12/2026)

- Páginas de concurso do Cebraspe (`www.cebraspe.org.br/concursos/<sigla>`): só com navegador. Playwright + Chromium do ambiente mostram a lista de editais com data e hora.
- IDCAP (GCM Santana): o curl não alcança; o WebFetch lê `https://idcap.selecao.net.br/informacoes/253/` e os PDFs de anexos-r2.selecao.net.br (01/01/2027).
- Diário Oficial da União do dia: `https://www.in.gov.br/leiturajornal?data=DD-MM-AAAA&secao=do3` traz o JSON `params` com todos os atos; filtrar por órgão. O texto de cada ato está em `https://www.in.gov.br/web/dou/-/<urlTitle>`. Olhar todo dia: foi assim que o edital do Banco Central foi confirmado na manhã em que saiu.

## Quando um fato muda

Retificação de algo já publicado: editar o mesmo post, mudar `atualizado_em` e acrescentar uma linha "Atualização em dd/mm/aaaa: ..." no topo. Não criar post novo para o mesmo fato. E acrescentar a linha da mudança em `_config/guias/atualizacoes.json` (se for pequena) para ela aparecer no topo do guia.

## Post de prazo não morre no prazo (20/11/2026)

Post de "inscrições até", "isenção até" ou "pagamento até" continua recebendo busca depois da data, só que com outra pergunta ("quando sai o resultado da isenção"). Em 20/11 o post da isenção da PC-PE tinha 59 impressões na posição 5 e nenhum clique, porque o título ainda falava do prazo vencido. Regra: no dia seguinte ao prazo, reescrever o MESMO post (mesmo slug) para a etapa seguinte do edital (resultado provisório, recurso, resultado final, local de prova), trocando `titulo_seo`, `descricao`, `h1`, `capa_titulo`, `capa_destaque`, o primeiro parágrafo, a tabela `resumo` e `valido_ate` (nova data), com a linha "Atualização em dd/mm/aaaa" no topo. Conta como post do dia. Modelo: `_config/blog/2026-11-10-pcpe-agente-isencao-ate-12-11.md`.

## Pautas de busca (Search Console de 20/11/2026)

Consultas que já trazem impressão ao site e ainda não têm resposta própria. Sempre com a fonte oficial, como qualquer post.

1. IBGE Recenseador: o que cai em Conhecimentos Técnicos a partir da apostila oficial do 12º Censo Agro (30 das 60 questões; inscrições até 25/11). Busca: "conteúdo do documento estudo dos conhecimentos técnicos 12º censo agropecuário".
2. Policial Penal PE: resultado da isenção (aplicar a regra acima ao post de 20/11 em 23/11).
3. Banestes: o que faz o Técnico Bancário do Banestes (atribuições do edital, jornada de 30 horas, salário). Busca: "o que faz um técnico bancário do banestes".
4. PM-SP Soldado: como é a prova (60 questões, redação, nota mínima de 30) e onde achar provas anteriores da VUNESP no site oficial. Busca: "prova soldado pm sp 2026 pdf". Nunca hospedar PDF de prova da banca; só apontar o link oficial.
5. CBM-PE Soldado: como é a prova do AOCP e onde estão as provas anteriores oficiais. Buscas: "prova cbmpe pdf", "apostila cbmpe pdf", "concurso bombeiros pe".
6. PM-PE Soldado: datas que faltam até a prova de 21/02/2027 (o guia está na posição 24 para "concurso pm pe", com 133 impressões; um post novo e atual com link para o guia ajuda).
7. Aparecida de Goiânia: o que faz o Agente Educativo (busca "agente educativo", 44 impressões na posição 5).

## Prioridade de vendas: fim de inscrição (23/11/2026, pedido do Mateus)
O curso vende quando a inscrição está para fechar e para quase a zero depois. Nos concursos abaixo, nos últimos 10 dias de inscrição, há um post por concurso a cada 3 ou 4 dias, na frente do "o que estudar" genérico (fato oficial novo continua na frente de tudo): lembrete do prazo, o que estudar com o tempo que falta e o link do curso com src=blog. Ângulo novo a cada post, sem repetir o guia.
- TJSP Escrevente: inscrições até 10/12/2026 (posts em 30/11, 04/12 e 08/12).
- PC-PE Agente e Escrivão: inscrições até 16/12/2026 (posts em 06/12, 10/12 e 14/12).
- DPE-AM Assistente: inscrições de 30/11/2026 a 04/01/2027 (post na abertura, 30/11, e nos últimos 10 dias: 26/12, 30/12 e 02/01).
A faixa "Inscrições terminando" da home (vitrine.py, DESTAQUE_PRAZOS) já mostra esses cursos; os stories das 20h já priorizam guia com inscrição perto do fim.

## Calendário "quando sai" (28/11/2026, pedido do Mateus)
Na análise de 28/11, os posts que mais trouxeram cliques do Google foram os de "resultado da isenção" (PC-PE: 2.114 impressões e 29 cliques em 7 dias; Policial Penal PE: 1.340 e 23). A busca é "quando sai o resultado", "local de prova", "gabarito". Regra: 2 ou 3 dias antes de cada etapa abaixo, publicar um post "<Concurso>: <etapa> sai em dd/mm, veja como consultar" (tipo noticia, guia do concurso, `valido_ate` = dia da etapa) e, no dia da etapa ou no seguinte, reescrever o MESMO post com o resultado (regra "Post de prazo não morre no prazo"). Data sempre conferida no edital ou retificação salvos em `escudo-dados/fontes/`; se o edital não trouxer a data, o post não sai. Entra na frente do "o que estudar" genérico e respeita o limite de 2 posts por dia. Riscar a linha usada.
- 30/11: PM-SC Soldado, locais de prova em 02/12.
- ~~03/12: GM Campinas, resultado da isenção~~ (feito 03/12: resultado em 16/12; reescrever o post em 16 ou 17/12 com o resultado).
- ~~05/12: DPE-AM Assistente, resultado da isenção em 10/12~~ (comunicado FCC de 08/12 passou para 11/12, recurso 14 e 15/12, após recursos 18/12; post `dpeam-assistente-resultado-isencao-11-12` de 10/12: reescrever em 11 ou 12/12 com o resultado e em 18/12 com o final).
- ~~09/12: DPE-PB Técnico, convocação com os locais de prova em 11/12~~ (Retificação nº 04/2026 de 27/11 reabriu as inscrições até 04/01/2027 e passou a convocação para 18/02/2027; post de 11/11 reescrito em 09/12).
- 16/02: DPE-PB Técnico, edital de convocação e Cartão Informativo em 18/02/2027.
- ~~11/12: SEMUSA Porto Velho, prova e gabarito preliminar em 13/12~~ (feito 11/12).
- ~~12/12: PM-SC Soldado, gabarito preliminar em 14/12; Curitiba Agente Administrativo, gabarito preliminar em 14/12~~ (feito 12/12: reescrever os dois posts em 14/12 com o gabarito).
- 17/12: Unificado MA, isenção de 14 a 16/12 e resultado em 18/01/2027.
- 19/12: UFBA Assistente, gabarito preliminar e caderno de questões em 21/12.
- ~~28/12: PM-AL Soldado, locais de prova em 30/12~~ (feito 30/12: o Edital nº 19, de 29/12, abre a consulta só em 08/01/2027; reescrever pmal-soldado-locais-de-prova-08-01 em 08 ou 09/01).
- ~~02/01: CFO PMMG, locais de prova em 04/01/2027~~ (feito 02/01: atualizar cfo-pmmg-locais-de-prova-04-01 em 09/01 e reescrever em 11/01 com o gabarito preliminar; o site do CRS não abre neste ambiente, nem por WebFetch).
- 04/01: GCM Santana/AP, locais de prova em 06/01/2027 (reescrever gcm-santana-o-que-estudar-16-dias-prova-17-01 em 06 ou 07/01, confirmado no cronograma de 29/12).
- 04/01: Banestes Técnico Bancário, convocação com os locais em 06/01/2027 (corrigido em 12/12: o guia já trazia 06/01/2027, não 17/12).
- 20/01: GCM Angra dos Reis, locais de prova em 22/01/2027 (Retificação nº 02, de 22/12/2026).
- 08/01: PM-AL Soldado, consulta aos locais aberta (reescrever pmal-soldado-locais-de-prova-08-01); padrão da discursiva em 19/01 e gabarito em 27/01/2027.
- 16/01: GCM Salvador e GCM Santana, gabarito preliminar em 18/01/2027; GM Marabá, cartão com o local de prova em 18/01/2027 (post gm-maraba-inscricoes-terminam-28-12 já reescrito em 31/12: atualizar em 18 ou 19/01).
- 05/01: GM Marabá, resultado preliminar das inscrições homologadas em 06/01/2027 e definitivo em 13/01 (só linha no guia).
- 03/02: DPE-AM Assistente, edital de convocação com os locais de prova em 05/02/2027.
- 23/01: GM Marabá, gabarito preliminar em 25/01/2027 (GM São Gonçalo está com o cronograma suspenso).
- 30/01: GCM Angra, gabarito preliminar em 01/02/2027 (a Retificação nº 01, de 01/12/2026, adiou a prova de 24/01 para 31/01/2027; reescrever gcm-angra-inscricoes-terminam-21-12).
- 05/01: Banco Central Técnico, isenção até as 18h de 06/01/2027 (reescrever banco-central-tecnico-edital-publicado-50-vagas ou post novo); inscrições até 04/02/2027 (posts nos últimos 10 dias, prioridade de vendas).
- 05/01: IFG Assistente, deferimento das inscrições em 06/01/2027 (reescrever ifg-assistente-inscricoes-terminam-23-12 em 06 ou 07/01).
- 05/01: Policial Penal PE, conferência e reenvio da foto em 05 e 06/01/2027 e boleto até 06/01 (reescrever policial-penal-pe-isencao-ate-22-11).
- 22/01: Aprendiz-Marinheiro (EAM), isenção de 25 a 29/01/2027 e abertura das inscrições em 25/01; resultado da isenção em 03/02.
- 24/01: Policial Penal PE, relação provisória dos inscritos em 26/01/2027 e final em 19/02.
- 20/01: IFG Assistente, edital de horário e local da prova em 22/01/2027.
- 13/02: IFG Assistente, prova em 14/02 e gabarito preliminar em 15/02/2027.
- 15/03: GCM Parnaíba, Cartão de Confirmação com o local de prova em 17/03/2027.
- ~~27/12: PC-AC, resultado preliminar da isenção reaberta em 29/12/2026~~ (feito 27/12: reescrever pcac-inscricoes-abrem-11-11 em 29 ou 30/12 com o resultado e em 13/01 com o definitivo).
- 05/01: CFO PMERJ, resultado preliminar da isenção em 05/01/2027 e definitivo em 12/01 (cfo-pmerj-isencao-ate-29-12 já reescrito em 31/12 para o prazo de inscrição; atualizar com o resultado em 05 ou 06/01 e lembrar o fim das inscrições em 10/01).
- 01/02: ANPD Especialista, resultado provisório da isenção de 03 a 05/02/2027 e final em 17/02 (reescrever anpd-especialista-inscricoes-abrem-28-12); inscrições até 25/01/2027 (post nos últimos 10 dias).
- 10/02: CFO PMERJ, cartão com os locais de prova a partir de 12/02/2027.
- 17/02: PC-AC, locais de prova em 19/02/2027 (prova adiada para 28/02/2027 pelo Edital nº 002 SEAD/PCAC).
- 23/02: Aprendiz-Marinheiro (EAM), inscrições até 08/03/2027 pela retificação do DOU de 29/12/2026 (posts nos últimos 10 dias, prioridade de vendas; reescrever eam-aprendiz-marinheiro-inscricoes-ate-08-03).
- 26/02: PC-AC, gabarito preliminar em 01/03/2027.
- 31/03: ANPD Especialista, edital com a consulta aos locais de prova em 02/04/2027.
- 02/04: Banco Central Técnico, locais de prova a partir de 05/04/2027.
A cada nova etapa achada num edital ou retificação, acrescentar a linha aqui na ordem da data.
