"""Gera data/facts/mundo.json — recordes geográficos, organizações, história mundial.

Formato por linha:  nome|attr=valor|attr=valor|aliases (vírgula)
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "facts" / "mundo.json"

# ---------------------------------------------------------------- continentes
CONTINENTES = """
África|área=30.370.000 km²|população=cerca de 1,4 bilhão de habitantes|países=54|maior_país=Argélia em área e Nigéria em população|aliases=africa,continente africano
América do Sul|área=17.840.000 km²|população=cerca de 440 milhões de habitantes|países=12|maior_país=Brasil|aliases=america do sul,américa latina
América do Norte|área=24.709.000 km²|população=cerca de 600 milhões de habitantes|países=3|maior_país=Canadá em área e Estados Unidos em população|aliases=america do norte
Ásia|área=44.579.000 km²|população=cerca de 4,8 bilhões de habitantes|países=49|maior_país=China em população e Rússia em área|aliases=asia,continente asiático
Europa|área=10.180.000 km²|população=cerca de 745 milhões de habitantes|países=50|maior_país=Rússia em área|aliases=europa,continente europeu
Oceania|área=8.600.000 km²|população=cerca de 45 milhões de habitantes|países=14|maior_país=Austrália|aliases=oceania
Antártida|área=14.000.000 km²|população=só cientistas, sem população permanente|países=0 (Tratado da Antártida)|maior_país=nenhum país soberano|aliases=antartida,antartica,continente gelado
"""

# ------------------------------------------------------------- recordes físicos
RECORDES = """
Monte Everest|tipo=montanha|local=Himalaia, fronteira entre Nepal e China|altura=8.848,86 metros|descrição=montanha mais alta do mundo acima do nível do mar, escalada pela primeira vez em 1953 por Edmund Hillary e Tenzing Norgay|aliases=everest,monte everest,monte mais alto,montanha mais alta
Oceano Pacífico|tipo=oceano|área=cerca de 165 milhões de km²|profundidade=Fossa das Marianas, 10.994 metros|descrição=maior e mais profundo oceano do mundo, com cerca de um terço da superfície terrestre|aliases=pacifico,oceano pacifico,maior oceano,oceano mais profundo
Oceano Atlântico|tipo=oceano|área=cerca de 106 milhões de km²|profundidade=Fossa de Porto Rico, 8.376 metros|descrição=segundo maior oceano, separa as Américas da Europa e da África|aliases=atlantico,oceano atlantico
Oceano Índico|tipo=oceano|área=cerca de 70 milhões de km²|profundidade=Fossa de Java, 7.290 metros|descrição=terceiro maior oceano, banha a África, a Ásia e a Austrália|aliases=indico,oceano indico
Oceano Glacial Ártico|tipo=oceano|área=cerca de 14 milhões de km²|descrição=menor e mais raso dos oceanos, no Polo Norte|aliases=artico,oceano artico,oceano glacial artico
Oceano Antártico|tipo=oceano|área=cerca de 20 milhões de km²|descrição=oceano que circunda a Antártida, reconhecido pela Organização Hidrográfica Internacional em 2000|aliases=oceano antartico,oceano austral
Deserto do Saara|tipo=deserto|local=norte da África|área=cerca de 9,2 milhões de km²|descrição=maior deserto quente do mundo, quase do tamanho do Brasil|aliases=saara,deserto do saara,maior deserto
Deserto da Antártida|tipo=deserto|local=Antártida|área=cerca de 14 milhões de km²|descrição=maior deserto do mundo em área, classificado como deserto polar|aliases=deserto da antartida,deserto polar
Deserto do Atacama|tipo=deserto|local=norte do Chile|descrição=lugar mais seco do mundo fora das regiões polares|aliases=atacama,deserto do atacama,deserto mais seco
Nilo|tipo=rio|local=nordeste da África|comprimento=cerca de 6.650 km|descrição=rio que atravessa o Egito e deságua no Mediterrâneo, um dos mais extensos do mundo|aliases=nilo,rio nilo
Amazonas|tipo=rio|local=América do Sul|comprimento=cerca de 6.992 km|descrição=rio mais extenso e mais caudaloso do mundo|aliases=amazonas,rio amazonas,rio mais extenso
Lago Baikal|tipo=lago|local=Sibéria, Rússia|profundidade=1.642 metros|descrição=lago mais profundo e mais antigo do mundo, com cerca de 20% da água doce liquida do planeta|aliases=baikal,lago baikal,maior lago
Lago Vitória|tipo=lago|local=África Oriental|área=cerca de 68.800 km²|descrição=maior lago da África e segunda maior reserva de água doce do mundo|aliases=vitoria,lago vitoria
Mar Cáspio|tipo=lago|local=entre Europa e Ásia|área=cerca de 371 mil km²|descrição=maior lago (ou mar fechado) do mundo|aliases=caspio,mar caspio
Fossa das Marianas|tipo=fossa|local=oeste do Pacífico|profundidade=10.994 metros no Challenger Deep|descrição=ponto mais profundo dos oceanos|aliases=marianas,fossa das marianas,ponto mais profundo
Vulcão Ojos del Salado|tipo=vulcão|local=fronteira Chile-Argentina|altura=6.893 metros|descrição=vulcão mais alto do mundo, na cordilheira dos Andes|aliases=ojos del salado,vulcão mais alto
Monte Kilimanjaro|tipo=montanha|local=Tanzânia|altura=5.895 metros|descrição=montanha mais alta da África, um vulcão extinto com neve no cume|aliases=kilimanjaro,kilimanjaro
Aconcágua|tipo=montanha|local=Argentina|altura=6.961 metros|descrição=montanha mais alta das Américas, nos Andes|aliases=aconcagua
Monte Fuji|tipo=montanha|local=Japão|altura=3.776 metros|descrição=vulcão mais alto do Japão, símbolo nacional|aliases=fuji,monte fuji
Niágara|tipo=queda|local=fronteira entre Estados Unidos e Canadá|descrição=conjunto de quedas-d'água com cerca de 51 metros de altura|aliases=niagara,queda de niagára,cataratas do niagara
Cataratas do Iguaçu|tipo=queda|local=fronteira entre Brasil e Argentina|descrição=conjunto de 275 quedas com até 80 metros de altura, no rio Iguaçu|aliases=iguacu,cataratas do iguacu,cataraças do iguaçu
Salto Angel|tipo=queda|local=Venezuela|altura=979 metros|descrição=queda-d'água mais alta do mundo, no rio Carrao|aliases=salto angel,salto do anjo,queda mais alta
Cordilheira dos Andes|tipo=cordilheira|local=oeste da América do Sul|comprimento=cerca de 7.000 km|descrição=cadeia de montanhas mais longa do mundo, atravessando sete países|aliases=andes,cordilheira dos andes
Himalaia|tipo=cordilheira|local=Ásia|comprimento=cerca de 2.400 km|descrição=cordilheira com as 14 montanhas acima de 8.000 metros do mundo|aliases=himalaia,himalaya
Grande Barreira de Corais|tipo=recife|local=Austrália|comprimento=cerca de 2.300 km|descrição=maior sistema de recifes de coral do mundo, visível do espaço|aliases=grande barreira de corais,barreira de corais
"""

# ----------------------------------------------------------------- organizações
ORGANIZACOES = """
ONU|tipo=organização|fundação=24 de outubro de 1945|sede=Nova York, Estados Unidos|membros=193 países|descrição=Organização das Nações Unidas, criada após a Segunda Guerra Mundial para manter a paz e a cooperação internacional|aliases=onu,organização das nações unidas,nações unidas
UNESCO|tipo=organização|fundação=1945|sede=Paris, França|membros=193 países|descrição=braço da ONU para educação, ciência e cultura, responsável pelo patrimônio mundial|aliases=unesco
OMS|tipo=organização|fundação=7 de abril de 1948|sede=Genebra, Suíça|descrição=Organização Mundial da Saúde, agência da ONU para a saúde pública|aliases=oms,organização mundial da saúde,who
FMI|tipo=organização|fundação=1944 (operação em 1945)|sede=Washington, Estados Unidos|descrição=Fundo Monetário Internacional, criado na conferência de Bretton Woods|aliases=fmi,fundo monetário internacional
Banco Mundial|tipo=organização|fundação=1944|sede=Washington, Estados Unidos|descrição=instituição financeira internacional para o desenvolvimento|aliases=banco mundial
OTAN|tipo=organização|fundação=4 de abril de 1949|sede=Bruxelas, Bélgica|membros=32 países|descrição=Organização do Tratado do Atlântico Norte, aliança militar ocidental|aliases=otan,nato
União Europeia|tipo=organização|fundação=1 de novembro de 1993 (Tratado de Maastricht)|sede=Bruxelas, Bélgica|membros=27 países|descrição=bloco de integração econômica e política europeu, com moeda única, o euro|aliases=união europeia,ue,eu
Mercosul|tipo=organização|fundação=26 de março de 1991 (Tratado de Assunção)|sede=Montevidéu, Uruguai|membros=Brasil, Argentina, Uruguai, Paraguai e Bolívia|descrição=Mercado Comum do Sul, bloco econômico sul-americano|aliases=mercosul,mercado comum do sul
BRICS|tipo=organização|fundação=2009|sede=sem sede fixa|membros=Brasil, Rússia, Índia, China, África do Sul e países convidados desde 2024|descrição=grupo de economias emergentes|aliases=brics
OEA|tipo=organização|fundação=30 de abril de 1948|sede=Washington, Estados Unidos|membros=35 países|descrição=Organização dos Estados Americanos|aliases=oea
OPEP|tipo=organização|fundação=14 de setembro de 1960|sede=Viena, Áustria|descrição=Organização dos Países Exportadores de Petróleo|aliases=opep
Cruz Vermelha|tipo=organização|fundação=1863|sede=Genebra, Suíça|descrição=movimento humanitário fundado por Henry Dunant|aliases=cruz vermelha
Greenpeace|tipo=organização|fundação=1971|sede=Amsterdã, Países Baixos|descrição=organização ambientalista internacional|aliases=greenpeace
Anistia Internacional|tipo=organização|fundação=1961|sede=Londres, Reino Unido|descrição=organização de direitos humanos|aliases=anistia internacional
FIFA|tipo=organização|fundação=21 de maio de 1904|sede=Zurique, Suíça|descrição=federação internacional que organiza o futebol mundial e a Copa do Mundo|aliases=fifa
COI|tipo=organização|fundação=23 de junho de 1894|sede=Lausana, Suíça|descrição=Comitê Olímpico Internacional, organizador dos Jogos Olímpicos|aliases=coi,comitê olímpico internacional,ioc
OIT|tipo=organização|fundação=1919|sede=Genebra, Suíça|descrição=Organização Internacional do Trabalho|aliases=oit
Unicef|tipo=organização|fundação=11 de dezembro de 1946|sede=Nova York, Estados Unidos|descrição=fundo da ONU para a infância|aliases=unicef
Acnur|tipo=organização|fundação=1950|sede=Genebra, Suíça|descrição=agência da ONU para refugiados|aliases=acnur
Interpol|tipo=organização|fundação=1923|sede=Lyon, França|descrição=organização internacional de cooperação policial|aliases=interpol
"""

# --------------------------------------------------------------------- história
HISTORIA = """
Segunda Guerra Mundial|tipo=evento|data=1939 a 1945|local=Europa, Ásia, África e Pacífico|descrição=conflito global iniciado com a invasão da Polônia pela Alemanha em 1º de setembro de 1939 e encerrado em 1945, com cerca de 70 milhões de mortos|aliases=segunda guerra mundial,2ª guerra,guerra de 1939
Primeira Guerra Mundial|tipo=evento|data=1914 a 1918|local=Europa|descrição=conflito iniciado após o assassinato do arquiduque Francisco Ferdinando em Sarajevo, em 28 de junho de 1914|aliases=primeira guerra mundial,1ª guerra,grande guerra
Revolução Francesa|tipo=evento|data=1789 a 1799|local=França|descrição=queda do Antigo Regime com a tomada da Bastilha em 14 de julho de 1789|aliases=revolução francesa,queda da bastilha
Queda do Muro de Berlim|tipo=evento|data=9 de novembro de 1989|local=Berlim, Alemanha|descrição=derrubada do muro que dividia a cidade desde 1961 e símbolo do fim da Guerra Fria|aliases=queda do muro de berlim,muro de berlim
Revolução Russa|tipo=evento|data=1917|local=Rússia|descrição=revolução bolchevique que levou Lênin ao poder e criou a União Soviética em 1922|aliases=revolução russa,revolução de outubro
Guerra Fria|tipo=evento|data=1947 a 1991|local=mundo|descrição=disputa geopolítica entre Estados Unidos e União Soviética, encerrada com a dissolução da URSS|aliases=guerra fria
Queda do Império Romano do Ocidente|tipo=evento|data=476|local=Roma|descrição=deposição de Rômulo Augústulo, marcando o fim da Idade Antiga e o início da Idade Média|aliases=queda do império romano,fim do império romano
Descobrimento da América|tipo=evento|data=12 de outubro de 1492|local=ilha de Guanahani, Bahamas|descrição=Cristóvão Colombo chegou à América a serviço da Espanha|aliases=descobrimento da américa,chegada de colombo,colombo
Independência dos Estados Unidos|tipo=evento|data=4 de julho de 1776|local=Filadélfia|descrição=declaração de independência das 13 colônias britânicas|aliases=independência dos estados unidos,4 de julho
Tomada da Bastilha|tipo=evento|data=14 de julho de 1789|local=Paris|descrição=assalto à fortaleza-prisão que iniciou a Revolução Francesa|aliases=tomada da bastilha,14 de julho,bastilha
Atentados de 11 de setembro|tipo=evento|data=11 de setembro de 2001|local=Nova York e Washington|descrição=ataques da Al-Qaeda que derrubaram as Torres Gêmeas e mataram cerca de 3 mil pessoas|aliases=11 de setembro,onze de setembro,torres gemeas
Acidente nuclear de Chernobyl|tipo=evento|data=26 de abril de 1986|local=Pripyat, Ucrânia (então URSS)|descrição=explosão do reator 4 da usina, o pior acidente nuclear da história|aliases=chernobyl
Holocausto|tipo=evento|data=1941 a 1945|local=Europa ocupada pela Alemanha nazista|descrição=genocídio de cerca de 6 milhões de judeus e de outros grupos pelo regime nazista|aliases=holocausto
Revolução Industrial|tipo=evento|data=século XVIII (a partir de 1760)|local=Inglaterra|descrição=transição da produção artesanal para a mecanizada, com a máquina a vapor|aliases=revolução industrial
Tratado de Tordesilhas|tipo=evento|data=7 de junho de 1494|local=Tordesilhas, Espanha|descrição=acordo entre Portugal e Espanha que dividiu as terras do Novo Mundo|aliases=tratado de tordesilhas
Queda do Muro (Alemanha)|tipo=evento|data=1990|local=Alemanha|descrição=reunificação alemã em 3 de outubro de 1990|aliases=reunificação alemã,reunificacao da alemanha
Renascimento|tipo=movimento|data=séculos XIV a XVII|local=Itália e Europa|descrição=movimento cultural que retomou a arte e a ciência da Antiguidade, com Leonardo, Michelangelo e Rafael|aliases=renascimento,renascença
Iluminismo|tipo=movimento|data=século XVIII|local=Europa|descrição=movimento filosófico que valorizou a razão, com Voltaire, Rousseau e Montesquieu|aliases=iluminismo,ilustração
Idade Média|tipo=período|data=476 a 1453|local=Europa|descrição=período entre a queda de Roma e a tomada de Constantinopla|aliases=idade média,medieval
Idade Antiga|tipo=período|data=4000 a.C. a 476 d.C.|local=Oriente Próximo e Mediterrâneo|descrição=período das primeiras civilizações até a queda de Roma|aliases=idade antiga,antiguidade
"""

# ------------------------------------------------------- demais recordes gerais
GERAIS = """
Cristo Redentor|tipo=monumento|local=Rio de Janeiro|descrição=uma das Sete Maravilhas do Mundo Moderno, eleita em 2007
Torre de Pisa|tipo=monumento|local=Pisa, Itália|descrição=campanário inclinado por causa do solo instável, iniciado em 1173
Big Ben|tipo=monumento|local=Londres, Reino Unido|descrição=torre do relógio do Palácio de Westminster, inaugurada em 1859
Estátua da Liberdade (Nova York)|tipo=monumento|local=Nova York|descrição=presente da França em 1886, símbolo da imigração americana|aliases=liberdade
Colosso de Rodes|tipo=maravilha antiga|local=Rodes, Grécia|descrição=estátua de bronze do deus Hélio, destruída por um terremoto em 226 a.C.
Jardins Suspensos da Babilônia|tipo=maravilha antiga|local=Babilônia, atual Iraque|descrição=uma das Sete Maravilhas do Mundo Antigo, de existência ainda debatida
Templo de Ártemis|tipo=maravilha antiga|local=Éfeso, atual Turquia|descrição=um dos maiores templos da Antiguidade, destruído por incêndio em 356 a.C.
Farol de Alexandria|tipo=maravilha antiga|local=Alexandria, Egito|descrição=torre de mais de 100 metros, destruída por terremotos
Mausoléu de Halicarnasso|tipo=maravilha antiga|local=Bodrum, Turquia|descrição=túmulo monumental do sátrapa Mausolo
Estátua de Zeus em Olímpia|tipo=maravilha antiga|local=Olímpia, Grécia|descrição=escultura de ouro e marfim de Fídias, perdida na Antiguidade
Grande Pirâmide de Gizé|tipo=maravilha antiga|local=Egito|descrição=a única das Sete Maravilhas do Mundo Antigo ainda de pé
"""


def _attrs(linha: str) -> dict:
    nome, *resto = linha.split("|")
    attrs, aliases = {}, []
    for campo in resto:
        if "=" not in campo:
            continue
        chave, valor = campo.split("=", 1)
        if chave.strip() == "aliases":
            aliases = [a.strip() for a in valor.split(",") if a.strip()]
        else:
            attrs[chave.strip()] = valor.strip()
    return {"n": nome.strip(), "al": aliases, "a": attrs}


def main() -> None:
    entidades = []
    for bloco, tipo_default in ((CONTINENTES, "continente"), (RECORDES, "fato"),
                                (ORGANIZACOES, "organização"), (HISTORIA, "evento"),
                                (GERAIS, "monumento")):
        for linha in bloco.strip().splitlines():
            linha = linha.strip()
            if not linha:
                continue
            item = _attrs(linha)
            item["t"] = item["a"].pop("tipo", tipo_default)
            entidades.append(item)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"categoria": "mundo", "entidades": entidades},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(entidades)} entidades")


if __name__ == "__main__":
    main()
