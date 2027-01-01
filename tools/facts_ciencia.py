"""Gera data/facts/ciencia.json — elementos químicos, descobertas, tecnologia, astronomia."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "facts" / "ciencia.json"

ELEMENTOS = """
Hidrogênio|H|1
Hélio|He|2
Lítio|Li|3
Berílio|Be|4
Boro|B|5
Carbono|C|6
Nitrogênio|N|7
Oxigênio|O|8
Flúor|F|9
Neônio|Ne|10
Sódio|Na|11
Magnésio|Mg|12
Alumínio|Al|13
Silício|Si|14
Fósforo|P|15
Enxofre|S|16
Cloro|Cl|17
Argônio|Ar|18
Potássio|K|19
Cálcio|Ca|20
Escândio|Sc|21
Titânio|Ti|22
Vanádio|V|23
Cromo|Cr|24
Manganês|Mn|25
Ferro|Fe|26
Cobalto|Co|27
Níquel|Ni|28
Cobre|Cu|29
Zinco|Zn|30
Gálio|Ga|31
Germânio|Ge|32
Arsênio|As|33
Selênio|Se|34
Bromo|Br|35
Criptônio|Kr|36
Rubídio|Rb|37
Estrôncio|Sr|38
Ítrio|Y|39
Zircônio|Zr|40
Nióbio|Nb|41
Molibdênio|Mo|42
Tecnécio|Tc|43
Rutênio|Ru|44
Ródio|Rh|45
Paládio|Pd|46
Prata|Ag|47
Cádmio|Cd|48
Índio|In|49
Estanho|Sn|50
Antimônio|Sb|51
Telúrio|Te|52
Iodo|I|53
Xenônio|Xe|54
Césio|Cs|55
Bário|Ba|56
Lantânio|La|57
Cério|Ce|58
Praseodímio|Pr|59
Neodímio|Nd|60
Promécio|Pm|61
Samário|Sm|62
Európio|Eu|63
Gadolínio|Gd|64
Térbio|Tb|65
Disprósio|Dy|66
Hólmio|Ho|67
Érbio|Er|68
Túlio|Tm|69
Itérbio|Yb|70
Lutécio|Lu|71
Háfnio|Hf|72
Tântalo|Ta|73
Tungstênio|W|74
Rênio|Re|75
Ósmio|Os|76
Irídio|Ir|77
Platina|Pt|78
Ouro|Au|79
Mercúrio|Hg|80
Tálio|Tl|81
Chumbo|Pb|82
Bismuto|Bi|83
Polônio|Po|84
Astato|At|85
Radônio|Rn|86
Frâncio|Fr|87
Rádio|Ra|88
Actínio|Ac|89
Tório|Th|90
Protactínio|Pa|91
Urânio|U|92
Netúnio|Np|93
Plutônio|Pu|94
Amerício|Am|95
Cúrio|Cm|96
Berquélio|Bk|97
Califórnio|Cf|98
Einstênio|Es|99
Férmio|Fm|100
Mendelévio|Md|101
Nobélio|No|102
Laurêncio|Lr|103
Rutherfórdio|Rf|104
Dúbnio|Db|105
Seabórgio|Sg|106
Bóhrio|Bh|107
Hássio|Hs|108
Meitnério|Mt|109
Darmstádtio|Ds|110
Roentgênio|Rg|111
Copernício|Cn|112
Nihônio|Nh|113
Fleróvio|Fl|114
Moscóvio|Mc|115
Livermório|Lv|116
Tennesso|Ts|117
Oganessônio|Og|118
"""

DESCOBERTAS = """
Lei da gravitação universal|tipo=lei|autor=Isaac Newton|ano=1687|descrição=descrita na obra Principia, explica a queda dos corpos e as órbitas planetárias|aliases=gravidade,lei da gravidade,gravitação universal,teoria da gravitação universal,teoria da gravidade
Teoria da relatividade|tipo=teoria|autor=Albert Einstein|ano=1905 (restrita) e 1915 (geral)|descrição=revolucionou a noção de espaço, tempo e gravidade|aliases=relatividade,relatividade geral
Evolução das espécies|tipo=teoria|autor=Charles Darwin|ano=1859|descrição=apresentada em A Origem das Espécies, com seleção natural|aliases=evolução,darwinismo,seleção natural
Penicilina|tipo=descoberta|autor=Alexander Fleming|ano=1928|descrição=primeiro antibiótico, base da medicina moderna|aliases=penicilina,antibiótico
Vacina|tipo=descoberta|autor=Edward Jenner|ano=1796|descrição=primeira vacinação contra a varíola, com o vírus da varíola bovina|aliases=vacina,vacinação
Estrutura do DNA|tipo=descoberta|autor=James Watson, Francis Crick, Rosalind Franklin e Maurice Wilkins|ano=1953|descrição=dupla hélice com pares de bases adenina-timina e citosina-guanina|aliases=dna,dupla hélice
Tabela periódica|tipo=descoberta|autor=Dmitri Mendeleiev|ano=1869|descrição=organização dos elementos por massa e propriedades, prevendo elementos ainda desconhecidos|aliases=tabela periódica,tabela periodica
Radioatividade|tipo=descoberta|autor=Henri Becquerel, Marie Curie e Pierre Curie|ano=1896 a 1898|descrição=emissão espontânea de radiação por núcleos instáveis; Marie Curie isolou o polônio e o rádio|aliases=radioatividade,polônio,rádio
Fissão nuclear|tipo=descoberta|autor=Otto Hahn e Lise Meitner|ano=1938|descrição=divisão do núcleo atômico, base da energia nuclear|aliases=fissão nuclear,fissao nuclear
Teoria do Big Bang|tipo=teoria|autor=Georges Lemaître (1927) e Edwin Hubble (1929)|ano=1927 a 1929|descrição=expansão do universo a partir de um estado denso e quente|aliases=big bang,grande explosão
Buraco negro|tipo=teoria|autor=previsto pela relatividade geral, imagem obtida em 2019|ano=2019 (primeira imagem)|descrição=região do espaço com gravidade tão intensa que nada escapa, nem a luz; primeira imagem do Event Horizon Telescope|aliases=buracos negros,buracos negros
Velocidade da luz|tipo=constante|valor=299.792.458 m/s (cerca de 300 mil km/s)|descrição=limite de velocidade do universo, denotada por c|aliases=velocidade da luz,c
Ponto de ebulição da água|tipo=constante|valor=100 °C ao nível do mar (212 °F)|descrição=passagem da água do estado líquido ao gasoso|aliases=ebulição da água,fervura da água
Ponto de congelamento da água|tipo=constante|valor=0 °C ao nível do mar (32 °F)|descrição=passagem da água do estado líquido ao sólido|aliases=congelamento da água
Zero absoluto|tipo=constante|valor=-273,15 °C ou 0 K|descrição=temperatura teórica em que a agitação térmica é mínima|aliases=zero absoluto
Número de Avogadro|tipo=constante|valor=6,022 × 10²³ por mol|descrição=quantidade de partículas em um mol de substância|aliases=avogadro,constante de avogadro
Fotossíntese|tipo=processo|autor=descrita por Jan Ingenhousz|ano=1779|descrição=conversão de luz, água e gás carbônico em glicose e oxigênio, feita por clorofila|aliases=fotossíntese,fotossintese
Célula|tipo=descoberta|autor=Robert Hooke|ano=1665|descrição=unidade básica da vida, observada pela primeira vez em cortiça|aliases=célula,celula
Circulação sanguínea|tipo=descoberta|autor=William Harvey|ano=1628|descrição=o sangue circula pelo corpo impulsionado pelo coração|aliases=circulação sanguínea,circulacao
Vacina da poliomielite|tipo=descoberta|autor=Jonas Salk|ano=1955|descrição=vacina injetável contra a poliomielite|aliases=poliomielite,salk
Insulina|tipo=descoberta|autor=Frederick Banting e Charles Best|ano=1921|descrição=hormônio que regula a glicose, usado no tratamento da diabetes|aliases=insulina
Anestesia|tipo=descoberta|autor=William Morton|ano=1846|descrição=uso do éter para cirurgias sem dor|aliases=anestesia
Raio X|tipo=descoberta|autor=Wilhelm Röntgen|ano=1895|descrição=radiação capaz de atravessar tecidos, usada em diagnóstico|aliases=raio x,raios x
Eletricidade (indução)|tipo=descoberta|autor=Michael Faraday|ano=1831|descrição=conversão de magnetismo em eletricidade, base dos geradores|aliases=indução eletromagnética,eletromagnetismo
Eletricidade atmosférica|tipo=descoberta|autor=Benjamin Franklin|ano=1752|descrição=experimento com pipa que mostrou que o raio é eletricidade|aliases=para-raios,raio
Imprensa de tipos móveis|tipo=invenção|autor=Johannes Gutenberg|ano=1450|descrição=revolucionou a difusão de livros na Europa|aliases=imprensa,gutenberg
Telescópio|tipo=invenção|autor=Hans Lippershey (1608), aperfeiçoado por Galileu|ano=1608|descrição=instrumento que ampliou a observação astronômica|aliases=telescópio,telescopio
Microscópio|tipo=invenção|autor=Zacharias Janssen|ano=1590|descrição=permitiu observar o mundo microscópico|aliases=microscópio
Bússola|tipo=invenção|autor=China antiga|ano=século XI|descrição=orientação pelo campo magnético da Terra, essencial às navegações|aliases=bússola,bussola
Prensa (rotativa)|tipo=invenção|autor=Richard March Hoe|ano=1843|descrição=permitiu imprimir jornais em grande escala|aliases=prensa rotativa
Lâmpada incandescente|tipo=invenção|autor=Thomas Edison (versão comercial)|ano=1879|descrição=iluminação elétrica doméstica|aliases=lâmpada,lampada incandescente
Telefone|tipo=invenção|autor=Alexander Graham Bell|ano=1876|descrição=transmissão de voz por fios|aliases=telefone
Rádio|tipo=invenção|autor=Guglielmo Marconi|ano=1895|descrição=transmissão de sinais por ondas eletromagnéticas|aliases=rádio,radio
Televisão|tipo=invenção|autor=John Logie Baird (primeira demonstração)|ano=1926|descrição=transmissão de imagens em movimento|aliases=televisão,televisao,tv
Avião|tipo=invenção|autor=Irmãos Wright|ano=1903|descrição=primeiro voo motorizado e controlado, em Kitty Hawk; Santos Dumont voou o 14-Bis em 1906|aliases=avião,aviao,14-bis,santos dumont
Automóvel|tipo=invenção|autor=Karl Benz|ano=1886|descrição=primeiro carro com motor a combustão interna|aliases=carro,automóvel,automovel
Computador eletrônico ENIAC|tipo=invenção|autor=John Mauchly e J. Presper Eckert|ano=1946|descrição=primeiro computador eletrônico de grande porte, com válvulas|aliases=eniac,primeiro computador
Transistor|tipo=invenção|autor=John Bardeen, Walter Brattain e William Shockley|ano=1947|descrição=dispositivo que substituiu as válvulas e fundou a eletrônica moderna|aliases=transistor
Circuito integrado|tipo=invenção|autor=Jack Kilby e Robert Noyce|ano=1958|descrição=base dos chips e microprocessadores|aliases=chip,circuito integrado
World Wide Web|tipo=invenção|autor=Tim Berners-Lee|ano=1989|descrição=sistema de hipertexto sobre a internet, no CERN|aliases=www,web,world wide web
Internet (ARPANET)|tipo=invenção|autor=ARPA, projeto do governo dos Estados Unidos|ano=1969|descrição=primeira rede de pacotes, origem da internet|aliases=internet,arpanet
Linux|tipo=software|autor=Linus Torvalds|ano=1991|descrição=kernel de código aberto que sustenta servidores e o Android|aliases=linux
Python|tipo=linguagem|autor=Guido van Rossum|ano=1991|descrição=linguagem de programação de alto nível, muito usada em ciência de dados|aliases=python
Linguagem C|tipo=linguagem|autor=Dennis Ritchie|ano=1972|descrição=linguagem que originou C++, Java e sistemas operacionais|aliases=linguagem c,c
Java|tipo=linguagem|autor=James Gosling (Sun Microsystems)|ano=1995|descrição=linguagem orientada a objetos multiplataforma|aliases=java
JavaScript|tipo=linguagem|autor=Brendan Eich|ano=1995|descrição=linguagem que roda nos navegadores e na web|aliases=javascript,js
Apple|tipo=empresa|fundação=1 de abril de 1976|sede=Cupertino, Estados Unidos|descrição=empresa fundada por Steve Jobs, Steve Wozniak e Ronald Wayne, criadora do iPhone e do Mac|aliases=apple,macintosh,iphone
Microsoft|tipo=empresa|fundação=4 de abril de 1975|sede=Redmond, Estados Unidos|descrição=empresa fundada por Bill Gates e Paul Allen, criadora do Windows|aliases=microsoft,windows
Google|tipo=empresa|fundação=4 de setembro de 1998|sede=Mountain View, Estados Unidos|descrição=empresa fundada por Larry Page e Sergey Brin, criadora do buscador e do Android|aliases=google,android
Amazon|tipo=empresa|fundação=5 de julho de 1994|sede=Seattle, Estados Unidos|descrição=empresa fundada por Jeff Bezos, de comércio eletrônico e computação em nuvem|aliases=amazon
Tesla|tipo=empresa|fundação=2003|sede=Austin, Estados Unidos|descrição=montadora de carros elétricos liderada por Elon Musk|aliases=tesla
SpaceX|tipo=empresa|fundação=2002|sede=Hawthorne, Estados Unidos|descrição=empresa aeroespacial de Elon Musk, pioneira em foguetes reutilizáveis|aliases=spacex,starship
Inteligência artificial (turing)|tipo=conceito|autor=Alan Turing|ano=1950|descrição=proposta no artigo "Computing Machinery and Intelligence" com o teste de Turing|aliases=inteligência artificial,teste de turing,turing
GPS|tipo=tecnologia|autor=Departamento de Defesa dos Estados Unidos|ano=1978 (primeiro satélite)|descrição=sistema de posicionamento global por satélite|aliases=gps
Wi-Fi|tipo=tecnologia|autor=IEEE 802.11, com contribuições de Vic Hayes|ano=1997|descrição=rede local sem fio baseada em ondas de rádio|aliases=wifi,wi-fi
Bluetooth|tipo=tecnologia|autor=Ericsson|ano=1994|descrição=protocolo de comunicação sem fio de curto alcance, batizado em homenagem ao rei Harald Blåtand|aliases=bluetooth
USB|tipo=tecnologia|autor=Compaq, Intel, Microsoft e IBM|ano=1996|descrição=barramento universal para conectar periféricos|aliases=usb
Bitcoin|tipo=tecnologia|autor=identidade pseudônima Satoshi Nakamoto|ano=2009|descrição=primeira criptomoeda descentralizada, com blockchain|aliases=bitcoin,criptomoeda,blockchain
"""

ASTRONOMIA = """
Sol|tipo=estrela|diâmetro=1.392.700 km|distância_terra=cerca de 149,6 milhões de km|descrição=estrela central do Sistema Solar, uma anã amarela de tipo espectral G2|aliases=sol
Lua|tipo=satélite|diâmetro=3.474 km|distância_terra=384.400 km|descrição=único satélite natural da Terra, com períodos de 27,3 dias|aliases=lua
Mercúrio|tipo=planeta|distância_sol=57,9 milhões de km|diâmetro=4.879 km|luas=0|descrição=menor planeta do Sistema Solar e o mais próximo do Sol|aliases=mercurio
Vênus|tipo=planeta|distância_sol=108,2 milhões de km|diâmetro=12.104 km|luas=0|descrição=planeta mais quente do Sistema Solar, com cerca de 464 °C por causa do efeito estufa|aliases=venus,planeta mais quente
Terra|tipo=planeta|distância_sol=149,6 milhões de km|diâmetro=12.742 km|luas=1|descrição=terceiro planeta a partir do Sol, o único com vida conhecida|aliases=terra,planeta terra
Marte|tipo=planeta|distância_sol=227,9 milhões de km|diâmetro=6.779 km|luas=2 (Fobos e Deimos)|descrição=quarto planeta, conhecido como planeta vermelho por causa do óxido de ferro|aliases=marte,planeta vermelho
Júpiter|tipo=planeta|distância_sol=778,5 milhões de km|diâmetro=139.820 km|luas=95 confirmadas|descrição=maior planeta do Sistema Solar, um gigante gasoso com a Grande Mancha Vermelha|aliases=jupiter,maior planeta
Saturno|tipo=planeta|distância_sol=1,43 bilhão de km|diâmetro=116.460 km|luas=146 confirmadas|descrição=segundo maior planeta, famoso pelos anéis de gelo e rocha|aliases=saturno
Urano|tipo=planeta|distância_sol=2,87 bilhões de km|diâmetro=50.724 km|luas=27|descrição=gigante de gelo que gira praticamente deitado, com inclinação de 98 graus|aliases=urano
Netuno|tipo=planeta|distância_sol=4,5 bilhões de km|diâmetro=49.244 km|luas=14|descrição=planeta mais distante do Sol, com ventos de até 2.100 km/h|aliases=netuno
Plutão|tipo=planeta anão|distância_sol=5,9 bilhões de km|diâmetro=2.377 km|luas=5|descrição=reclassificado como planeta anão em 2006 pela União Astronômica Internacional|aliases=plutao
Via Láctea|tipo=galáxia|diâmetro=cerca de 100 mil anos-luz|descrição=galáxia espiral que abriga o Sistema Solar, com 200 a 400 bilhões de estrelas|aliases=via lactea,nossa galáxia
Andrômeda|tipo=galáxia|distância=2,5 milhões de anos-luz|descrição=galáxia espiral mais próxima da Via Láctea, visível a olho nu|aliases=andromeda
Ano-luz|tipo=unidade|valor=9,46 trilhões de km|descrição=distância percorrida pela luz em um ano|aliases=ano-luz,ano luz
Buraco negro supermassivo Sagitário A*|tipo=astro|distância=26 mil anos-luz|descrição=buracos negros no centro da Via Láctea, com 4 milhões de massas solares|aliases=sagitário a,sagitario a
Estrela mais próxima do Sol (Proxima Centauri)|tipo=estrela|distância=4,24 anos-luz|descrição=anã vermelha do sistema Alpha Centauri, a estrela mais próxima do Sol|aliases=proxima centauri,alpha centauri,estrela mais próxima
Supernova|tipo=fenômeno|descrição=explosão de uma estrela no fim da vida, que pode brilhar mais que uma galáxia inteira|aliases=supernova
Eclipse solar|tipo=fenômeno|descrição=ocorre quando a Lua se posiciona entre a Terra e o Sol, cobrindo o disco solar|aliases=eclipse solar
Eclipse lunar|tipo=fenômeno|descrição=ocorre quando a Terra fica entre o Sol e a Lua, projetando sua sombra no satélite|aliases=eclipse lunar
Estação Espacial Internacional|tipo=estação|órbita=408 km de altitude|dimensão=109 metros de comprimento|descrição=laboratório orbital ocupado continuamente desde 2000, fruto de cooperação de 15 países|aliases=iss,estação espacial internacional,estacao espacial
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
    for linha in ELEMENTOS.strip().splitlines():
        nome, simbolo, numero = [p.strip() for p in linha.split("|")]
        entidades.append({
            "n": nome, "t": "elemento químico",
            "al": [nome.lower()],
            "a": {"simbolo": simbolo, "numero_atomico": numero,
                  "tabela": "tabela periódica"},
        })
    for bloco, tipo in ((DESCOBERTAS, "descoberta"), (ASTRONOMIA, "astro")):
        for linha in bloco.strip().splitlines():
            linha = linha.strip()
            if not linha:
                continue
            item = _attrs(linha)
            item["t"] = item["a"].pop("tipo", tipo)
            entidades.append(item)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"categoria": "ciencia", "entidades": entidades},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(entidades)} entidades")


if __name__ == "__main__":
    main()
