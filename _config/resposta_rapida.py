"""Resposta rápida no topo das páginas dos cursos que mais vendem e FAQPage em todas as páginas.

Rodar depois de editar uma página de produto ou o dicionário RAPIDAS abaixo:
    python -I -X utf8 _config/resposta_rapida.py

Idempotente. Faz duas coisas:
1. Nas páginas listadas em RAPIDAS, põe logo depois do hero um bloco com 3 perguntas e respostas curtas
   (quando é a prova, vagas e salário, como é a prova), entre <!-- resposta-rapida:inicio --> e :fim -->.
2. Em toda página que tem <div class="faq">, grava o FAQPage em JSON-LD (as perguntas do bloco rápido
   mais as do FAQ de baixo), entre <!-- faq-ld:inicio --> e :fim --> antes de </head>.
Por quê: buscadores de IA (ChatGPT já traz cerca de 21% das vendas rastreadas) citam pergunta e resposta curtas.
Os fatos vêm do edital e das fichas em 02-livros; ao mudar data, vagas ou corte, edite aqui e rode de novo.
"""
import html
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

RAPIDAS = {
    "gm-sao-goncalo-2026": {
        "nome": "GM São Gonçalo Guarda Municipal",
        "quando": "A prova objetiva do concurso da Guarda Municipal de São Gonçalo/RJ estava marcada para 24/01/2027, mas o cronograma foi suspenso pela Justiça e ainda não há data nova. A aplicação será do Instituto SELECON (Edital nº 001/PMSG/2026), em São Gonçalo, Niterói ou Rio de Janeiro, conforme a escolha feita na inscrição.",
        "vagas": "São 100 vagas imediatas (95 de ampla concorrência e 5 para pessoas com deficiência) e 500 de cadastro de reserva para Guarda Municipal Nível II, com vencimento de R$ 3.172,96, ensino médio e CNH AB, cobrada só na posse.",
        "prova": "São 80 questões de múltipla escolha com quatro alternativas, de A a D, somando 100 pontos: 15 de Português, 20 de Noções de Direito, 15 de Legislação Extravagante, 10 de Informática e 20 de Conhecimentos Específicos, que valem 2 pontos cada (40% da nota). É preciso fazer 50 pontos e não zerar nenhuma disciplina.",
        "curso": "131 capítulos, 650 questões comentadas e 2 simulados de 80 questões",
    },
    "soldado-pmsc-2026": {
        "nome": "PM/SC Soldado",
        "quando": "A prova objetiva e a redação do concurso de Soldado da PM de Santa Catarina são em 13/12/2026, no mesmo dia, aplicadas pelo Instituto AOCP (Edital nº 002/CCP/2026).",
        "vagas": "São 500 vagas para Soldado, todas de ampla concorrência, com remuneração de R$ 8.505,00 mais R$ 550,00 de auxílio-alimentação. Exige nível superior em qualquer área.",
        "prova": "A objetiva tem 60 questões de múltipla escolha com cinco alternativas, de A a E: 26 de Direito, 21 de Legislação e 13 de Conhecimentos Comuns (Português e Informática). É preciso fazer 30 pontos e não zerar nenhuma das três áreas. A redação vale 20 pontos, exige no mínimo 10 e o tema sai de Ordem Pública.",
        "curso": "165 capítulos, 790 questões comentadas, redação e 2 simulados",
    },
    "recenseador-ibge-2026": {
        "nome": "IBGE Recenseador",
        "quando": "A prova objetiva do processo seletivo de Recenseador do IBGE para o 12º Censo Agropecuário é em 31/01/2027, das 13h às 17h, aplicada pela Fundação Cesgranrio (Edital nº 03/2026). As inscrições foram até 25/11/2026 (já encerradas).",
        "vagas": "São 27.279 vagas temporárias, com exigência de ensino fundamental completo, parcela fixa de R$ 1.741,00 e parcela variável por produção de até R$ 2.629,00, além de auxílio-alimentação de R$ 1.192,00.",
        "prova": "São 60 questões de múltipla escolha com cinco alternativas, de A a E: 15 de Português, 15 de Matemática e 30 de Conhecimentos Técnicos, tirados da apostila oficial do Censo Agro. É preciso fazer 18 pontos e acertar pelo menos 1 questão em cada disciplina.",
        "curso": "75 capítulos, 370 questões comentadas e 2 simulados de 60 questões",
    },
    "pmesp-soldado-2026": {
        "nome": "PM/SP Soldado",
        "quando": "A prova objetiva e a redação do concurso de Aluno-Soldado da PM de São Paulo estão previstas para 28/02/2027, à tarde, aplicadas pela Fundação VUNESP (Edital nº DP-4/321/26). As inscrições foram prorrogadas até 07/01/2027.",
        "vagas": "São 2.000 cargos de Aluno-Soldado PM, com remuneração básica inicial de R$ 5.482,51, ensino médio e idade de 17 a 30 anos.",
        "prova": "A objetiva tem 60 questões de múltipla escolha com cinco alternativas, de A a E: 20 de Português, 15 de Matemática, 15 de Conhecimentos Gerais, 5 de Informática e 5 de Administração Pública. É preciso fazer 30 pontos, sem nota mínima por disciplina, e há redação no mesmo dia.",
        "curso": "75 capítulos, 345 questões comentadas e 2 simulados de 60 questões",
    },
    "escrevente-tjsp-2026": {
        "nome": "TJSP Escrevente Técnico Judiciário",
        "quando": "A prova objetiva e a redação do concurso de Escrevente Técnico Judiciário do TJSP são em 14/03/2027, à tarde, aplicadas pela Vunesp (Edital nº 02/2026).",
        "vagas": "É cadastro de reserva, da 2ª à 10ª RAJ, com remuneração de R$ 6.782,54 e exigência de ensino médio.",
        "prova": "A objetiva tem 70 questões de múltipla escolha com cinco alternativas, de A a E, mais redação de 0 a 40 pontos. É preciso acertar pelo menos 8 das 16 questões de Português e 15 das 30 de Direito, e a nota final mínima é 5 (35 acertos).",
        "curso": "87 capítulos, 430 questões comentadas e 2 simulados com redação",
    },
    "oficial-justica-tjsp-2026": {
        "nome": "TJSP Oficial de Justiça",
        "quando": "A prova objetiva e as discursivas do concurso de Oficial de Justiça do TJSP são em 14/03/2027, à tarde, aplicadas pela Vunesp (Edital de Abertura nº 01/2026).",
        "vagas": "São 132 vagas imediatas (Osasco, Guarulhos, Mogi das Cruzes e Itapecerica da Serra com 25 cada, Campinas com 18, São Bernardo do Campo com 8 e Santo André com 6), mais cadastro de reserva na Capital e nas demais circunscrições. A remuneração é de R$ 10.276,04 e a exigência é nível superior em qualquer área.",
        "prova": "A objetiva tem 70 questões de múltipla escolha com cinco alternativas, de A a E, mais 2 questões discursivas que valem de 0 a 40 pontos. É preciso acertar pelo menos 8 das 15 questões de Português e 20 das 40 de Direito, somar 35 acertos e tirar 24 na discursiva.",
        "curso": "131 capítulos, 635 questões comentadas, discursiva com 8 modelos e 2 simulados",
    },
    "tecnico-bancario-banestes-2026": {
        "nome": "Banestes Técnico Bancário",
        "quando": "A prova objetiva do concurso do Banestes para Técnico Bancário é em 24/01/2027, no domingo de manhã, aplicada pela FCC (Edital nº 01/2026). As inscrições foram até 23/11/2026 (já encerradas).",
        "vagas": "São 866 postos de cadastro de reserva, com remuneração de R$ 4.552,43 por 30 horas semanais e exigência de ensino médio.",
        "prova": "São 70 questões de múltipla escolha com cinco alternativas, de A a E: 30 de Conhecimentos Gerais (peso 1) e 40 de Específicos (peso 2). A nota final é (Gerais + 2 x Específicos) dividido por 3, e a média mínima é 6,00, sem nota mínima por disciplina.",
        "curso": "139 capítulos, 690 questões comentadas e 2 simulados",
    },
    "ses-df-especialista-saude-2027": {
        "nome": "SES/DF Especialista em Saúde",
        "quando": "A prova objetiva e a discursiva do concurso de Especialista em Saúde da SES/DF estão previstas para 02/05/2027, à tarde, horário de Brasília, em 4 horas e 30 minutos, aplicadas pelo Cebraspe (Edital nº 1 SES/DF, de 15/12/2026). As inscrições vão de 17/02 a 09/03/2027.",
        "vagas": "São 322 vagas imediatas e 2.057 de cadastro reserva, em 25 especialidades de nível superior, com remuneração de R$ 4.191,37 para 20 horas semanais. A taxa de inscrição é de R$ 108,00.",
        "prova": "A P1, de conhecimentos gerais, tem 50 itens certo ou errado, iguais para todas as especialidades, e exige 10,00 pontos; cada item certo vale mais 1 e cada item errado vale menos 1. A P2, de conhecimentos específicos, tem 70 itens e é por especialidade. A discursiva (P3) é um texto de até 30 linhas, de 30 pontos, sobre tema comum. O curso em PDF da ESCUDO cobre a P1 e a P3, com 101 capítulos, 940 itens comentados e 2 simulados, e tem 7 dias de garantia pela Hotmart.",
        "curso": "101 capítulos, 940 itens comentados e 2 simulados",
    },
    "trt23-tecnico-administrativo-2027": {
        "nome": "TRT-23 Técnico Judiciário, Área Administrativa",
        "quando": "As provas objetivas e a Redação do concurso de Técnico Judiciário, Área Administrativa, do TRT da 23ª Região (Mato Grosso) estão previstas para 16/05/2027, pela manhã, em Cuiabá, com duração total de 4 horas e 30 minutos, aplicadas pela FCC (Edital 01/2026, publicado em 16/12/2026). As inscrições vão de 11/01 a 12/02/2027.",
        "vagas": "O edital forma cadastro reserva, sem vagas imediatas informadas para o cargo, e exige nível superior completo em qualquer área. A remuneração inicial é de R$ 9.776,71, mais auxílio-alimentação, e a taxa de inscrição é de R$ 100,00.",
        "prova": "São 20 questões de Conhecimentos Básicos (peso 1), 40 de Conhecimentos Específicos (peso 3), todas de 5 alternativas, de A a E, sem desconto por erro, e uma Redação de 20 a 30 linhas. A nota das objetivas é a média ponderada, com mínimo de 6,00. O curso em PDF da ESCUDO cobre as 12 disciplinas e a Redação, com 211 capítulos e 1.040 questões comentadas, e tem 7 dias de garantia pela Hotmart.",
        "curso": "211 capítulos e 1.040 questões comentadas",
    },
    "eam-aprendiz-marinheiro-2027": {
        "nome": "EAM 2027 Aprendiz-Marinheiro",
        "quando": "A prova escrita objetiva do CPAEAM/2027, da Marinha do Brasil, está marcada para 25/04/2027, com início às 10h30 (horário de Brasília) e duração de 4 horas, segundo o cronograma do edital de 17/12/2026. As inscrições vão de 25/01 a 08/03/2027, pela internet, com taxa de R$ 56,00.",
        "vagas": "O edital oferece 1.000 vagas (840 para homens e 160 para mulheres) nas Escolas de Aprendizes-Marinheiros de Fortaleza, Vila Velha, Florianópolis e Olinda. Exige ensino médio concluído ou em conclusão e idade de 18 anos completos a menos de 22 em 30/06/2028. O Aprendiz-Marinheiro recebe bolsa-auxílio de R$ 1.424,26 durante o curso de formação.",
        "prova": "São 50 questões de 2 pontos, em 4 horas: 15 de Língua Portuguesa, 15 de Matemática, 15 de Ciências (Física e Química) e 5 de Inglês. Fica eliminado quem tirar menos de 40 de 100 pontos ou zero em qualquer disciplina. O curso em PDF da ESCUDO cobre as 5 disciplinas, com 93 capítulos e 543 questões comentadas, e tem 7 dias de garantia pela Hotmart.",
        "curso": "93 capítulos e 543 questões comentadas",
    },
    "seducam-apoio-escolar-2027": {
        "nome": "SEDUC-AM 2027 Apoio ao Escolar",
        "quando": "A prova objetiva e a redação do concurso da SEDUC-AM estão previstas para 21/03/2027, das 8h às 12h, horário de Manaus, aplicadas pela Cesgranrio (Edital nº 01/2026, de 28/12/2026). As inscrições vão até 25/01/2027.",
        "vagas": "São 1.157 vagas para Professor de Educação Especial, Profissional de Apoio ao Escolar (20 horas), com remuneração inicial de R$ 2.932,18.",
        "prova": "São 50 questões de A a E e 80 pontos: gerais (20), pedagógicos (20) e específicos (40). A redação exige 50 de 100. O curso em PDF da ESCUDO cobre a prova completa do cargo: 176 capítulos, 865 questões comentadas e 2 simulados, com 7 dias de garantia pela Hotmart.",
        "curso": "176 capítulos, 865 questões comentadas e 2 simulados (prova completa)",
    },
    "seducam-assistente-tecnico-2027": {
        "nome": "SEDUC-AM 2027 Assistente Técnico",
        "quando": "A prova objetiva do concurso da SEDUC-AM para Assistente Técnico está prevista para 21/03/2027, das 13h às 16h30, horário de Manaus, aplicada pela Cesgranrio (Edital nº 01/2026, de 28/12/2026). As inscrições vão até 25/01/2027.",
        "vagas": "São 482 vagas de Assistente Técnico (nível médio, 30 horas), com remuneração inicial de R$ 2.512,38.",
        "prova": "São 40 questões de A a E e 60 pontos: gerais (20) e específicos (40), com mínimo de 30 e sem zerar bloco. O curso em PDF da ESCUDO cobre a prova completa do cargo: 121 capítulos, 680 questões comentadas e 2 simulados, com 7 dias de garantia pela Hotmart.",
        "curso": "121 capítulos, 680 questões comentadas e 2 simulados (prova completa)",
    },
    "seducam-professor-matematica-2027": {
        "nome": "SEDUC-AM 2027 Professor de Matemática",
        "quando": "A prova objetiva e a redação do concurso da SEDUC-AM estão previstas para 21/03/2027, das 8h às 12h, horário de Manaus, aplicadas pela Cesgranrio (Edital nº 01/2026, de 28/12/2026). As inscrições vão até 25/01/2027.",
        "vagas": "São 592 vagas de Professor de Matemática no Ensino Regular: 566 de 20 horas (R$ 2.932,18) e 26 de 40 horas (R$ 5.864,31).",
        "prova": "São 50 questões de A a E e 80 pontos: gerais (20), pedagógicos (20) e específicos (40). A redação exige 50 de 100. O curso em PDF da ESCUDO cobre a prova completa do Ensino Regular: 184 capítulos, 905 questões comentadas e 2 simulados, com 7 dias de garantia pela Hotmart.",
        "curso": "184 capítulos, 905 questões comentadas e 2 simulados (prova completa)",
    },
    "seducam-professor-portugues-2027": {
        "nome": "SEDUC-AM 2027 Professor de Língua Portuguesa",
        "quando": "A prova objetiva e a redação do concurso da SEDUC-AM estão previstas para 21/03/2027, das 8h às 12h, horário de Manaus, aplicadas pela Cesgranrio (Edital nº 01/2026, de 28/12/2026). As inscrições vão até 25/01/2027.",
        "vagas": "São 468 vagas de Professor de Língua Portuguesa no Ensino Regular: 436 de 20 horas (R$ 2.932,18) e 32 de 40 horas (R$ 5.864,31).",
        "prova": "São 50 questões de A a E e 80 pontos: gerais (20), pedagógicos (20) e específicos (40). A redação exige 50 de 100. O curso em PDF da ESCUDO cobre a prova completa do Ensino Regular: 207 capítulos, 1.020 questões comentadas e 2 simulados, com 7 dias de garantia pela Hotmart.",
        "curso": "207 capítulos, 1.020 questões comentadas e 2 simulados (prova completa)",
    },
    "seducam-professor-anos-iniciais-2027": {
        "nome": "SEDUC-AM 2027 Professor dos Anos Iniciais",
        "quando": "A prova objetiva e a redação do concurso da SEDUC-AM estão previstas para 21/03/2027, das 8h às 12h, horário de Manaus, aplicadas pela Cesgranrio (Edital nº 01/2026, de 28/12/2026). As inscrições vão até 25/01/2027.",
        "vagas": "São 360 vagas de Professor dos anos iniciais (Ciclo) no Ensino Regular, de 20 horas: 150 em Manaus e 210 no interior, com remuneração inicial de R$ 2.932,18.",
        "prova": "São 50 questões de A a E e 80 pontos: gerais (20), pedagógicos (20) e específicos (40). A redação exige 50 de 100. O curso em PDF da ESCUDO cobre a prova completa do Ensino Regular: 242 capítulos, 1.295 questões comentadas e 2 simulados, com 7 dias de garantia pela Hotmart.",
        "curso": "242 capítulos, 1.295 questões comentadas e 2 simulados (prova completa)",
    },
    "der-mg-fiscal-assistente-2027": {
        "nome": "DER-MG 2027 Fiscal Assistente",
        "quando": "A prova objetiva e a redação do concurso de Fiscal Assistente de Transportes e Obras Rodoviários do DER-MG estão previstas para 02/05/2027, às 13h30, aplicadas pelo IBGP (Edital DER-MG nº 01/2026, de 30/12/2026). As inscrições vão de 01 a 30/03/2027.",
        "vagas": "São 40 vagas, em 8 grupos de municípios, para nível médio com CNH categoria B. O vencimento é de R$ 1.337,10, com complemento até o salário mínimo e ajuda de custo.",
        "prova": "São 60 questões de A a E e 100 pontos: Língua Portuguesa (20), Raciocínio Lógico (15), Informática (15) e Gestão Pública e Noções de Direito (10), além da redação. O curso em PDF da ESCUDO cobre a prova completa: 107 capítulos, 515 questões comentadas e 2 simulados, com 7 dias de garantia pela Hotmart.",
        "curso": "107 capítulos, 515 questões comentadas e 2 simulados (prova completa)",
    },
    "unificado-mg-tecnico-ambiental-2027": {
        "nome": "Unificado MG 2027 Técnico Ambiental",
        "quando": "A prova objetiva e a redação de Técnico Ambiental do Concurso Unificado de Minas Gerais estão previstas para 16/05/2027, às 13h30, aplicadas pelo IBGP (Edital nº 01/2026, de 31/12/2026). As inscrições vão de 01 a 30/03/2027.",
        "vagas": "São 86 vagas de Técnico Ambiental (IEF 61, Semad 18, Igam 4 e Feam 3), de nível médio. O vencimento é de R$ 1.602,84, mais ajuda de custo e gratificação.",
        "prova": "São 60 questões de A a E e 100 pontos: Língua Portuguesa (10), Raciocínio Lógico (5), Informática (5), Gestão Pública e Noções de Direito (20) e Conhecimentos Específicos (20), além da redação. O curso em PDF da ESCUDO cobre a prova completa: 177 capítulos, 865 questões comentadas e 2 simulados, com 7 dias de garantia pela Hotmart.",
        "curso": "177 capítulos, 865 questões comentadas e 2 simulados (prova completa)",
    },
    "seducam-pedagogo-2027": {
        "nome": "SEDUC-AM 2027 Pedagogo",
        "quando": "A prova objetiva e a redação do concurso da SEDUC-AM estão previstas para 21/03/2027, das 8h às 12h, horário de Manaus, aplicadas pela Cesgranrio (Edital nº 01/2026, de 28/12/2026). As inscrições vão até 25/01/2027.",
        "vagas": "São 396 vagas de Pedagogo: 366 de 20 horas, com remuneração inicial de R$ 2.932,18, e 30 de 40 horas, com R$ 5.864,31.",
        "prova": "São 50 questões de A a E e 80 pontos: gerais (20) e específicos (60). A redação exige 50 de 100. O curso em PDF da ESCUDO cobre a prova completa do cargo: 169 capítulos, 930 questões comentadas e 2 simulados, com 7 dias de garantia pela Hotmart.",
        "curso": "169 capítulos, 930 questões comentadas e 2 simulados (prova completa)",
    },
    "seducam-professor-gerais-2027": {
        "nome": "SEDUC-AM 2027 Professor (Conhecimentos Gerais e Redação)",
        "quando": "A prova objetiva e a redação do concurso de Professor da SEDUC-AM estão previstas para 21/03/2027, das 8h às 12h, horário de Manaus, aplicadas pela Cesgranrio (Edital nº 01/2026, de 28/12/2026). As inscrições vão até 25/01/2027.",
        "vagas": "O Edital nº 01/2026 tem 5.274 vagas de Professor, com remuneração inicial de R$ 2.932,18 (20 horas) ou R$ 5.864,31 (40 horas).",
        "prova": "São 50 questões de A a E e 80 pontos; a parte comum responde por 30 questões e 40 pontos. A redação exige 50 de 100. O curso em PDF da ESCUDO cobre só a parte comum e a redação, sem os específicos da disciplina: 153 capítulos, 750 questões comentadas e 2 simulados, com 7 dias de garantia pela Hotmart.",
        "curso": "153 capítulos, 750 questões comentadas e 2 simulados (só a parte comum)",
    },
    "simpiaui-professor-2027": {
        "nome": "SimPIAUÍ 2027 Professor (Educação Infantil, Anos Iniciais e EJA)",
        "quando": "A prova do SimPIAUÍ 2027 para Professor da Educação Infantil, Anos Iniciais e EJA está prevista para 25/04/2027, das 13h às 17h, pela COPESE/UFPI. As inscrições vão das 14h de 06/01 às 23h59 de 30/01/2027, e a isenção, de 06 a 15/01/2027.",
        "vagas": "Nos editais publicados até 23/12/2026 (26 editais legíveis, faltando quatro municípios), são 395 vagas imediatas e 423 de cadastro de reserva, em 19 municípios. Cada prefeitura tem edital, vagas, lista e nomeação próprios.",
        "prova": "São 50 questões e 100 pontos: Língua Portuguesa (10, mínimo de 5 pontos), Legislação Educacional (10 questões de 2 pontos, mínimo de 10) e Conhecimentos Específicos (30 questões, 70 pontos, mínimo de 35), com 60 pontos no total. O curso em PDF da ESCUDO tem 51 capítulos, 400 questões reais comentadas e 2 simulados, com 7 dias de garantia pela Hotmart.",
        "curso": "51 capítulos, 400 questões reais comentadas e 2 simulados",
    },
    "anpd-especialista-direito-2027": {
        "nome": "ANPD Especialista, Direito",
        "quando": "As provas objetivas e a discursiva do concurso da ANPD para Especialista em Regulação de Proteção de Dados estão previstas para 18/04/2027, à tarde, com 5 horas, nas 27 capitais, pelo Cebraspe (Edital nº 1/2026, de 18/12/2026). As inscrições vão de 28/12/2026 a 25/01/2027.",
        "vagas": "São 25 vagas para a formação Direito, com exigência de graduação em Direito, e remuneração de R$ 17.726,42. A taxa de inscrição é de R$ 160,00, com pagamento até 19/02/2027.",
        "prova": "A P1, de conhecimentos gerais, tem 50 itens certo ou errado (mínimo de 10 pontos) e a P2, de específicos, 70 (mínimo de 21), com 36 no conjunto. A discursiva, com redação e questão, vale 40 pontos (mínimo de 20). O curso em PDF da ESCUDO tem 129 capítulos, 1.250 itens comentados e 2 simulados, com 7 dias de garantia pela Hotmart.",
        "curso": "129 capítulos, 1.250 itens comentados e 2 simulados",
    },
    "anpd-especialista-qualquer-formacao-2027": {
        "nome": "ANPD Especialista, Qualquer Formação",
        "quando": "As provas objetivas e a discursiva do concurso da ANPD para Especialista em Regulação de Proteção de Dados estão previstas para 18/04/2027, à tarde, com 5 horas, nas 27 capitais, pelo Cebraspe (Edital nº 1/2026, de 18/12/2026). As inscrições vão de 28/12/2026 a 25/01/2027.",
        "vagas": "São 10 vagas para a formação Qualquer Área de Formação, com exigência de curso superior em qualquer área, e remuneração de R$ 17.726,42. A taxa de inscrição é de R$ 160,00, com pagamento até 19/02/2027.",
        "prova": "A P1, de conhecimentos gerais, tem 50 itens certo ou errado (mínimo de 10 pontos) e a P2, de específicos, 70 (mínimo de 21), com 36 no conjunto. A discursiva, com redação e questão, vale 40 pontos (mínimo de 20). O curso em PDF da ESCUDO tem 138 capítulos, 1.340 itens comentados e 2 simulados, com 7 dias de garantia pela Hotmart.",
        "curso": "138 capítulos, 1.340 itens comentados e 2 simulados",
    },
    "seecdf-planejamento-urbano-gerais-2027": {
        "nome": "SEEC-DF Planejamento Urbano e Infraestrutura",
        "quando": "A prova objetiva e a discursiva do concurso da SEEC-DF, carreira Planejamento Urbano e Infraestrutura, estão previstas para 25/04/2027, em Brasília (Analista-Técnico de manhã e Analista-Especialista à tarde), aplicadas pelo Instituto Consulpam (Edital nº 001/2026-SEEC, de 21/12/2026). As inscrições vão de 14/01 a 05/02/2027.",
        "vagas": "São 217 vagas imediatas e 506 de cadastro reserva, nos cargos de Analista-Técnico (R$ 7.122,26, taxa de R$ 100,00) e Analista-Especialista (R$ 11.433,75, taxa de R$ 130,00), os dois com exigência de curso superior.",
        "prova": "São 80 questões de 4 alternativas (A a D), de 1 ponto cada: 30 de Conhecimentos Gerais, com mínimo de 15, e 50 de Conhecimentos Específicos, com mínimo de 25. O curso em PDF da ESCUDO cobre os Conhecimentos Gerais, com 62 capítulos, 610 questões comentadas e 2 simulados, e tem 7 dias de garantia pela Hotmart. Os específicos e a discursiva ficam fora.",
        "curso": "62 capítulos, 610 questões comentadas e 2 simulados",
    },
    "pgeba-analista-juridico-2027": {
        "nome": "PGE-BA Analista de Procuradoria, Apoio Jurídico",
        "quando": "A prova objetiva (de manhã) e a Discursiva (à tarde) do concurso de Analista de Procuradoria, Apoio Jurídico, da Procuradoria Geral do Estado da Bahia estão previstas para 25/04/2027, em Salvador, aplicadas pela FCC (Edital SAEB nº 06/2026, publicado no Diário Oficial do Estado em 19/12/2026). As inscrições vão de 11/01 a 19/02/2027.",
        "vagas": "São 33 vagas (21 de ampla concorrência, 2 para pessoas com deficiência e 10 para negros), para bacharéis em Direito. A remuneração inicial informada no edital é de R$ 5.534,14, e a taxa de inscrição é de R$ 190,00.",
        "prova": "São 40 questões de Conhecimentos Gerais e 60 de Conhecimentos Específicos, todas de 5 alternativas, de A a E, valendo 1 ponto cada, sem desconto por erro, com mínimo de 70 pontos no total da objetiva. A Discursiva é uma Redação de 20 a 30 linhas, de 0 a 100, também com mínimo de 70. O curso em PDF da ESCUDO cobre o programa e a Redação, com 240 capítulos e 1.180 questões comentadas, e tem 7 dias de garantia pela Hotmart.",
        "curso": "240 capítulos e 1.180 questões comentadas",
    },
    "pgeba-analista-administrativo-2027": {
        "nome": "PGE-BA Analista de Procuradoria, Apoio Administrativo",
        "quando": "A prova objetiva (de manhã) e a Discursiva (à tarde) do concurso de Analista de Procuradoria, Apoio Administrativo, da Procuradoria Geral do Estado da Bahia estão previstas para 25/04/2027, em Salvador, aplicadas pela FCC (Edital SAEB nº 06/2026, publicado no Diário Oficial do Estado em 19/12/2026). As inscrições vão de 11/01 a 19/02/2027.",
        "vagas": "São 6 vagas (4 de ampla concorrência e 2 para negros), para quem tem qualquer curso superior completo. A remuneração inicial informada no edital é de R$ 5.534,14, e a taxa de inscrição é de R$ 190,00.",
        "prova": "São 40 questões de Conhecimentos Gerais e 60 de Conhecimentos Específicos, todas de 5 alternativas, de A a E, valendo 1 ponto cada, sem desconto por erro, com mínimo de 70 pontos no total da objetiva. A Discursiva é uma Redação de 20 a 30 linhas, de 0 a 100, também com mínimo de 70. O curso em PDF da ESCUDO cobre o programa e a Redação, com 166 capítulos e 810 questões comentadas, e tem 7 dias de garantia pela Hotmart.",
        "curso": "166 capítulos e 810 questões comentadas",
    },
    "pgeba-assistente-procuradoria-2027": {
        "nome": "PGE-BA Assistente de Procuradoria",
        "quando": "A prova objetiva (de manhã) e a Discursiva (à tarde) do concurso de Assistente de Procuradoria da Procuradoria Geral do Estado da Bahia estão previstas para 25/04/2027, em Salvador, aplicadas pela FCC (Edital SAEB nº 06/2026, publicado no Diário Oficial do Estado em 19/12/2026). As inscrições vão de 11/01 a 19/02/2027.",
        "vagas": "São 50 vagas (33 de ampla concorrência, 2 para pessoas com deficiência e 15 para negros), para quem tem ensino médio completo. A remuneração inicial informada no edital é de R$ 1.950,40, e a taxa de inscrição é de R$ 120,00.",
        "prova": "São 40 questões de Conhecimentos Gerais e 60 de Conhecimentos Específicos, todas de 5 alternativas, de A a E, valendo 1 ponto cada, sem desconto por erro, com mínimo de 70 pontos no total da objetiva. A Discursiva é uma Redação de 20 a 30 linhas, de 0 a 100, também com mínimo de 70. O curso em PDF da ESCUDO cobre as 7 disciplinas e a Redação, com 136 capítulos e 660 questões comentadas, e tem 7 dias de garantia pela Hotmart.",
        "curso": "136 capítulos e 660 questões comentadas",
    },
    "pref-sjp-agente-administrativo-2027": {
        "nome": "Prefeitura de São José dos Pinhais Agente Administrativo",
        "quando": "A prova objetiva e a redação do concurso de Agente Administrativo da Prefeitura de São José dos Pinhais/PR estão previstas para 04/04/2027, de manhã, em Curitiba/PR, no mesmo turno de 4 horas, aplicadas pelo Instituto AOCP (Edital nº 545/2026). As inscrições vão de 14/12/2026 a 11/02/2027.",
        "vagas": "São 15 vagas (12 de ampla concorrência, 1 para pessoa com deficiência e 2 para negros e indígenas) mais cadastro de reserva, com vencimento de R$ 3.563,92 para 40 horas semanais, vale-alimentação de R$ 1.250,04 e exigência de Ensino Médio completo. A taxa de inscrição é de R$ 100,00.",
        "prova": "A objetiva tem 50 questões de múltipla escolha com cinco alternativas, de A a E, de 2 pontos cada: 10 de Língua Portuguesa, 10 de Matemática/Raciocínio Lógico, 5 de Informática, 10 de Legislação e 15 de Conhecimentos Específicos. É preciso fazer 60 dos 100 pontos e não zerar nenhuma disciplina. A redação vale 20 pontos (15 a 25 linhas, mínimo de 12). O curso em PDF da ESCUDO segue o edital item por item, com 136 capítulos, 650 questões comentadas e 2 simulados, e tem 7 dias de garantia pela Hotmart.",
        "curso": "136 capítulos, 650 questões comentadas e 2 simulados",
    },
    "agente-administrativo-curitiba-2026": {
        "nome": "Prefeitura de Curitiba Agente Administrativo",
        "quando": "A prova objetiva do concurso de Agente Administrativo da Prefeitura de Curitiba é em 13/12/2026, em fase única, aplicada pela Fundação FAFIPA (Edital Normativo nº 4/2026).",
        "vagas": "São 250 vagas mais cadastro de reserva, com vencimento de R$ 3.027,73 e exigência de ensino médio.",
        "prova": "São 40 questões de múltipla escolha com cinco alternativas, de A a E, cada uma valendo 2,50 pontos: 5 de Português, 5 de Raciocínio Lógico, 5 de Informática, 5 de Legislação e 20 de Conhecimentos Específicos. É preciso fazer 60 dos 100 pontos, ou seja, 24 acertos, sem nota mínima por área. Não há redação nem prova física.",
        "curso": "186 capítulos, 930 questões comentadas e 2 simulados",
    },
    "pcpe-agente-2026": {
        "nome": "PC-PE Agente de Polícia Civil",
        "quando": "As provas objetivas e a redação do concurso de Agente de Polícia da PC-PE são em 07/03/2027, aplicadas pelo Cebraspe (Edital nº 1 PCPE, de 2 de outubro de 2026).",
        "vagas": "São 1.200 vagas para Agente de Polícia, com remuneração de R$ 5.667,92.",
        "prova": "A prova objetiva tem 60 questões de múltipla escolha com cinco alternativas, de A a E, sem desconto por resposta errada, e há uma redação de 30 pontos.",
        "curso": "139 capítulos, 665 questões comentadas, 2 simulados e redação",
    },
    "pcpe-escrivao-2026": {
        "nome": "PC-PE Escrivão de Polícia Civil",
        "quando": "As provas objetivas e a redação do concurso de Escrivão de Polícia da PC-PE são em 07/03/2027, de manhã, aplicadas pelo Cebraspe (Edital nº 1 PCPE, de 2 de outubro de 2026).",
        "vagas": "São 70 vagas para Escrivão de Polícia, com remuneração de R$ 5.667,92.",
        "prova": "A prova objetiva tem 60 questões de múltipla escolha com cinco alternativas, de A a E, sem desconto por resposta errada, e há uma redação de 30 pontos. Só o Escrivão tem ainda a prova prática de digitação, depois da investigação social.",
        "curso": "145 capítulos, 695 questões comentadas, 2 simulados e redação",
    },
    "gm-pedra-branca-do-amapari-2026": {
        "nome": "GM Pedra Branca do Amapari Guarda Municipal",
        "quando": "A prova objetiva do concurso da Guarda Municipal de Pedra Branca do Amapari estava marcada para 31/01/2027, à tarde, aplicada pelo Instituto Nazaré (Edital nº 01/2026, de 5 de novembro de 2026). Pelo cronograma original, as inscrições iriam até 23/12/2026. O concurso, porém, foi suspenso pela Prefeitura em 14/12/2026 (Decreto Municipal nº 270/2026), por 30 dias a princípio, e ainda não há data nova.",
        "vagas": "São 45 vagas: 28 de ampla concorrência, 2 para pessoas com deficiência e 15 de cadastro de reserva, com vencimento-base de R$ 1.972,19, nível médio e jornada de 40 horas semanais.",
        "prova": "A prova objetiva tem 60 questões de múltipla escolha com cinco alternativas, de A a E, com peso: Conhecimentos Específicos e Legislação valem 60 dos 100 pontos. É preciso fazer o mínimo em cada disciplina e pelo menos 50 pontos no total.",
        "curso": "123 capítulos, 610 questões comentadas e 2 simulados de 60 questões",
    },
    "professor-seduc-sp-2026": {
        "nome": "SEDUC/SP Professor Gestão de Sala de Aula, Discursiva e Prova Prática",
        "quando": "A Prova Objetiva e a Prova Discursiva do concurso de Professor de Ensino Fundamental e Médio da SEDUC/SP estão previstas para 25/04/2027, aplicadas pela FGV (Edital nº 01/2026, publicado em 19/11/2026). As inscrições vão das 16h de 26/11/2026 às 16h de 15/02/2027, e o vídeo da Prova Prática é enviado de 19/03 a 02/04/2027.",
        "vagas": "São 5.000 vagas efetivas de Professor de Ensino Fundamental e Médio, 2.000 de 25 horas semanais (subsídio de R$ 3.478,13) e 3.000 de 40 horas (R$ 5.565,00), mais a lista de contratação temporária (PSS). A taxa de inscrição é de R$ 64,00.",
        "prova": "São 100 pontos: Prova Objetiva (30 questões de A a E, 10 de Gestão de Sala de Aula e 20 de Conhecimentos Específicos, mínimo de 15 pontos), Prova Discursiva (2 questões de até 20 linhas, 20 pontos, mínimo de 10), Prova Prática de Simulação de Aula em vídeo de 5 a 7 minutos (30 pontos, mínimo de 15) e Títulos (20 pontos). O curso cobre as 10 questões de Gestão de Sala de Aula e o método da discursiva e do vídeo, mas não as 20 de Específicos.",
        "curso": "34 capítulos, 155 questões comentadas e 2 simulados de 10 questões com proposta de Prova Discursiva",
    },
    "professor-matematica-seduc-sp-2026": {
        "nome": "SEDUC/SP Professor de Matemática prova completa",
        "quando": "As provas objetiva e discursiva do concurso de Professor de Ensino Fundamental e Médio da SEDUC/SP são em 25/04/2027, aplicadas pela FGV (Edital nº 01/2026, publicado em 19/11/2026). As inscrições vão das 16h de 26/11/2026 às 16h de 15/02/2027.",
        "vagas": "Matemática tem 1.262 vagas efetivas, a maior oferta do edital: 505 de 25 horas semanais (subsídio de R$ 3.478,13) e 757 de 40 horas (R$ 5.565,00). A taxa de inscrição é de R$ 64,00.",
        "prova": "A Prova Objetiva tem 30 questões de múltipla escolha, de A a E, de 1 ponto cada: 10 de gestão de sala de aula e 20 de Matemática, com mínimo de 15 pontos. Depois vêm a Prova Discursiva (2 questões de até 20 linhas, 20 pontos), a Prova Prática de Simulação de Aula (vídeo de 5 a 7 minutos, 30 pontos) e a Avaliação de Títulos (20 pontos), num total de 100. O programa não tem legislação nem conhecimentos gerais. O curso cobre a objetiva, a discursiva e a prova prática.",
        "curso": "72 capítulos, 335 questões comentadas, discursiva, prova prática em vídeo e 2 simulados de 30 questões",
    },
    "professor-ingles-seduc-sp-2026": {
        "nome": "SEDUC/SP Professor de Língua Inglesa prova completa",
        "quando": "As provas objetiva e discursiva do concurso de Professor de Ensino Fundamental e Médio da SEDUC/SP são em 25/04/2027, à tarde para Língua Inglesa (15h às 19h), aplicadas pela FGV (Edital nº 01/2026, publicado em 19/11/2026). As inscrições vão das 16h de 26/11/2026 às 16h de 15/02/2027.",
        "vagas": "Língua Inglesa tem 430 vagas efetivas: 145 de 25 horas semanais (subsídio de R$ 3.478,13) e 285 de 40 horas (R$ 5.565,00). A taxa de inscrição é de R$ 64,00.",
        "prova": "A Prova Objetiva tem 30 questões de múltipla escolha, de A a E, de 1 ponto cada: 10 de gestão de sala de aula e 20 de Língua Inglesa, com mínimo de 15 pontos. Depois vêm a Prova Discursiva (2 questões de até 20 linhas, 20 pontos), a Prova Prática de Simulação de Aula (vídeo de 5 a 7 minutos, 30 pontos) e a Avaliação de Títulos (20 pontos), num total de 100. O programa não tem legislação nem conhecimentos gerais. O curso cobre a objetiva, a discursiva e a prova prática (a aula do vídeo é parte em inglês e parte em português).",
        "curso": "69 capítulos, 320 questões comentadas, discursiva, prova prática em vídeo e 2 simulados de 30 questões",
    },
    "professor-ciencias-seduc-sp-2026": {
        "nome": "SEDUC/SP Professor de Ciências prova completa",
        "quando": "As provas objetiva e discursiva do concurso de Professor de Ensino Fundamental e Médio da SEDUC/SP são em 25/04/2027, à tarde para Ciências (15h às 19h), aplicadas pela FGV (Edital nº 01/2026, publicado em 19/11/2026). As inscrições vão das 16h de 26/11/2026 às 16h de 15/02/2027.",
        "vagas": "Ciências tem 449 vagas efetivas: 152 de 25 horas semanais (subsídio de R$ 3.478,13) e 297 de 40 horas (R$ 5.565,00). A formação exigida é Licenciatura Plena em Ciências, Ciências Biológicas, Física ou Química. A taxa de inscrição é de R$ 64,00.",
        "prova": "A Prova Objetiva tem 30 questões de múltipla escolha, de A a E, de 1 ponto cada: 10 de gestão de sala de aula e 20 de Ciências, com mínimo de 15 pontos. Depois vêm a Prova Discursiva (2 questões de até 20 linhas, 20 pontos), a Prova Prática de Simulação de Aula (vídeo de 5 a 7 minutos, 30 pontos) e a Avaliação de Títulos (20 pontos), num total de 100. O programa não tem legislação nem conhecimentos gerais. O curso cobre a objetiva, a discursiva e a prova prática.",
        "curso": "74 capítulos, 345 questões comentadas, discursiva, prova prática em vídeo e 2 simulados de 30 questões",
    },
    "professor-fisica-seduc-sp-2026": {
        "nome": "SEDUC/SP Professor de Física prova completa",
        "quando": "As provas objetiva e discursiva do concurso de Professor de Ensino Fundamental e Médio da SEDUC/SP são em 25/04/2027, à tarde para Física (15h às 19h), aplicadas pela FGV (Edital nº 01/2026, publicado em 19/11/2026). As inscrições vão das 16h de 26/11/2026 às 16h de 15/02/2027.",
        "vagas": "Física tem 452 vagas efetivas: 177 de 25 horas semanais (subsídio de R$ 3.478,13) e 275 de 40 horas (R$ 5.565,00). A taxa de inscrição é de R$ 64,00.",
        "prova": "A Prova Objetiva tem 30 questões de múltipla escolha, de A a E, de 1 ponto cada: 10 de gestão de sala de aula e 20 de Física, com mínimo de 15 pontos. Depois vêm a Prova Discursiva (2 questões de até 20 linhas, 20 pontos), a Prova Prática de Simulação de Aula (vídeo de 5 a 7 minutos, 30 pontos) e a Avaliação de Títulos (20 pontos), num total de 100. O programa não tem legislação nem conhecimentos gerais. O curso cobre a objetiva, a discursiva e a prova prática.",
        "curso": "73 capítulos, 340 questões comentadas, discursiva, prova prática em vídeo e 2 simulados de 30 questões",
    },
    "professor-lingua-portuguesa-seduc-sp-2026": {
        "nome": "SEDUC/SP Professor de Língua Portuguesa prova completa",
        "quando": "As provas objetiva e discursiva do concurso da SEDUC-SP são em 25/04/2027 (data provável), pela manhã, aplicadas pela FGV (Edital nº 01/2026, publicado em 19/11/2026). As inscrições vão de 26/11/2026 a 15/02/2027, e o vídeo da Prova Prática é enviado de 19/03 a 02/04/2027.",
        "vagas": "São 1.197 vagas efetivas de Professor de Língua Portuguesa, 478 na jornada de 25 horas e 719 na de 40 horas, o segundo maior número do edital. O subsídio inicial é de R$ 5.565,00 na jornada de 40 horas e de R$ 3.478,13 na de 25 horas. A taxa de inscrição é de R$ 64,00. Há ainda a lista de classificação para contratação temporária (PSS) no ano letivo de 2028.",
        "prova": "A pontuação soma 100 pontos: Prova Objetiva de 30 questões de cinco alternativas, de A a E, de 1 ponto cada (10 de Gestão de Sala de Aula e 20 de Língua Portuguesa, mínimo de 15 pontos); Prova Discursiva de 2 questões de até 20 linhas, de 20 pontos (mínimo de 10); Prova Prática de Simulação de Aula, em vídeo de 5 a 7 minutos, de 30 pontos (mínimo de 15); e Avaliação de Títulos, de 20 pontos. O curso cobre as três provas.",
        "curso": "92 capítulos, 435 questões comentadas, a Prova Discursiva, a Prova Prática e 2 simulados (30 questões objetivas e uma questão discursiva cada)",
    },
    "professor-seduc-ma-2026": {
        "nome": "SEDUC/MA Professor Conhecimentos Gerais e Redação",
        "quando": "A prova objetiva e a redação do Concurso Público Unificado do Maranhão são em 04/04/2027, aplicadas pela FCC (Edital nº 01/2026, de 17 de novembro de 2026). As inscrições vão de 14/12/2026 a 29/01/2027.",
        "vagas": "São 2.000 vagas imediatas de Professor da SEDUC em 17 áreas de atuação, com vencimento de R$ 4.219,88 e jornada de 40 horas semanais. A Supervisão Escolar tem mais 170 vagas e faz a mesma prova de Conhecimentos Gerais. A taxa de inscrição é de R$ 120,00.",
        "prova": "A prova objetiva tem 20 questões de Conhecimentos Gerais (peso 1) e 30 de Conhecimentos Específicos (peso 2), todas de múltipla escolha com cinco alternativas, de A a E, mais uma redação de 20 a 30 linhas. É preciso nota 6,00 para ser habilitado. O curso cobre os Conhecimentos Gerais e a redação, mas não os 30 Específicos de cada área.",
        "curso": "84 capítulos, 405 questões comentadas, redação e 2 simulados de 40 questões de Conhecimentos Gerais",
    },
    "assistente-tecnico-sead-ma-2026": {
        "nome": "SEAD/MA Assistente Técnico Administração",
        "quando": "A prova objetiva é em 04/04/2027, aplicada pela FCC (Edital de Abertura nº 01/2026, de 17 de novembro de 2026, publicado em 18/11/2026), em Balsas, Barra do Corda, Caxias, Colinas, Imperatriz, Pinheiro e São Luís. As inscrições vão de 14/12/2026 a 29/01/2027, só pela internet, com taxa de R$ 60,00 (DARE pago até 01/02/2027).",
        "vagas": "São 91 vagas de Assistente Técnico na SEAD, em oito especialidades, e 30 delas são de Assistente de Administração (mais o cadastro de reserva), com vencimento inicial de R$ 1.631,76 e carga horária de 30 horas. O requisito, segundo o edital, é o certificado de curso técnico de nível médio e a habilitação legal específica (item 2.1.2).",
        "prova": "A prova objetiva tem 50 questões de múltipla escolha com cinco alternativas, de A a E, e dura 3 horas: 20 de Conhecimentos Gerais (peso 1) e 30 de Conhecimentos Específicos (peso 2). A nota é a média ponderada, de 0 a 10, e é preciso tirar 6,00 ou mais. Não há prova discursiva para o nível médio.",
        "curso": "129 capítulos e 640 questões comentadas",
    },
    "professor-lingua-portuguesa-seduc-ma-2026": {
        "nome": "SEDUC/MA Professor de Língua Portuguesa prova completa",
        "quando": "A prova objetiva e a redação do Concurso Público Unificado do Maranhão são em 04/04/2027, aplicadas pela FCC (Edital nº 01/2026, de 17 de novembro de 2026). As inscrições vão de 14/12/2026 a 29/01/2027.",
        "vagas": "São 291 vagas imediatas de Professor de Língua Portuguesa da SEDUC, com vencimento de R$ 4.219,88 e jornada de 40 horas semanais, mais cadastro de reserva. A taxa de inscrição é de R$ 120,00.",
        "prova": "A prova objetiva tem 20 questões de Conhecimentos Gerais (peso 1) e 30 de Conhecimentos Específicos (peso 2), todas de múltipla escolha com cinco alternativas, de A a E, mais uma redação de 20 a 30 linhas. É preciso nota 6,00 para ser habilitado. O curso cobre a prova inteira do cargo: os Gerais, os Específicos de Língua Portuguesa e a redação.",
        "curso": "121 capítulos, 625 questões comentadas, redação e 2 simulados da prova inteira (50 questões e proposta de redação)",
    },
    "professor-geografia-seduc-ma-2026": {
        "nome": "SEDUC/MA Professor de Geografia prova completa",
        "quando": "A prova objetiva e a redação do Concurso Público Unificado do Maranhão são em 04/04/2027, aplicadas pela FCC (Edital nº 01/2026, de 17 de novembro de 2026). As inscrições vão de 14/12/2026 a 29/01/2027.",
        "vagas": "São 141 vagas imediatas de Professor de Geografia da SEDUC, com vencimento de R$ 4.219,88 e jornada de 40 horas semanais, mais cadastro de reserva. A taxa de inscrição é de R$ 120,00.",
        "prova": "A prova objetiva tem 20 questões de Conhecimentos Gerais (peso 1) e 30 de Conhecimentos Específicos (peso 2), todas de múltipla escolha com cinco alternativas, de A a E, mais uma redação de 20 a 30 linhas. É preciso nota 6,00 para ser habilitado. O curso cobre a prova inteira do cargo: os Gerais, os Específicos de Geografia e a redação.",
        "curso": "124 capítulos, mais de 850 questões comentadas, redação e 2 simulados da prova inteira (50 questões e proposta de redação)",
    },
    "professor-matematica-seduc-ma-2026": {
        "nome": "SEDUC/MA Professor de Matemática prova completa",
        "quando": "A prova objetiva e a redação do Concurso Público Unificado do Maranhão são em 04/04/2027, aplicadas pela FCC (Edital nº 01/2026, de 17 de novembro de 2026). As inscrições vão de 14/12/2026 a 29/01/2027.",
        "vagas": "São 277 vagas imediatas de Professor de Matemática da SEDUC (cargo 23), com vencimento de R$ 4.219,88 e jornada de 40 horas semanais. A taxa de inscrição é de R$ 120,00.",
        "prova": "A prova objetiva tem 20 questões de Conhecimentos Gerais (peso 1) e 30 de Conhecimentos Específicos (peso 2), todas de múltipla escolha com cinco alternativas, de A a E, mais uma redação de 20 a 30 linhas. É preciso nota 6,00 para ser habilitado. O Professor de Matemática não faz Matemática e Raciocínio Lógico nos Gerais, porque a Matemática vem nos Específicos. O curso cobre as três partes: Gerais, Específicos e redação.",
        "curso": "115 capítulos, 585 questões comentadas, redação e 2 simulados de 50 questões",
    },
    "supervisao-escolar-seduc-ma-2026": {
        "nome": "SEDUC/MA Supervisão Escolar prova completa",
        "quando": "A prova objetiva e a redação do Concurso Público Unificado do Maranhão são em 04/04/2027, aplicadas pela FCC (Edital nº 01/2026, de 17 de novembro de 2026). As inscrições vão de 14/12/2026 a 29/01/2027.",
        "vagas": "São 170 vagas imediatas de Especialista em Educação: Supervisão Escolar (cargo 10) na SEDUC, com vencimento de R$ 4.219,88 e jornada de 40 horas semanais. A taxa de inscrição é de R$ 120,00.",
        "prova": "A prova objetiva tem 20 questões de Conhecimentos Gerais (peso 1) e 30 de Conhecimentos Específicos (peso 2), todas de múltipla escolha com cinco alternativas, de A a E, mais uma redação de 20 a 30 linhas. É preciso nota 6,00 para ser habilitado. O curso cobre a prova inteira, seguindo o programa publicado no edital.",
        "curso": "125 capítulos, 630 questões comentadas, redação e 2 simulados de 50 questões, com proposta de redação",
    },
    "gcm-angra-dos-reis-2026": {
        "nome": "GCM Angra dos Reis Guarda Civil Municipal",
        "quando": "A prova objetiva e a redação do concurso da Guarda Civil Municipal de Angra dos Reis são em 31/01/2027, à tarde, aplicadas pelo IDIB (Retificação nº 01 do Edital nº 01/2026, que adiou a data anterior, 24/01/2027). As inscrições vão até 05/01/2027 (Retificação nº 02).",
        "vagas": "São 200 vagas e 250 de cadastro de reserva, com vencimento de R$ 3.872,27 mais 30% de adicional de periculosidade, nível médio com CNH categoria AB e jornada de 35 horas semanais.",
        "prova": "A prova objetiva tem 60 questões de múltipla escolha com cinco alternativas, de A a E, e vale 80 pontos, com peso 2 nos Conhecimentos Específicos. É preciso fazer 50% dos pontos, 1 ponto em cada disciplina dos Conhecimentos Gerais e 2 nos Específicos. A redação vale de 0 a 30 pontos.",
        "curso": "102 capítulos, 490 questões comentadas, redação e 2 simulados de 60 questões",
    },
    "gm-maraba-2026": {
        "nome": "GCM Marabá Guarda Municipal",
        "quando": "A prova objetiva do concurso da Guarda Municipal de Marabá é em 24/01/2027, de manhã, aplicada pela Fadesp (Edital nº 01/2026 GMM, de 11 de novembro de 2026). As inscrições vão de 17/11 a 28/12/2026.",
        "vagas": "São 127 vagas: 60 imediatas e 67 de cadastro reserva, com salário-base de R$ 2.076,40 mais vantagens, nível médio e CNH categoria AB.",
        "prova": "A prova objetiva tem 40 questões de múltipla escolha com cinco alternativas, de A a E, com peso: Conhecimentos Específicos valem 60 dos 100 pontos e Conhecimentos do Município de Marabá, 20. É preciso fazer pelo menos 60 pontos.",
        "curso": "101 capítulos, 500 questões comentadas e 2 simulados de 40 questões",
    },
    "agente-educativo-aparecida-2026": {
        "nome": "Aparecida de Goiânia Agente Educativo",
        "quando": "A prova objetiva do concurso de Agente Educativo de Aparecida de Goiânia é em 31/01/2027, de manhã (Edital de Abertura nº 01/2026).",
        "vagas": "São 1.663 vagas imediatas e 1.663 de cadastro de reserva, com vencimento de R$ 3.070,76.",
        "prova": "São 40 questões de múltipla escolha com quatro alternativas, de A a D, sem desconto por resposta errada e sem redação para Agente Educativo.",
        "curso": "81 capítulos, 400 questões comentadas e 2 simulados",
    },
    "pmpe-soldado-2026": {
        "nome": "PMPE Soldado",
        "quando": "A prova objetiva e a redação do concurso de Soldado da PM de Pernambuco são em 21/02/2027, aplicadas pelo Instituto AOCP (Edital 001/2026).",
        "vagas": "São 1.250 vagas para Soldado, com soldo de R$ 5.617,92.",
        "prova": "A prova objetiva tem 60 questões de múltipla escolha com cinco alternativas, de A a E, e a redação vale 40 dos 100 pontos.",
        "curso": "116 capítulos, 550 questões comentadas, 2 simulados e redação",
    },
    "cbmpe-soldado-2026": {
        "nome": "CBMPE Soldado Bombeiro",
        "quando": "A prova objetiva e a redação do concurso de Soldado dos Bombeiros de Pernambuco são em 28/02/2027, aplicadas pelo Instituto AOCP (Edital nº 002/2026).",
        "vagas": "São 510 vagas para Soldado, com soldo de R$ 5.617,92.",
        "prova": "A prova objetiva tem 60 questões de múltipla escolha com cinco alternativas, de A a E, e a redação vale 40 dos 100 pontos. O programa inclui Matemática, Física e Biologia.",
        "curso": "142 capítulos, 680 questões comentadas, 2 simulados e redação",
    },
}

INI_R, FIM_R = "<!-- resposta-rapida:inicio -->", "<!-- resposta-rapida:fim -->"
INI_L, FIM_L = "<!-- faq-ld:inicio -->", "<!-- faq-ld:fim -->"
ANCORA = "<!-- O CONCURSO -->"


def esc(t):
    return html.escape(t, quote=False)


def perguntas_rapidas(d):
    n = d["nome"]
    return [
        (f"Quando é a prova do concurso {n}?", d["quando"]),
        (f"Quantas vagas e qual o salário no concurso {n}?", d["vagas"]),
        (f"Como é a prova do concurso {n} e como me preparo?",
         d["prova"] + f" O curso em PDF da ESCUDO segue o edital item por item, com {d['curso']}, e tem 7 dias de garantia pela Hotmart."),
    ]


def bloco_rapido(d):
    itens = "\n".join(
        f'      <details open><summary>{esc(q)}</summary><p>{esc(a)}</p></details>'
        for q, a in perguntas_rapidas(d)
    )
    return (
        f"{INI_R}\n"
        '<section class="secao claro" aria-labelledby="t-rapida">\n'
        '  <div class="wrap">\n'
        '    <p class="kicker">Resposta rápida</p>\n'
        f'    <h2 id="t-rapida">O essencial sobre o <em>concurso</em></h2>\n'
        '    <hr class="regua">\n'
        '    <div class="faq">\n'
        f"{itens}\n"
        "    </div>\n"
        "  </div>\n"
        "</section>\n\n"
        f"{FIM_R}\n\n"
    )


# Cursos fora de RAPIDAS (21/11/2026): a resposta rápida sai do guia do concurso (/concurso-*/), que já foi
# conferido contra o edital. Dá conteúdo próprio às páginas de curso (12 estavam "rastreadas, mas não indexadas"
# no Search Console) e liga curso e guia nos dois sentidos.
NOMES = json.loads((RAIZ / "_config" / "nomes.json").read_text(encoding="utf-8"))["cursos"]


def guias_por_curso():
    saida = {}
    for arq in sorted((RAIZ / "_config" / "guias").glob("concurso-*.md")):
        txt = arq.read_text(encoding="utf-8")
        m = re.search(r"^curso_id:\s*(.+)$", txt, re.M)
        r = re.search(r"^> \*\*Resposta rápida:\*\*\s*(.+)$", txt, re.M)
        if not (m and r):
            continue
        ids = re.findall(r"[a-z0-9-]+-20\d\d", m.group(1))
        texto = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", r.group(1))
        texto = re.sub(r"[*_`]", "", texto).strip()
        for i in ids:
            saida.setdefault(i, (arq.stem, texto))
    return saida


def bloco_do_guia(pasta, slug, texto):
    n = NOMES.get(pasta, {})
    nome = (n.get("sigla", "") + " " + n.get("cargo", "")).strip() or slug.replace("-", " ")
    q = f"O que preciso saber sobre o concurso {nome}?"
    return (
        f"{INI_R}\n"
        '<section class="secao claro" aria-labelledby="t-rapida">\n'
        '  <div class="wrap">\n'
        '    <p class="kicker">Resposta rápida</p>\n'
        '    <h2 id="t-rapida">O essencial sobre o <em>concurso</em></h2>\n'
        '    <hr class="regua">\n'
        '    <div class="faq">\n'
        f'      <details open><summary>{esc(q)}</summary><p>{esc(texto)}</p></details>\n'
        "    </div>\n"
        f'    <p class="rapida-guia"><a href="/{slug}/">Leia o guia completo do concurso: vagas, salário, prova e o que cai</a></p>\n'
        "  </div>\n"
        "</section>\n\n"
        f"{FIM_R}\n\n"
    )


def tira_tags(t):
    return html.unescape(re.sub(r"<[^>]+>", "", t)).strip()


def main():
    feitas_r = feitas_l = 0
    guias = guias_por_curso()
    for pagina in sorted(RAIZ.glob("*/index.html")):
        pasta = pagina.parent.name
        txt = pagina.read_text(encoding="utf-8")
        orig = txt

        # 1. bloco de resposta rápida
        txt = re.sub(re.escape(INI_R) + r".*?" + re.escape(FIM_R) + r"\n\n", "", txt, flags=re.S)
        if pasta in RAPIDAS:
            if ANCORA not in txt:
                print("sem âncora:", pasta)
            else:
                txt = txt.replace(ANCORA, bloco_rapido(RAPIDAS[pasta]) + ANCORA, 1)
                feitas_r += 1
        elif pasta in guias and ANCORA in txt and "pay.hotmart.com" in txt:
            txt = txt.replace(ANCORA, bloco_do_guia(pasta, *guias[pasta]) + ANCORA, 1)
            feitas_r += 1

        # 2. FAQPage em JSON-LD com todas as perguntas da página
        txt = re.sub(r"\n?" + re.escape(INI_L) + r".*?" + re.escape(FIM_L), "", txt, flags=re.S)
        faq = re.findall(r"<details(?: open)?><summary>(.*?)</summary><p>(.*?)</p></details>", txt, re.S)
        # guias /concurso-*/ e posts já trazem o próprio FAQPage (guias.py, blog.py): não duplicar (20/11/2026)
        if faq and "</head>" in txt and '"FAQPage"' not in txt:
            ld = {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": tira_tags(q),
                     "acceptedAnswer": {"@type": "Answer", "text": tira_tags(a)}}
                    for q, a in faq
                ],
            }
            script = f'{INI_L}\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n{FIM_L}'
            txt = txt.replace("</head>", script + "\n</head>", 1)
            feitas_l += 1

        if txt != orig:
            pagina.write_text(txt, encoding="utf-8")
    print(f"resposta rápida em {feitas_r} páginas, FAQPage em {feitas_l} páginas")


if __name__ == "__main__":
    main()
