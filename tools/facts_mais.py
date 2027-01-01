"""Gera data/facts/mais.json — literatura brasileira, geologia, esportes, gêneros
musicais, desertos, biomas e fronteiras. Complementa as bases anteriores.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "facts" / "mais.json"

LITERATURA_BR = """
Carlos Drummond de Andrade|tipo=poeta|nacionalidade=Brasil|nascimento=1902|morte=1987|obras=Sentimento do Mundo (1940) e No Meio do Caminho|descrição=poeta mineiro de Itabira, autor de Sentimento do Mundo e do poema No Meio do Caminho, marco do modernismo|aliases=drummond,carlos drummond
Sentimento do Mundo|tipo=obra literária|autor=Carlos Drummond de Andrade|ano=1940|descrição=livro de poemas de Drummond, com o poema No Meio do Caminho|aliases=sentimento do mundo
Castro Alves|tipo=poeta|nacionalidade=Brasil|nascimento=1847|morte=1871|descrição=poeta baiano abolicionista, conhecido como o poeta dos escravos, autor de O Navio Negreiro|aliases=castro alves,poeta dos escravos
O Navio Negreiro|tipo=poema|autor=Castro Alves|ano=1869|descrição=poema abolicionista que denuncia o tráfico de escravizados|aliases=navio negreiro
Gonçalves Dias|tipo=poeta|nacionalidade=Brasil|nascimento=1823|morte=1864|descrição=poeta romântico autor de Canção do Exílio, com o verso "Minha terra tem palmeiras"|aliases=goncalves dias
Canção do Exílio|tipo=poema|autor=Gonçalves Dias|ano=1843|descrição=poema romântico com o verso "Minha terra tem palmeiras, onde canta a sabiá"|aliases=cancao do exilio
Olavo Bilac|tipo=poeta|nacionalidade=Brasil|nascimento=1865|morte=1918|descrição=poeta parnasiano, autor da letra do Hino à Bandeira|aliases=olavo bilac
Manuel Bandeira|tipo=poeta|nacionalidade=Brasil|nascimento=1886|morte=1968|descrição=poeta modernista autor de Vou-me Embora pra Pasárgada|aliases=manuel bandeira
João Cabral de Melo Neto|tipo=poeta|nacionalidade=Brasil|nascimento=1920|morte=1999|descrição=poeta pernambucano autor de Morte e Vida Severina|aliases=joao cabral
Fernando Pessoa|tipo=poeta|nacionalidade=Portugal|nascimento=1888|morte=1935|descrição=poeta português dos heterônimos Álvaro de Campos, Ricardo Reis e Alberto Caeiro|aliases=fernando pessoa,heteronimos
Álvaro de Campos|tipo=heterônimo|autor=Fernando Pessoa|descrição=heterônimo futurista de Fernando Pessoa, autor de Ode Triunfal|aliases=alvaro de campos
Ricardo Reis|tipo=heterônimo|autor=Fernando Pessoa|descrição=heterônimo clássico de Fernando Pessoa, autor de odes|aliases=ricardo reis
Érico Veríssimo|tipo=escritor|nacionalidade=Brasil|nascimento=1905|morte=1975|descrição=escritor gaúcho autor de O Tempo e o Vento|aliases=erico verissimo
O Tempo e o Vento|tipo=obra literária|autor=Érico Veríssimo|ano=1949|descrição=trilogia sobre a formação do Rio Grande do Sul|aliases=tempo e o vento
Lima Barreto|tipo=escritor|nacionalidade=Brasil|nascimento=1881|morte=1922|descrição=autor de Triste Fim de Policarpo Quaresma, crítico do Rio de Janeiro republicano|aliases=lima barreto
Triste Fim de Policarpo Quaresma|tipo=obra literária|autor=Lima Barreto|ano=1915|descrição=romance sobre um nacionalista ingênuo|aliases=policarpo quaresma
José Lins do Rego|tipo=escritor|nacionalidade=Brasil|nascimento=1901|morte=1957|descrição=autor de Menino de Engenho, do ciclo da cana-de-açúcar|aliases=jose lins do rego
Cecília Meireles|tipo=poeta|nacionalidade=Brasil|nascimento=1901|morte=1964|descrição=poeta e educadora autora de Ou Isto ou Aquilo e Romanceiro da Inconfidência|aliases=cecilia meireles
Anita Malfatti|tipo=pintora|nacionalidade=Brasil|nascimento=1889|morte=1964|descrição=pintora modernista de O Homem Amarelo, participante da Semana de 22|aliases=anita malfatti
Di Cavalcanti|tipo=pintor|nacionalidade=Brasil|nascimento=1897|morte=1976|descrição=modernista carioca que retratou a boemia e o samba|aliases=di cavalcanti
Ariano Suassuna|tipo=escritor|nacionalidade=Brasil|nascimento=1927|morte=2014|descrição=autor de O Auto da Compadecida, do movimento armorial|aliases=ariano suassuna
"""

GEOLOGIA = """
Rocha sedimentar|tipo=rocha|descrição=rocha formada pelo acúmulo e compactação de camadas de sedimentos ao longo do tempo, como calcário e arenito|aliases=sedimentar,rochas sedimentares
Rocha ígnea|tipo=rocha|descrição=rocha formada pelo resfriamento do magma ou da lava, como basalto e granito|aliases=magmatica,rochas igneas
Rocha metamórfica|tipo=rocha|descrição=rocha transformada por calor e pressão, como mármore e gnaisse|aliases=metamorfica,rochas metamorficas
Granito|tipo=rocha|descrição=rocha ígnea intrusiva muito usada na construção civil|aliases=granito
Basalto|tipo=rocha|descrição=rocha ígnea extrusiva escura, formada por lava resfriada|aliases=basalto
Calcário|tipo=rocha|descrição=rocha sedimentar de carbonato de cálcio, matéria-prima do cimento|aliases=calcario
Mármore|tipo=rocha|descrição=rocha metamórfica originada do calcário, usada em esculturas|aliases=marmore
Arenito|tipo=rocha|descrição=rocha sedimentar formada por grãos de areia compactados|aliases=arenito
Diamante|tipo=mineral|dureza=10|descrição=mineral mais duro da natureza, nota 10 na escala de Mohs, forma alotrópica do carbono|aliases=diamante
Talco|tipo=mineral|dureza=1|descrição=mineral mais macio, nota 1 na escala de Mohs|aliases=talco
Placa tectônica|tipo=conceito|descrição=blocos da crosta terrestre que se movem e causam terremotos e vulcões|aliases=placa tectonica,tectonica de placas
Terremoto|tipo=fenômeno|descrição=vibração da crosta terrestre medida pela escala Richter, causada pelo movimento de placas|aliases=terremoto,abalo sismico
Tsunami|tipo=fenômeno|descrição=onda gigante provocada por terremotos ou erupções no fundo do mar|aliases=tsunami,maremoto
Crosta terrestre|tipo=camada|descrição=camada mais externa da Terra, onde vivemos, com espessura de 5 a 70 km|aliases=crosta terrestre
Manto|tipo=camada|descrição=camada intermediária da Terra, com magma que alimenta vulcões|aliases=manto terrestre
Núcleo da Terra|tipo=camada|descrição=centro da Terra, com ferro e níquel, e temperatura acima de 5.000 °C|aliases=nucleo da terra
"""

ESPORTES_MAIS = """
James Naismith|tipo=esportista|nacionalidade=Canadá|nascimento=1861|morte=1939|descrição=criador do basquete em 1891, usando cestas de pêssego em Springfield, Estados Unidos|aliases=naismith,criador do basquete
Basquete|tipo=esporte|origem=Estados Unidos|criador=James Naismith|ano=1891|descrição=esporte criado em 1891 por James Naismith, com cinco jogadores por equipe e uma cesta|aliases=basquete,basketball
Futebol|tipo=esporte|origem=Inglaterra|ano=1863|descrição=esporte cujas primeiras regras oficiais surgiram na Inglaterra em 1863, com a Football Association, em Londres|aliases=futebol,football
Regras do futebol|tipo=regra|origem=Inglaterra|ano=1863|descrição=as primeiras regras oficiais do futebol moderno foram escritas na Inglaterra, pela Football Association, fundada em Londres em 1863|aliases=regras do futebol,futebol moderno
Vôlei|tipo=esporte|origem=Estados Unidos|criador=William Morgan|ano=1895|descrição=esporte criado por William Morgan em 1895, com rede e seis jogadores por lado|aliases=volei,volleyball
Pierre de Coubertin|tipo=esportista|nacionalidade=França|nascimento=1863|morte=1937|descrição=idealizador dos Jogos Olímpicos modernos, em 1896|aliases=coubertin
Maratona|tipo=prova|origem=Grécia|distância=42,195 km|descrição=prova de 42,195 km inspirada na corrida de Fidípides de Maratona a Atenas|aliases=maratona
Pelé (esporte)|tipo=futebolista|nacionalidade=Brasil|nascimento=1940|morte=2022|descrição=único tricampeão mundial, eleito Atleta do Século pelo COI|aliases=pele
"""

GEOGRAFIA_MAIS = """
Deserto de Gobi|tipo=deserto|local=entre a China e a Mongólia|área=cerca de 1,3 milhão de km²|descrição=grande deserto frio da Ásia Central, entre a China e a Mongólia, com invernos rigorosos e neve|aliases=gobi,deserto de gobi
Deserto do Atacama (Chile)|tipo=deserto|local=Chile|descrição=deserto não polar mais árido do mundo, no norte do Chile, com áreas sem chuva por décadas|aliases=atacama chile
Deserto da Arábia|tipo=deserto|local=Oriente Médio|área=cerca de 2,3 milhões de km²|descrição=grande deserto de areia que cobre a península Arábica|aliases=deserto da arabia
Deserto do Kalahari|tipo=deserto|local=sul da África|descrição=deserto de savana no Botsuana, Namíbia e África do Sul|aliases=kalahari
Deserto de Sonora|tipo=deserto|local=Estados Unidos e México|descrição=deserto quente do sudoeste norte-americano, com cactos saguaro|aliases=sonora
Fronteiras do Brasil|tipo=fronteira|descrição=o Brasil faz fronteira com 10 países e não faz fronteira com Chile e Equador, os dois únicos da América do Sul fora da lista|aliases=fronteiras do brasil,quais paises nao fazem fronteira com o brasil
Amazônia Legal|tipo=região|local=Brasil|descrição=área de 5 milhões de km² que abrange nove estados brasileiros, onde está a maior floresta tropical do mundo|aliases=amazonia legal
Cerrado (savana)|tipo=bioma|local=Brasil central|descrição=savana brasileira com árvores retorcidas e grande biodiversidade, ameaçada pelo agronegócio|aliases=cerrado savana
Caatinga (sertão)|tipo=bioma|local=sertão nordestino|descrição=bioma de vegetação de espinhos, xerófila, adaptada à seca do sertão nordestino|aliases=caatinga sertao,vegetacao de espinhos
Pantanal (planícies)|tipo=bioma|local=Centro-Oeste do Brasil|descrição=planícies alagadas do Centro-Oeste com enorme diversidade de aves, como tuiuiús e araras|aliases=pantanal planicies,planicies alagadas
Oceano Ártico (frio)|tipo=oceano|local=Polo Norte|descrição=menor e mais frio dos oceanos, coberto de gelo durante quase todo o ano|aliases=artico frio,menor oceano
"""

MUSICA_GENEROS = """
Bossa nova|tipo=gênero musical|origem=Brasil|ano=1958|descrição=estilo musical brasileiro surgido no fim dos anos 1950, que mistura samba com jazz, com João Gilberto e Tom Jobim|aliases=bossa nova
Samba|tipo=gênero musical|origem=Brasil|descrição=gênero musical afro-brasileiro nascido no Rio de Janeiro, com ritmo binário e rodas de percussão|aliases=samba
Choro|tipo=gênero musical|origem=Brasil|descrição=gênero instrumental brasileiro do século XIX, com flauta, cavaquinho e violão|aliases=choro,chorinho
Frevo|tipo=gênero musical|origem=Pernambuco|descrição=ritmo de carnaval pernambucano com passos acrobáticos, Patrimônio da Humanidade|aliases=frevo
Maracatu|tipo=gênero musical|origem=Pernambuco|descrição=ritmo afro-brasileiro de cortejo carnavalesco, com tambores e personagens|aliases=maracatu
Axé|tipo=gênero musical|origem=Bahia|descrição=ritmo baiano de carnaval, com percussão e coreografia|aliases=axe
Forró|tipo=gênero musical|origem=Nordeste do Brasil|descrição=ritmo nordestino de dança, com sanfona, zabumba e triângulo, de Luiz Gonzaga ao pé-de-serra|aliases=forro,forro pe de serra
MPB|tipo=gênero musical|origem=Brasil|ano=1965|descrição=música popular brasileira, surgida nos festivais dos anos 1960 com Chico Buarque e Elis Regina|aliases=mpb,musica popular brasileira
Tropicália|tipo=movimento|origem=Brasil|ano=1967|descrição=movimento musical e cultural de Caetano Veloso e Gilberto Gil, com o disco Tropicália|aliases=tropicalismo,tropicalia
Rock brasileiro|tipo=gênero musical|origem=Brasil|ano=1982|descrição=rock nacional dos anos 1980, com Legião Urbana, Titãs e Barão Vermelho|aliases=rock nacional,br rock
Jazz|tipo=gênero musical|origem=Estados Unidos|descrição=gênero afro-americano de improvisação, nascido em Nova Orleans|aliases=jazz
Rock|tipo=gênero musical|origem=Estados Unidos|ano=1950|descrição=gênero nascido do blues e do country nos anos 1950, com Elvis Presley|aliases=rock and roll,rock'n'roll
Reggae|tipo=gênero musical|origem=Jamaica|ano=1960|descrição=gênero jamaicano de ritmo sincopado, com Bob Marley|aliases=reggae
Hip hop|tipo=gênero musical|origem=Estados Unidos|ano=1970|descrição=cultura musical nascida no Bronx, com rap, DJ e breakdance|aliases=hip hop,rap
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
    for bloco, tipo in ((LITERATURA_BR, "literatura"), (GEOLOGIA, "geologia"),
                        (ESPORTES_MAIS, "esporte"), (GEOGRAFIA_MAIS, "geografia"),
                        (MUSICA_GENEROS, "música")):
        for linha in bloco.strip().splitlines():
            linha = linha.strip()
            if not linha:
                continue
            item = _attrs(linha)
            item["t"] = item["a"].pop("tipo", tipo)
            entidades.append(item)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"categoria": "mais", "entidades": entidades},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(entidades)} entidades")


if __name__ == "__main__":
    main()
