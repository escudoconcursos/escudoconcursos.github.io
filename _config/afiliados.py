"""Gera afiliados/index.html: página "Seja afiliado" com os links de recrutamento da Hotmart,
artes para baixar e textos prontos por curso.

Rodar depois de editar produtos.json ou RECRUTAMENTO:
    PYTHONIOENCODING=utf-8 python _config/afiliados.py && PYTHONIOENCODING=utf-8 python _config/aplicar.py
Curso novo: ligar o programa de afiliados na Hotmart e pôr aqui o link de "Página de Recrutamento".
"""
import html
import json
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = json.loads((RAIZ / "_config/site.json").read_text(encoding="utf-8"))["url_base"]
import importlib.util as _iu
_spec = _iu.spec_from_file_location("hubs", RAIZ / "_config/hubs.py")
_HUBS = _iu.module_from_spec(_spec)
_spec.loader.exec_module(_HUBS)
GUIAS = _HUBS.guias()  # {curso: {slug do guia}}: os textos levam o link do guia e da amostra (links de fora para o site)

RECRUTAMENTO = {
    "seducam-apoio-escolar-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/7028S109282053",
    "seducam-assistente-tecnico-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/7414S109283752",
    "seducam-professor-matematica-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/7805S109285510",
    "seducam-professor-portugues-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/8105S109286741",
    "seducam-professor-anos-iniciais-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/8542S109288370",
    "der-mg-fiscal-assistente-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/5523D109307466",
    "unificado-mg-tecnico-ambiental-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/3665U109328017",
    "seducam-pedagogo-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/8996S109290101",
    "seducam-professor-gerais-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/6382S109279008",
    "simpiaui-professor-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/8006P109160740",
    "anpd-especialista-direito-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/4357A109150212",
    "anpd-especialista-qualquer-formacao-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/4374A109150264",
    "pmpe-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/8003P107926923",
    "gm-sao-goncalo-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/9756G107931430",
    "ufba-assistente-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/4260U107809982",
    "pmal-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/7234P107943321",
    "cbmpe-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/7209C107943270",
    "pcpe-agente-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/9694P107949904",
    "agente-educativo-aparecida-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/0383A107951762",
    "pedagogia-aparecida-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/0405A107951804",
    "gcm-santana-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/4285G107956267",
    "gcm-salvador-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/2460G108322760",
    "assistente-semusa-porto-velho-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/5835S107958655",
    "tecnico-enfermagem-porto-velho-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/5793S107958583",
    "professor-semed-porto-velho-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/7334S107961886",
    "soldado-pmsc-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/9165P108168217",
    # "escrevente-tjsp-2026": "HOTMART_RECRUTAMENTO_TJSP",  # descomentar com o link da Página de Recrutamento (ver 42-TJSP-Escrevente\apostila-escudo\hotmart\SITE-PENDENTE.md)
    "assistente-administrativo-contagem-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/2494P108214111",
    "tecnico-bancario-banestes-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/4044B108218182",
    "tecnico-defensoria-dpe-pb-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/1465D108236420",
    "assistente-tecnico-dpe-am-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/4475D108598362",
    "ifg-assistente-administracao-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/3155I108663583",
    "enem-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/0967E108677899",
    "trt4-tecnico-administrativo-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/3200T108492545",
    "inss-tecnico-seguro-social-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/3152I108597460",
    "tecnico-banco-central-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/7728T108739006",
    "bnb-analista-bancario-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/2982B109055034",
    "investigador-policia-civil-mg-pcmg-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/2102P108238085",
    "gm-recife-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/4551G108328444",
    "soldado-pmpr-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/9752P108251402",
    "trt23-tecnico-administrativo-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/7459T109019438",
    "ses-df-especialista-saude-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/5548S109013890",
    "eam-aprendiz-marinheiro-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/2082E109052123",
    "seecdf-planejamento-urbano-gerais-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/0054S109114964",
    "pgeba-analista-juridico-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/0648P109117282",
    "pgeba-analista-administrativo-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/1070P109118365",
    "pgeba-assistente-procuradoria-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/8628P109109828",
    "pref-sjp-agente-administrativo-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/0429A108949360",
    "agente-administrativo-curitiba-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/1323C108255689",
    "policial-penal-pr-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/0975P108171821",
    "policial-penal-pe-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/5042P108329856",
    "pmerj-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/1601P108340512",
    "pmpa-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/2613P108343626",
    "cbm-al-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/1784C108341073",
    "pmba-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/2405P108363119",
    "pmesp-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/2366P108363041",
    "pcac-oficial-investigador-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/0008P108376060",
    "recenseador-ibge-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/1017R108378254",
    "gm-joinville-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/7895G108400713",
    "pmmg-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/4279P108409894",
    "pmmg-cfo-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/4428C108410330",
    "policial-penal-pb-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/5993P108415280",
    "pmrr-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/8322P108421730",
    "pmpb-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/7027P108631774",
    "oab-1-fase": "https://affiliate.hotmart.com/affiliate-recruiting/view/9567O108710744",
    "cfc-suficiencia": "https://affiliate.hotmart.com/affiliate-recruiting/view/5618C108733536",  # Passe Anual CFC: https://affiliate.hotmart.com/affiliate-recruiting/view/5991P108734439
    "cbmba-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/4339B108645688",
    "pmba-cfo-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/5176O108648198",
    "pmac-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/3976P108431846",
    "seedf-professor-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/0266S108464809",
    "seedf-pedagogia-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/1217S108467831",
    "cbmes-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/2081C108470268",
    "pcto-oficial-investigador-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/6068P108438207",
    "gm-campinas-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/3315G108452403",
    "gm-balneario-camboriu-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/4103G108475311",
    "pcpa-escrivao-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/8369P108480557",
    "pcpa-investigador-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/8403P108480632",
    "detranpr-agente-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/9703D108484578",
    "ppsc-policial-penal-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/4968P108523597",
    "ppto-policial-penal-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/3200P108684455",
    "ppba-policial-penal-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/3969P108686280",
    "pcrn-agente-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/4661A108687810",
    "pmdf-soldado-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/2608S108701712",
    "pcpb-escrivao-investigador-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/5241E108689048",
    "pcgo-agente-escrivao-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/7129A108862133",
    "ppms-policial-penal-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/5844P108649892",
    "pmmt-soldado-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/2494S108682645",
    "pjcmt-investigador-escrivao-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/5356P108524741",
    "pcpe-escrivao-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/6598P108528694",
    "gm-maraba-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/7515G108531301",
    "pmerj-cfo-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/3706C108542344",
    "cbmerj-cadete-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/5044C108546412",
    "gm-pedra-branca-do-amapari-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/5595G108547833",
    "detranma-assistente-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/6431D108775421",
    "detranma-analista-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/6803D108776176",
    "gcm-parnaiba-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/4040G108769764",
    "gm-sapucaia-do-sul-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/4595G108876130",
    "gm-itaitinga-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/2100G109267086",
    "gm-imperatriz-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/0552G109261937",
    "gcm-sao-roque-2027": "1449G109265306",
    "gcm-monte-mor-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/7353G108841703",
    "aged-ma-auxiliar-fiscalizacao-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/9297A108778458",
    "oficial-justica-tjsp-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/1476T108800085",
    "professor-geografia-seduc-ma-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/1981P108801395",
    "gcm-angra-dos-reis-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/2199G108558426",
    "professor-seduc-ma-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/1547P108577252",
    "assistente-tecnico-sead-ma-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/0729A108574976",
    "supervisao-escolar-seduc-ma-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/2144S108578900",
    "professor-lingua-portuguesa-seduc-ma-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/2627P108580120",
    "professor-matematica-seduc-ma-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/3034P108581060",
    "professor-seduc-sp-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/0216P108591261",
    "professor-matematica-seduc-sp-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/0666P108592320",
    "professor-lingua-portuguesa-seduc-sp-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/1097P108593401",
    "professor-fisica-seduc-sp-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/1556P108594428",
    "professor-ciencias-seduc-sp-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/1992P108595324",
    "professor-ingles-seduc-sp-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/2429P108596024",
    "seedf-apoio-administrativo-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/8788S109254614",
    "seedf-monitor-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/8800S109254650",
    "seedf-gestor-parte-comum-2026": "https://affiliate.hotmart.com/affiliate-recruiting/view/8809S109254694",
    "prf-agente-administrativo-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/9096P109256055",
    "gm-toledo-2027": "https://affiliate.hotmart.com/affiliate-recruiting/view/9126G109256180",
}


def br(d):
    a, m, dd = d.split("-")
    return f"{dd}/{m}/{a}"


def main():
    dados = json.loads((RAIZ / "_config/produtos.json").read_text(encoding="utf-8"))
    hoje = date.today().isoformat()
    cursos = []
    for p in sorted(dados["produtos"], key=lambda p: p.get("prova", "9")):
        if p.get("prova", "9") < hoje or p["id"] not in RECRUTAMENTO:
            continue
        concurso, _, banca = p["tag"].partition(" · ")
        cup = p.get("cupom") or {}
        if cup.get("ate") and cup["ate"] < hoje:  # cupom vencido não vai para os textos prontos dos afiliados
            cup = {}
        cheio = ("%.2f" % p.get("preco", 47)).replace(".", ",").replace(",00", "")
        cursos.append({
            "id": p["id"],
            "titulo": p["titulo"],
            "concurso": concurso,
            "banca": banca,
            "itens": ", ".join(p.get("itens", [])).lower(),
            "preco": cheio,
            "cupom": cup.get("codigo", ""),
            "cupom_ate": "" if p.get("prevenda") else (br(cup["ate"]) if cup.get("ate") else ""),
            "cupom_preco": ("%.2f" % cup["preco"]).replace(".", ",").replace(",00", "") if cup.get("preco") else "37",
            "prevenda": "1" if p.get("prevenda") else "",
            "inscricoes": br(p["inscricoes_ate"]) if p.get("inscricoes_ate") else "",
            "prova": "" if p.get("suspenso") else br(p["prova"]) if p.get("prova") else "",
            "suspenso": "1" if p.get("suspenso") else "",
            "recrutar": RECRUTAMENTO[p["id"]],
            # textos prontos: pré-edital (sem inscrição e prova 2099-12-31) não mostra data
            "datas": ("Prova suspensa, sem data nova." if p.get("suspenso") else
                      "Inscrições até %s, prova em %s." % (br(p["inscricoes_ate"]), br(p["prova"]))
                      if p.get("inscricoes_ate") and p.get("prova", "2099") < "2099"
                      else "Prova em %s." % br(p["prova"]) if p.get("prova", "2099") < "2099"
                      else "Pré-edital: o edital novo ainda não foi publicado."),
            "prova_txt": "" if p.get("suspenso") else "Prova em %s. " % br(p["prova"]) if p.get("prova", "2099") < "2099" else "",
            "pagina": p["link"] if p["link"].startswith("http") else "../" + p["link"],
            "og": f"../assets/img/og-{p['id']}.jpg" if (RAIZ / f"assets/img/og-{p['id']}.jpg").exists() else "",
            "quadrada": "../" + p["imagem"],
            "guia": BASE + GUIAS[p["id"]]["slug"] + "/" if p["id"] in GUIAS else "",
            "amostra": BASE + p["id"] + "/amostra/" if (RAIZ / p["id"] / "amostra" / "index.html").exists() else "",
        })

    cards = []
    for c in cursos:
        e = {k: html.escape(v) for k, v in c.items()}
        artes = f'<a href="{e["quadrada"]}" download>Arte quadrada</a>'
        if c["og"]:
            artes += f' · <a href="{e["og"]}" download>Arte horizontal</a>'
        guia = ""
        if c["guia"] or c["amostra"]:
            partes = []
            if c["guia"]:
                partes.append(f'Guia do concurso: <a href="{e["guia"]}">{e["guia"]}</a>')
            if c["amostra"]:
                partes.append(f'Amostra grátis: <a href="{e["amostra"]}">{e["amostra"]}</a>')
            guia = '\n        <p class="af-guia">' + "<br>".join(partes) + "</p>"
        datas = []  # pré-edital: sem inscrição e prova 2099-12-31 (data-fantasma da vitrine)
        if c["inscricoes"]:
            datas.append(f'Inscrições até {e["inscricoes"]}')
        if c["prova"] and not c["prova"].endswith("/2099"):
            datas.append(f'prova em {e["prova"]}')
        datas = "prova suspensa, sem data nova" if c["suspenso"] else " · ".join(datas) or "Pré-edital: o edital novo ainda não foi publicado"
        cards.append(f"""      <li class="af-card">
        <p class="af-tag">{e["concurso"]} · {e["banca"]}</p>
        <h3>{e["titulo"]}</h3>
        <p class="af-datas">{datas}</p>
        <a class="btn" href="{e["recrutar"]}" rel="noopener">Quero me afiliar</a>
        <p class="af-links"><a href="{e["pagina"]}">Ver a página do curso</a> · {artes}</p>{guia}
      </li>""")

    pagina = (RAIZ / "_config/afiliados.modelo.html").read_text(encoding="utf-8")
    pagina = pagina.replace("<!-- cards -->", "\n".join(cards))
    pagina = pagina.replace("/*DADOS*/[]", json.dumps(cursos, ensure_ascii=False))
    destino = RAIZ / "afiliados" / "index.html"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(pagina, encoding="utf-8")
    print("ok", destino, len(cursos), "cursos")


if __name__ == "__main__":
    main()
