"""Gera data/facts/pessoas.json — presidentes, cientistas e figuras históricas."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "facts" / "pessoas.json"

# nome|mandato|número|partido/observação
PRESIDENTES_BR = """
Deodoro da Fonseca|1889-1891|1|militar, primeiro presidente do Brasil
Floriano Peixoto|1891-1894|2|militar, consolidou a República
Prudente de Morais|1894-1898|3|primeiro presidente civil
Campos Sales|1898-1902|4|política dos governadores
Rodrigues Alves|1902-1906|5|reforma sanitária do Rio de Janeiro
Afonso Pena|1906-1909|6|morreu no cargo
Nilo Peçanha|1909-1910|7|assumiu com a morte de Afonso Pena
Hermes da Fonseca|1910-1914|8|militar
Venceslau Brás|1914-1918|9|governou durante a Primeira Guerra
Epitácio Pessoa|1919-1922|10|representou o Brasil em Versalhes
Artur Bernardes|1922-1926|11|governo marcado pelo tenentismo
Washington Luís|1926-1930|12|deposto pela Revolução de 1930
Getúlio Vargas|1930-1945|13|Revolução de 1930, Estado Novo e criação da CLT
Eurico Gaspar Dutra|1946-1951|14|militar, governo do Plano SALTE
Getúlio Vargas (2º mandato)|1951-1954|15|voltou pelo voto e se suicidou no cargo
Juscelino Kubitschek|1956-1961|16|construiu Brasília, com o plano de metas "50 anos em 5"
Jânio Quadros|1961|17|renunciou após sete meses
João Goulart|1961-1964|18|deposto pelo golpe militar de 1964
Castelo Branco|1964-1967|19|primeiro presidente do regime militar
Costa e Silva|1967-1969|20|AI-5 em 1968
Emílio Médici|1969-1974|21|anos de chumbo e milagre econômico
Ernesto Geisel|1974-1979|22|início da abertura política
João Figueiredo|1979-1985|23|último presidente militar
José Sarney|1985-1990|24|primeiro civil após a ditadura, Constituição de 1988
Fernando Collor|1990-1992|25|primeiro presidente eleito por voto direto após 1960, sofreu impeachment
Itamar Franco|1992-1995|26|Plano Real
Fernando Henrique Cardoso|1995-2003|27|Plano Real e estabilização econômica
Luiz Inácio Lula da Silva|2003-2011|28|operário e sindicalista, criou o Bolsa Família
Dilma Rousseff|2011-2016|29|primeira mulher presidenta, sofreu impeachment
Michel Temer|2016-2019|30|assumiu após o impeachment de Dilma
Jair Bolsonaro|2019-2023|31|militar e deputado por 27 anos
Luiz Inácio Lula da Silva (3º mandato)|2023-atual|32|voltou ao poder em 2023
"""

PRESIDENTES_EUA = """
George Washington|1789-1797|1|primeiro presidente e herói da independência
John Adams|1797-1801|2|federalista
Thomas Jefferson|1801-1809|3|autor da Declaração de Independência
James Madison|1809-1817|4|pai da Constituição
James Monroe|1817-1825|5|Doutrina Monroe
John Quincy Adams|1825-1829|6|filho de John Adams
Andrew Jackson|1829-1837|7|herói da batalha de Nova Orleans
Abraham Lincoln|1861-1865|16|preservou a União e aboliu a escravidão, assassinado em 1865
Ulysses Grant|1869-1877|18|general da Guerra Civil
Theodore Roosevelt|1901-1909|26|corrida do Big Stick e Canal do Panamá
Woodrow Wilson|1913-1921|28|liderou a criação da Liga das Nações
Franklin D. Roosevelt|1933-1945|32|New Deal e Segunda Guerra Mundial, único eleito quatro vezes
Harry Truman|1945-1953|33|decidiu os bombardeios de Hiroshima e Nagasaki
Dwight Eisenhower|1953-1961|34|general da Segunda Guerra
John F. Kennedy|1961-1963|35|crise dos mísseis e corrida espacial, assassinado em Dallas
Lyndon Johnson|1963-1969|36|programa Great Society e guerra do Vietnã
Richard Nixon|1969-1974|37|renunciou por causa do escândalo Watergate
Jimmy Carter|1977-1981|39|acordos de Camp David
Ronald Reagan|1981-1989|40|final da Guerra Fria
George H. W. Bush|1989-1993|41|Guerra do Golfo
Bill Clinton|1993-2001|42|boom econômico dos anos 1990
George W. Bush|2001-2009|43|guerra ao terror após o 11 de setembro
Barack Obama|2009-2017|44|primeiro presidente negro dos Estados Unidos
Donald Trump|2017-2021|45|empresário e apresentador de TV
Joe Biden|2021-2025|46|ex-vice de Obama
Donald Trump (2º mandato)|2025-atual|47|voltou ao poder em 2025
"""

FIGURAS = """
Albert Einstein|tipo=cientista|nacionalidade=Alemanha (naturalizado americano)|nascimento=1879|morte=1955|descrição=físico da relatividade e do E=mc², Nobel de Física de 1921|aliases=einstein
Isaac Newton|tipo=cientista|nacionalidade=Inglaterra|nascimento=1643|morte=1727|descrição=formulou as leis do movimento e a lei da gravitação universal, inspirado pela queda de uma maçã|aliases=newton
Charles Darwin|tipo=cientista|nacionalidade=Inglaterra|nascimento=1809|morte=1882|descrição=naturalista da teoria da evolução por seleção natural|aliases=darwin
Marie Curie|tipo=cientista|nacionalidade=Polônia (naturalizada francesa)|nascimento=1867|morte=1934|descrição=primeira mulher a ganhar um Prêmio Nobel (Física em 1903) e primeira pessoa com dois Nobéis em áreas diferentes (Química em 1911), descobriu o polônio e o rádio|aliases=marie curie,madame curie
Galileu Galilei|tipo=cientista|nacionalidade=Itália|nascimento=1564|morte=1642|descrição=aperfeiçoou o telescópio e defendeu o heliocentrismo|aliases=galileu,galileo
Nicolau Copérnico|tipo=cientista|nacionalidade=Polônia|nascimento=1473|morte=1543|descrição=propôs o modelo heliocêntrico do Sistema Solar|aliases=copernico,copérnico
Nikola Tesla|tipo=cientista|nacionalidade=Sérvia (naturalizado americano)|nascimento=1856|morte=1943|descrição=pioneiro da corrente alternada e do motor de indução|aliases=tesla
Stephen Hawking|tipo=cientista|nacionalidade=Inglaterra|nascimento=1942|morte=2018|descrição=físico dos buracos negros e autor de Uma Breve História do Tempo|aliases=hawking
Alan Turing|tipo=cientista|nacionalidade=Inglaterra|nascimento=1912|morte=1954|descrição=pai da computação e decifrador do código Enigma na Segunda Guerra|aliases=turing
Ada Lovelace|tipo=cientista|nacionalidade=Inglaterra|nascimento=1815|morte=1852|descrição=primeira programadora, escreveu o primeiro algoritmo para a máquina analítica|aliases=ada lovelace
Grace Hopper|tipo=cientista|nacionalidade=Estados Unidos|nascimento=1906|morte=1992|descrição=criadora do compilador e precursora do COBOL|aliases=grace hopper
Rosalind Franklin|tipo=cientista|nacionalidade=Inglaterra|nascimento=1920|morte=1958|descrição=obteve a fotografia 51 que revelou a estrutura do DNA|aliases=rosalind franklin
Katherine Johnson|tipo=cientista|nacionalidade=Estados Unidos|nascimento=1918|morte=2020|descrição=matemática da NASA que calculou trajetórias das missões Mercury e Apollo|aliases=katherine johnson
Santos Dumont|tipo=inventor|nacionalidade=Brasil|nascimento=1873|morte=1932|descrição=pioneiro da aviação, voou com o 14-Bis em Paris em 1906|aliases=santos=dumont,santos dumont
Oswaldo Cruz|tipo=médico|nacionalidade=Brasil|nascimento=1872|morte=1917|descrição=combateu a febre amarela e a varíola no Rio de Janeiro|aliases=oswaldo cruz
Carlos Chagas|tipo=médico|nacionalidade=Brasil|nascimento=1879|morte=1934|descrição=descobriu a doença de Chagas e seu vetor, o barbeiro|aliases=carlos chagas
Vital Brazil|tipo=médico|nacionalidade=Brasil|nascimento=1865|morte=1950|descrição=criador do soro antiofídico no Instituto Butantan|aliases=vital brazil
Paulo Freire|tipo=educador|nacionalidade=Brasil|nascimento=1921|morte=1997|descrição=autor de Pedagogia do Oprimido, patrono da educação brasileira|aliases=paulo freire
Machado de Assis|tipo=escritor|nacionalidade=Brasil|nascimento=1839|morte=1908|descrição=maior escritor brasileiro, fundador da Academia Brasileira de Letras|aliases=machado de assis
João Guimarães Rosa|tipo=escritor|nacionalidade=Brasil|nascimento=1908|morte=1967|descrição=autor de Grande Sertão: Veredas e inovador da linguagem literária|aliases=guimaraes rosa
Clarice Lispector|tipo=escritora|nacionalidade=Brasil (nascida na Ucrânia)|nascimento=1920|morte=1977|descrição=autora de A Hora da Estrela e A Paixão Segundo G.H.|aliases=clarice lispector
Jorge Amado|tipo=escritor|nacionalidade=Brasil|nascimento=1912|morte=2001|descrição=autor de Gabriela, Cravo e Canela e Capitães da Areia|aliases=jorge amado
Graciliano Ramos|tipo=escritor|nacionalidade=Brasil|nascimento=1892|morte=1953|descrição=autor de Vidas Secas e São Bernardo|aliases=graciliano ramos
Tarsila do Amaral|tipo=pintora|nacionalidade=Brasil|nascimento=1886|morte=1973|descrição=pintora modernista do Abaporu, ícone da Semana de 22|aliases=tarsila do amaral,tarsila
Cândido Portinari|tipo=pintor|nacionalidade=Brasil|nascimento=1903|morte=1962|descrição=pintor de Retirantes e dos painéis Guerra e Paz da ONU|aliases=portinari,candido portinari
Leonardo da Vinci|tipo=artista|nacionalidade=Itália|nascimento=1452|morte=1519|descrição=gênio do Renascimento, autor da Mona Lisa e da Última Ceia|aliases=leonardo da vinci,da vinci
Michelangelo|tipo=artista|nacionalidade=Itália|nascimento=1475|morte=1564|descrição=escultor do Davi e pintor do teto da Capela Sistina|aliases=michelangelo
Pablo Picasso|tipo=artista|nacionalidade=Espanha|nascimento=1881|morte=1973|descrição=criador do cubismo e autor de Guernica|aliases=picasso
Vincent van Gogh|tipo=artista|nacionalidade=Países Baixos|nascimento=1853|morte=1890|descrição=pós-impressionista autor de Noite Estrelada e dos Girassóis|aliases=van gogh
William Shakespeare|tipo=escritor|nacionalidade=Inglaterra|nascimento=1564|morte=1616|descrição=dramaturgo de Romeu e Julieta, Hamlet e Macbeth|aliases=shakespeare
Ludwig van Beethoven|tipo=músico|nacionalidade=Alemanha|nascimento=1770|morte=1827|descrição=compositor da Nona Sinfonia, compôs mesmo surdo|aliases=beethoven
Nelson Mandela|tipo=político|nacionalidade=África do Sul|nascimento=1918|morte=2013|descrição=líder contra o apartheid e primeiro presidente negro da África do Sul, Nobel da Paz de 1993|aliases=mandela,nelson mandela
Mahatma Gandhi|tipo=político|nacionalidade=Índia|nascimento=1869|morte=1948|descrição=líder da independência indiana pela não violência|aliases=gandhi
Martin Luther King|tipo=ativista|nacionalidade=Estados Unidos|nascimento=1929|morte=1968|descrição=líder dos direitos civis, autor de "I Have a Dream", Nobel da Paz de 1964|aliases=martin luther king,luther king,king
Malala Yousafzai|tipo=ativista|nacionalidade=Paquistão|nascimento=1997|descrição=mais jovem Nobel da Paz (2014), defensora da educação de meninas|aliases=malala
Winston Churchill|tipo=político|nacionalidade=Reino Unido|nascimento=1874|morte=1965|descrição=primeiro-ministro britânico na Segunda Guerra Mundial|aliases=churchill
Napoleão Bonaparte|tipo=político|nacionalidade=França (nascido na Córsega)|nascimento=1769|morte=1821|descrição=imperador francês e autor do Código Civil, derrotado em Waterloo em 1815|aliases=napoleao,napoleão bonaparte
Júlio César|tipo=político|nacionalidade=Roma Antiga|nascimento=100 a.C.|morte=44 a.C.|descrição=general e ditador romano, assassinado no Senado nos idos de março|aliases=julio cesar,júlio césar
Cleópatra|tipo=rainha|nacionalidade=Egito Ptolomaico|nascimento=69 a.C.|morte=30 a.C.|descrição=última faraó do Egito, aliada de Júlio César e Marco Antônio|aliases=cleopatra
Alexandre o Grande|tipo=rei|nacionalidade=Macedônia|nascimento=356 a.C.|morte=323 a.C.|descrição=criou um império que ia da Grécia à Índia|aliases=alexandre o grande
Elizabeth II|tipo=rainha|nacionalidade=Reino Unido|nascimento=1926|morte=2022|descrição=rainha por 70 anos, o reinado mais longo da história britânica|aliases=elizabeth ii,rainha elizabeth
Dom Pedro I|tipo=imperador|nacionalidade=Portugal e Brasil|nascimento=1798|morte=1834|descrição=proclamou a independência do Brasil em 1822 e foi o primeiro imperador|aliases=dom pedro i,pedro i
Dom Pedro II|tipo=imperador|nacionalidade=Brasil|nascimento=1825|morte=1891|descrição=segundo e último imperador do Brasil, reinou por 58 anos|aliases=dom pedro ii,pedro ii
Princesa Isabel|tipo=princesa|nacionalidade=Brasil|nascimento=1846|morte=1921|descrição=assinou a Lei Áurea em 1888, abolindo a escravidão|aliases=princesa isabel,isabel
Tiradentes|tipo=ativista|nacionalidade=Brasil|nascimento=1746|morte=1792|descrição=líder da Inconfidência Mineira, enforcado em 21 de abril de 1792|aliases=tiradentes,joaquim josé da silva xavier
Zumbi dos Palmares|tipo=ativista|nacionalidade=Brasil|nascimento=1655|morte=1695|descrição=líder do Quilombo dos Palmares, símbolo da resistência negra|aliases=zumbi,zumbi dos palmares
Chico Mendes|tipo=ativista|nacionalidade=Brasil|nascimento=1944|morte=1988|descrição=seringueiro e líder sindical assassinado no Acre, defensor da floresta|aliases=chico mendes
Steve Jobs|tipo=empresário|nacionalidade=Estados Unidos|nascimento=1955|morte=2011|descrição=cofundador da Apple, criador do iPhone e do Mac|aliases=steve jobs,jobs
Bill Gates|tipo=empresário|nacionalidade=Estados Unidos|nascimento=1955|descrição=cofundador da Microsoft e filantropo|aliases=bill gates
Elon Musk|tipo=empresário|nacionalidade=África do Sul (naturalizado americano)|nascimento=1971|descrição=fundador da SpaceX e CEO da Tesla, dono do X|aliases=elon musk,musk
Jeff Bezos|tipo=empresário|nacionalidade=Estados Unidos|nascimento=1964|descrição=fundador da Amazon|aliases=bezos,jeff bezos
Mark Zuckerberg|tipo=empresário|nacionalidade=Estados Unidos|nascimento=1984|descrição=cofundador do Facebook, hoje Meta|aliases=zuckerberg,mark zuckerberg
Tim Berners-Lee|tipo=cientista|nacionalidade=Inglaterra|nascimento=1955|descrição=inventor da World Wide Web em 1989|aliases=tim berners-lee,berners-lee
Linus Torvalds|tipo=programador|nacionalidade=Finlândia (naturalizado americano)|nascimento=1969|descrição=criador do kernel Linux e do Git|aliases=linus torvalds,torvalds
Guido van Rossum|tipo=programador|nacionalidade=Países Baixos|nascimento=1956|descrição=criador da linguagem Python|aliases=guido van rossum
Dennis Ritchie|tipo=programador|nacionalidade=Estados Unidos|nascimento=1941|morte=2011|descrição=criador da linguagem C e coautor do Unix|aliases=dennis ritchie
Alexander Fleming|tipo=cientista|nacionalidade=Escócia|nascimento=1881|morte=1955|descrição=descobriu a penicilina em 1928, Nobel de Medicina de 1945|aliases=fleming,alexander fleming
Edward Jenner|tipo=médico|nacionalidade=Inglaterra|nascimento=1749|morte=1823|descrição=criou a primeira vacina, contra a varíola, em 1796|aliases=jenner,edward jenner
Jonas Salk|tipo=médico|nacionalidade=Estados Unidos|nascimento=1914|morte=1995|descrição=desenvolveu a vacina contra a poliomielite em 1955|aliases=jonas salk,salk
Irmãos Wright|tipo=inventores|nacionalidade=Estados Unidos|nascimento=1867 e 1871|morte=1912 e 1948|descrição=Orville e Wilbur Wright realizaram o primeiro voo motorizado em 1903|aliases=irmaos wright,wright
Gutenberg|tipo=inventor|nacionalidade=Alemanha|nascimento=1400 (aprox.)|morte=1468|descrição=inventou a imprensa de tipos móveis por volta de 1450|aliases=gutenberg,johannes gutenberg
Karl Benz|tipo=inventor|nacionalidade=Alemanha|nascimento=1844|morte=1929|descrição=construiu o primeiro automóvel com motor a combustão em 1886|aliases=karl benz,benz
Guglielmo Marconi|tipo=inventor|nacionalidade=Itália|nascimento=1874|morte=1937|descrição=pioneiro do rádio, Nobel de Física de 1909|aliases=marconi
Alexander Graham Bell|tipo=inventor|nacionalidade=Escócia (naturalizado americano)|nascimento=1847|morte=1922|descrição=patenteou o telefone em 1876|aliases=graham bell,bell
Thomas Edison|tipo=inventor|nacionalidade=Estados Unidos|nascimento=1847|morte=1931|descrição=desenvolveu a lâmpada incandescente comercial e o fonógrafo|aliases=edison,thomas edison
James Watson e Francis Crick|tipo=cientistas|nacionalidade=Estados Unidos e Inglaterra|nascimento=1928 e 1916|descrição=propuseram a dupla hélice do DNA em 1953, com dados de Rosalind Franklin|aliases=watson e crick,watson,crick
Dmitri Mendeleiev|tipo=cientista|nacionalidade=Rússia|nascimento=1834|morte=1907|descrição=criou a tabela periódica dos elementos em 1869|aliases=mendeleiev,mendeleev
Sigmund Freud|tipo=psicanalista|nacionalidade=Áustria|nascimento=1856|morte=1939|descrição=pai da psicanálise e do inconsciente|aliases=freud
Karl Marx|tipo=filósofo|nacionalidade=Alemanha|nascimento=1818|morte=1883|descrição=autor de O Capital e do Manifesto Comunista, com Engels|aliases=marx,karl marx
Friedrich Nietzsche|tipo=filósofo|nacionalidade=Alemanha|nascimento=1844|morte=1900|descrição=autor de Assim Falou Zaratustra e da ideia do super-homem|aliases=nietzsche
Immanuel Kant|tipo=filósofo|nacionalidade=Prússia|nascimento=1724|morte=1804|descrição=autor das Críticas da Razão Pura e Prática|aliases=kant
Platão|tipo=filósofo|nacionalidade=Grécia Antiga|nascimento=427 a.C.|morte=347 a.C.|descrição=discípulo de Sócrates e mestre de Aristóteles, fundador da Academia|aliases=platao
Aristóteles|tipo=filósofo|nacionalidade=Grécia Antiga|nascimento=384 a.C.|morte=322 a.C.|descrição=filósofo da lógica e da ética, tutor de Alexandre o Grande|aliases=aristoteles
Sócrates|tipo=filósofo|nacionalidade=Grécia Antiga|nascimento=470 a.C.|morte=399 a.C.|descrição=filósofo do diálogo e da maiêutica, condenado a beber cicuta|aliases=socrates
Pitágoras|tipo=matemático|nacionalidade=Grécia Antiga|nascimento=570 a.C.|morte=495 a.C.|descrição=autor do teorema das relações métricas no triângulo retângulo|aliases=pitagoras
Arquimedes|tipo=matemático|nacionalidade=Siracusa|nascimento=287 a.C.|morte=212 a.C.|descrição=formulou o princípio do empuxo e a alavanca|aliases=arquimedes
"""


def _pessoa(nome: str, attrs: dict, tipo: str, aliases=None) -> dict:
    return {"n": nome, "t": tipo, "al": aliases or [], "a": attrs}


def main() -> None:
    entidades = []
    for linha in PRESIDENTES_BR.strip().splitlines():
        nome, mandato, numero, nota = [p.strip() for p in linha.split("|")]
        entidades.append(_pessoa(nome, {
            "cargo": "presidente do Brasil", "mandato": mandato,
            "numero": numero, "nota": nota}, "presidente do Brasil"))
    for linha in PRESIDENTES_EUA.strip().splitlines():
        nome, mandato, numero, nota = [p.strip() for p in linha.split("|")]
        entidades.append(_pessoa(nome, {
            "cargo": "presidente dos Estados Unidos", "mandato": mandato,
            "numero": numero, "nota": nota}, "presidente dos Estados Unidos"))
    for linha in FIGURAS.strip().splitlines():
        linha = linha.strip()
        if not linha:
            continue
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
        tipo = attrs.pop("tipo", "personalidade")
        # corrige separador estranho em aliases
        aliases = [a.replace("=", " ") for a in aliases]
        entidades.append(_pessoa(nome.strip(), attrs, tipo, aliases))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"categoria": "pessoas", "entidades": entidades},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(entidades)} entidades")


if __name__ == "__main__":
    main()
