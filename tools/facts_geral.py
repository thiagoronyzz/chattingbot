"""Gera data/facts/geral.json — corpo humano, animais, espaço, música, história militar,
arquitetura, rios e canais, ciência do cotidiano, mitologia e Brasil.

Formato por linha:  nome|attr=valor|attr=valor|aliases (vírgula)
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "facts" / "geral.json"

CORPO = """
Fêmur|tipo=osso|local=coxa|descrição=osso mais longo e mais forte do corpo humano, com cerca de 26% da altura da pessoa|aliases=femur,osso mais longo,osso da coxa
Estribo|tipo=osso|local=ouvido médio|descrição=menor osso do corpo humano, com cerca de 3 milímetros|aliases=osso mais curto,menor osso
Pele|tipo=órgão|descrição=maior órgão do corpo humano, com cerca de 2 m² e três camadas (epiderme, derme e hipoderme)|aliases=maior orgao do corpo
Fígado|tipo=órgão|descrição=maior órgão interno do corpo, responsável pelo metabolismo e pela desintoxicação|aliases=figado
Coração|tipo=órgão|descrição=bombeia o sangue pelo corpo com quatro cavidades: dois átrios e dois ventrículos|aliases=coracao
Pulmão|tipo=órgão|descrição=responsável pela troca gasosa: inspira oxigênio e elimina gás carbônico|aliases=pulmao
Pâncreas|tipo=órgão|produz=insulina e enzimas digestivas|descrição=glândula que produz insulina (pelas ilhotas de Langerhans) e suco pancreático|aliases=pancreas
Rim|tipo=órgão|descrição=filtra o sangue e produz urina; cada pessoa tem dois|aliases=rins
Cérebro|tipo=órgão|descrição=centro do sistema nervoso, com cerca de 86 bilhões de neurônios|aliases=cerebro
Estômago|tipo=órgão|descrição=digere os alimentos com ácido clorídrico e enzimas|aliases=estomago
Intestino delgado|tipo=órgão|comprimento=cerca de 6 a 7 metros|descrição=local principal de absorção dos nutrientes|aliases=intestino
Esqueleto humano|tipo=sistema|descrição=conjunto de 206 ossos no adulto, 300 no recém-nascido|aliases=ossos,quantos ossos
Sangue|tipo=tecido|descrição=tecido líquido com plasma, hemácias, leucócitos e plaquetas|aliases=sangue
Insulina|tipo=hormônio|produtor=pâncreas|descrição=hormônio que regula a glicose no sangue, descoberto em 1921|aliases=insulina
DNA|tipo=molécula|descrição=ácido desoxirribonucleico, guarda a informação genética em dupla hélice|aliases=dna,ácido desoxirribonucleico
Hemoglobina|tipo=proteína|descrição=proteína das hemácias que transporta o oxigênio|aliases=hemoglobina
Coração humano (cavidades)|tipo=órgão|numero=4|descrição=o coração tem quatro cavidades: dois átrios e dois ventrículos|aliases=cavidades do coração
Vitamina C|tipo=vitamina|descrição=ácido ascórbico, previne o escorbuto e está em frutas cítricas|aliases=vitamina c
Cálcio|tipo=mineral|descrição=mineral essencial para ossos e dentes, presente no leite e derivados|aliases=calcio
Célula|tipo=estrutura|descrição=menor unidade viva do corpo, com membrana, citoplasma e núcleo|aliases=celula
"""

ANIMAIS = """
Baleia-azul|tipo=animal|habitat=oceanos|descrição=maior animal do mundo e maior mamífero, com até 30 metros e 150 toneladas|aliases=baleia azul,maior mamífero,maior animal
Elefante-africano|tipo=animal|habitat=África|descrição=maior animal terrestre, com até 4 metros de altura e 6 toneladas|aliases=elefante africano,maior animal terrestre,elefante
Girafa|tipo=animal|habitat=África|descrição=animal mais alto do mundo, com até 5,8 metros de altura|aliases=girafa,animal mais alto
Guepardo|tipo=animal|habitat=África|descrição=animal terrestre mais rápido, alcançando 110 km/h|aliases=chita,animal mais rápido
Polvo|tipo=animal|habitat=oceanos|descrição=molusco com oito braços e três corações, sangue azulado por hemocianina|aliases=polvo
Camaleão|tipo=animal|habitat=África e Ásia|descrição=réptil conhecido por mudar de cor e mover os olhos de forma independente|aliases=camaleao
Tubarão-branco|tipo=animal|habitat=oceanos|descrição=grande predador marinho que detecta eletricidade e sangue a longa distância|aliases=tubarao branco,tubarao
Orca|tipo=animal|habitat=oceanos|descrição=baleia dentada conhecida como baleia-assassina, com até 9 metros|aliases=baleia assassina,orca
Panda-gigante|tipo=animal|habitat=China|descrição=urso que se alimenta quase só de bambu, símbolo da conservação|aliases=panda
Beija-flor|tipo=animal|habitat=Américas|descrição=menor ave do mundo, com até 1.200 batimentos cardíacos por minuto|aliases=beija flor,colibri
Avestruz|tipo=animal|habitat=África|descrição=maior ave do mundo, que não voa e corre até 70 km/h|aliases=avestruz,maior ave
Pinguim-imperador|tipo=animal|habitat=Antártida|descrição=maior pinguim, que choca o ovo sobre os pés no inverno antártico|aliases=pinguim
Tartaruga-gigante|tipo=animal|habitat=Galápagos|descrição=pode viver mais de 100 anos, foi estudada por Darwin|aliases=tartaruga
Abelha|tipo=animal|descrição=inseto polinizador que produz mel e se comunica por dança|aliases=abelha
Formiga|tipo=animal|descrição=inseto social que sustenta até 50 vezes o próprio peso|aliases=formiga
Morcego|tipo=animal|descrição=único mamífero capaz de voo verdadeiro, usa ecolocalização|aliases=morcego
Golfinho|tipo=animal|descrição=mamífero marinho inteligente que usa sonar natural e vive em grupos|aliases=golfinho
Cavalo-marinho|tipo=animal|descrição=peixe em que o macho é quem engravida e choca os filhotes|aliases=cavalo marinho
Estrela-do-mar|tipo=animal|descrição=equinoderme com cinco braços que regenera partes perdidas|aliases=estrela do mar
Coruja|tipo=animal|descrição=ave noturna com visão e audição apuradas, símbolo de sabedoria|aliases=coruja
Matilha|tipo=coletivo|descrição=coletivo de cães e de lobos|aliases=coletivo de cães,coletivo de caes
Alcateia|tipo=coletivo|descrição=coletivo de lobos|aliases=alcateia
Cardume|tipo=coletivo|descrição=coletivo de peixes|aliases=cardume
Manada|tipo=coletivo|descrição=coletivo de bois, elefantes e cavalos|aliases=manada
Enxame|tipo=coletivo|descrição=coletivo de abelhas e insetos|aliases=enxame
"""

ESPACO = """
Missão Apollo 11|tipo=missão espacial|data=20 de julho de 1969|tripulação=Neil Armstrong, Buzz Aldrin e Michael Collins|descrição=primeira missão a pousar na Lua; Neil Armstrong foi o primeiro homem a pisar na Lua e Buzz Aldrin o segundo|aliases=apollo 11,primeiro homem na lua,pisar na lua,primeiro a pisar na lua,chegada do homem a lua
Neil Armstrong|tipo=astronauta|nacionalidade=Estados Unidos|nascimento=1930|morte=2012|descrição=primeiro ser humano a pisar na Lua, em 20 de julho de 1969|aliases=armstrong
Buzz Aldrin|tipo=astronauta|nacionalidade=Estados Unidos|nascimento=1930|descrição=segundo homem a pisar na Lua, na Apollo 11|aliases=aldrin
Yuri Gagarin|tipo=cosmonauta|nacionalidade=União Soviética|nascimento=1934|morte=1968|descrição=primeiro ser humano a viajar ao espaço, na Vostok 1, em 12 de abril de 1961|aliases=gagarin,primeiro no espaço,primeira pessoa no espaço
Valentina Tereshkova|tipo=cosmonauta|nacionalidade=União Soviética|nascimento=1937|descrição=primeira mulher a viajar ao espaço, em 1963|aliases=tereshkova
Vostok 1|tipo=missão espacial|data=12 de abril de 1961|descrição=missão que levou Yuri Gagarin ao espaço e completou uma órbita em 108 minutos|aliases=vostok
Sputnik 1|tipo=satélite|data=4 de outubro de 1957|descrição=primeiro satélite artificial da história, lançado pela União Soviética|aliases=sputnik
Telescópio espacial Hubble|tipo=telescópio|data=1990|órbita=540 km|descrição=telescópio orbital que revolucionou a astronomia com imagens do universo profundo|aliases=hubble
Telescópio James Webb|tipo=telescópio|data=2021|órbita=1,5 milhão de km|descrição=telescópio infravermelho no ponto de Lagrange L2, lançado em 25 de dezembro de 2021|aliases=james webb,jwst
Foguete Saturno V|tipo=foguete|altura=110,6 metros|descrição=foguete que levou as missões Apollo à Lua, o mais potente já operado|aliases=saturno v,saturn v
Programa Apollo|tipo=programa|data=1961 a 1972|descrição=programa da NASA com seis pousos tripulados na Lua|aliases=apollo
Voyager 1|tipo=sonda|data=1977|descrição=sonda que se tornou o objeto humano mais distante, no espaço interestelar|aliases=voyager
Sistema Solar (planetas)|tipo=sistema|numero=8|descrição=oito planetas: Mercúrio, Vênus, Terra, Marte, Júpiter, Saturno, Urano e Netuno|aliases=quantos planetas
Cinturão de Kuiper|tipo=região|local=além de Netuno|descrição=faixa de corpos gelados que orbita o Sol além de Netuno, onde está Plutão|aliases=kuiper
Estação Espacial Internacional (órbita)|tipo=estação|altitude=408 km|descrição=dá uma volta na Terra a cada 90 minutos, a 28.000 km/h|aliases=iss orbita
"""

MUSICA_INSTRUMENTOS = """
Piano|tipo=instrumento|numero=88|descrição=instrumento de teclas com 88 teclas (52 brancas e 36 pretas) no modelo padrão|aliases=piano,teclas do piano
Violino|tipo=instrumento|numero=4|descrição=instrumento de cordas friccionadas com quatro cordas: sol, ré, lá e mi|aliases=violino,cordas do violino
Violão|tipo=instrumento|numero=6|descrição=instrumento de seis cordas, muito usado na música popular brasileira|aliases=violao
Guitarra|tipo=instrumento|numero=6|descrição=instrumento de seis cordas amplificado, base do rock|aliases=guitarra
Contrabaixo|tipo=instrumento|numero=4|descrição=instrumento de quatro cordas, o mais grave da família do violino|aliases=baixo
Harpa|tipo=instrumento|numero=47|descrição=instrumento de 47 cordas dedilhadas, símbolo da Irlanda|aliases=harpa
Flauta transversal|tipo=instrumento|descrição=instrumento de sopro de madeira, sem palheta, com chaves|aliases=flauta
Saxofone|tipo=instrumento|descrição=instrumento de sopro criado por Adolphe Sax em 1846|aliases=saxofone
Bateria|tipo=instrumento|descrição=conjunto de tambores e pratos tocado com baquetas|aliases=bateria
As Quatro Estações|tipo=obra musical|autor=Antonio Vivaldi|ano=1725|descrição=conjunto de quatro concertos para violino que descrevem a primavera, o verão, o outono e o inverno|aliases=quatro estacoes
Antonio Vivaldi|tipo=compositor|nacionalidade=Itália|nascimento=1678|morte=1741|descrição=compositor barroco veneziano, autor de As Quatro Estações|aliases=vivaldi
Johann Sebastian Bach (música)|tipo=compositor|nacionalidade=Alemanha|nascimento=1685|morte=1750|descrição=autor das Suites para violoncelo e do Cravo Bem Temperado|aliases=bach
Georg Friedrich Händel|tipo=compositor|nacionalidade=Alemanha (naturalizado inglês)|nascimento=1685|morte=1759|descrição=autor do Messias, com o Aleluia|aliases=handel,haendel
Nona Sinfonia|tipo=obra musical|autor=Ludwig van Beethoven|ano=1824|descrição=sinfonia com o Hino à Alegria, composta quando Beethoven já estava surdo|aliases=nona sinfonia,hino a alegria,ode a alegria
"""

HISTORIA_MILITAR = """
Batalha de Waterloo|tipo=batalha|data=18 de junho de 1815|local=Bélgica|descrição=derrota definitiva de Napoleão Bonaparte diante dos exércitos britânico e prussiano|aliases=waterloo
Batalha de Hastings|tipo=batalha|data=1066|local=Inglaterra|descrição=Guilherme, o Conquistador, venceu Haroldo II e iniciou a dinastia normanda|aliases=hastings
Batalha de Stalingrado|tipo=batalha|data=1942 a 1943|local=União Soviética|descrição=ponto de virada da Segunda Guerra na Europa, com a rendição alemã|aliases=stalingrado
Dia D|tipo=batalha|data=6 de junho de 1944|local=Normandia, França|descrição=desembarque aliado que abriu a frente ocidental na Segunda Guerra|aliases=dia d,normandia
Batalha de Gettysburg|tipo=batalha|data=1863|local=Estados Unidos|descrição=maior batalha da Guerra Civil Americana|aliases=gettysburg
Batalha de Termópilas|tipo=batalha|data=480 a.C.|local=Grécia|descrição=resistência de 300 espartanos de Leônidas contra os persas|aliases=termopilas,300 espartanos
Batalha de Maratona|tipo=batalha|data=490 a.C.|local=Grécia|descrição=vitória ateniense sobre os persas, origem da corrida de maratona|aliases=maratona
Batalha de Canudos|tipo=batalha|data=1896 a 1897|local=Bahia|descrição=conflito entre o Exército e os seguidores de Antônio Conselheiro|aliases=canudos,guerra de canudos
Guerra do Paraguai|tipo=guerra|data=1864 a 1870|local=América do Sul|descrição=conflito da Tríplice Aliança (Brasil, Argentina e Uruguai) contra o Paraguai|aliases=guerra do paraguai,guerra da triplice alianca
Guerra de Canudos (livro)|tipo=livro|autor=Euclides da Cunha|ano=1902|descrição=relatada em Os Sertões|aliases=os sertoes
Vulcão Vesúvio|tipo=vulcão|local=Itália, perto de Nápoles|altura=1.281 metros|descrição=vulcão que soterrou Pompeia e Herculano no ano 79, na erupção descrita por Plínio|aliases=vesuvio,vesúvio
Pompeia|tipo=cidade antiga|local=Itália|descrição=cidade romana soterrada pela erupção do Vesúvio em 79 d.C.|aliases=pompeia
Vulcão Krakatoa|tipo=vulcão|local=Indonésia|descrição=erupção catastrófica em 1883, uma das mais violentas da história|aliases=krakatoa
Monte Santa Helena|tipo=vulcão|local=Estados Unidos|descrição=erupção de 1980 no estado de Washington|aliases=santa helena
Tratado de Versalhes|tipo=tratado|data=28 de junho de 1919|local=França|descrição=tratado que encerrou oficialmente a Primeira Guerra Mundial e impôs punições à Alemanha|aliases=versalhes
Tratado de Roma|tipo=tratado|data=1957|descrição=criou a Comunidade Econômica Europeia, embrião da União Europeia|aliases=tratado de roma
Muro de Berlim|tipo=construção|data=1961 a 1989|local=Berlim|comprimento=155 km|descrição=muro que dividiu Berlim durante a Guerra Fria e caiu em 9 de novembro de 1989|aliases=muro de berlim
"""

ARTE_ARQUITETURA = """
Sagrada Família|tipo=basílica|local=Barcelona, Espanha|arquiteto=Antoni Gaudí|início=1882|descrição=obra inacabada de Gaudí, com torres que chegam a 172 metros|aliases=sagrada familia
Antoni Gaudí|tipo=arquiteto|nacionalidade=Espanha|nascimento=1852|morte=1926|descrição=arquiteto modernista catalão, autor da Sagrada Família e do Parque Güell|aliases=gaudi
Oscar Niemeyer|tipo=arquiteto|nacionalidade=Brasil|nascimento=1907|morte=2012|descrição=arquiteto das curvas de concreto, autor de Brasília com Lúcio Costa|aliases=niemeyer
Lúcio Costa|tipo=arquiteto|nacionalidade=Brasil|nascimento=1902|morte=1998|descrição=autor do plano piloto de Brasília|aliases=lucio costa
Le Corbusier|tipo=arquiteto|nacionalidade=Suíça (naturalizado francês)|nascimento=1887|morte=1965|descrição=pioneiro da arquitetura moderna e da unidade de habitação|aliases=le corbusier
Frank Lloyd Wright|tipo=arquiteto|nacionalidade=Estados Unidos|nascimento=1867|morte=1959|descrição=arquiteto da Casa da Cascata e do Museu Guggenheim|aliases=frank lloyd wright,wright
Zaha Hadid|tipo=arquiteta|nacionalidade=Iraque (naturalizada britânica)|nascimento=1950|morte=2016|descrição=primeira mulher a receber o Prêmio Pritzker, em 2004|aliases=zaha hadid
As Duas Fridas|tipo=pintura|autor=Frida Kahlo|ano=1939|local=Museu de Arte Moderna do México|descrição=autorretrato duplo que representa suas duas heranças|aliases=duas fridas
Frida Kahlo|tipo=pintora|nacionalidade=México|nascimento=1907|morte=1954|descrição=pintora surrealista mexicana de autorretratos, casada com Diego Rivera|aliases=frida kahlo
Diego Rivera|tipo=pintor|nacionalidade=México|nascimento=1886|morte=1957|descrição=muralista mexicano, marido de Frida Kahlo|aliases=diego rivera
As Meninas|tipo=pintura|autor=Diego Velázquez|ano=1656|local=Museu do Prado, Madri|descrição=retrato da corte de Filipe IV, obra-prima do barroco espanhol|aliases=meninas
Capela Sistina|tipo=capela|local=Vaticano|arquiteto=Giovanni dei Dolci|descrição=teto pintado por Michelangelo entre 1508 e 1512, com A Criação de Adão|aliases=capela sistina,teto da capela sistina
Museu do Louvre|tipo=museu|local=Paris, França|inauguração=1793|descrição=maior museu de arte do mundo, onde está a Mona Lisa|aliases=louvre,museu do louvre
Museu do Prado|tipo=museu|local=Madri, Espanha|inauguração=1819|descrição=principal museu espanhol, com Velázquez e Goya|aliases=prado
"""

GEOGRAFIA_EXTRA = """
Rio Sena|tipo=rio|local=França|comprimento=777 km|atravessa=Paris|descrição=rio que corta Paris e deságua no canal da Mancha|aliases=sena,senna
Rio Tâmisa|tipo=rio|local=Inglaterra|comprimento=346 km|atravessa=Londres|descrição=rio que atravessa Londres, com a Torre de Londres em sua margem|aliases=tamisa,tâmisa,thames
Rio Tejo|tipo=rio|local=Espanha e Portugal|comprimento=1.007 km|atravessa=Lisboa|descrição=rio que banha Lisboa e deságua no Atlântico|aliases=tejo
Rio Tibre|tipo=rio|local=Itália|atravessa=Roma|descrição=rio que atravessa Roma, ligado à fundação da cidade|aliases=tibre
Rio Danúbio|tipo=rio|local=Europa Central e Oriental|comprimento=2.850 km|descrição=rio que atravessa dez países, de Viena a Budapeste até o mar Negro|aliases=danubio
Rio Mississipi|tipo=rio|local=Estados Unidos|comprimento=3.766 km|descrição=principal rio dos Estados Unidos, junto do Missouri|aliases=mississipi,mississippi
Rio Ganges|tipo=rio|local=Índia|comprimento=2.525 km|descrição=rio sagrado do hinduísmo, que banha Varanasi|aliases=ganges
Rio Yangtzé|tipo=rio|local=China|comprimento=6.300 km|descrição=maior rio da Ásia, com a usina de Três Gargantas|aliases=yangtze,yangtse
Canal do Panamá|tipo=canal|local=Panamá|inauguração=15 de agosto de 1914|comprimento=82 km|liga=Oceano Atlântico e Oceano Pacífico|descrição=canal que liga o Atlântico ao Pacífico e encurtou a rota marítima entre os oceanos|aliases=canal do panama
Canal de Suez|tipo=canal|local=Egito|inauguração=1869|comprimento=193 km|liga=Mar Mediterrâneo e Mar Vermelho|descrição=canal que liga o Mediterrâneo ao mar Vermelho, separando África e Ásia|aliases=suez
Estreito de Gibraltar|tipo=estreito|local=entre Espanha e Marrocos|descrição=estreito que separa a Europa da África e liga o Atlântico ao Mediterrâneo|aliases=gibraltar,estreito de gibraltar
Estreito de Bering|tipo=estreito|local=entre Ásia e América|descrição=estreito que separa a Ásia da América e liga o Ártico ao Pacífico|aliases=bering,estreito de bering
Mar Mediterrâneo|tipo=mar|local=entre Europa, África e Ásia|área=cerca de 2,5 milhões de km²|descrição=mar que separa a Europa da África e banha 21 países|aliases=mediterraneo,mar mediterraneo
Mar Vermelho|tipo=mar|local=entre África e Ásia|descrição=mar alongado ligado ao Mediterrâneo pelo canal de Suez|aliases=mar vermelho
Mar Morto|tipo=mar|local=entre Israel e Jordânia|descrição=o ponto mais baixo da superfície terrestre e o mais salgado, onde ninguém afunda|aliases=mar morto
Linha do Equador|tipo=linha imaginária|descrição=linha imaginária que divide a Terra em hemisférios Norte e Sul, cruzando Brasil, Equador e Quênia|aliases=linha do equador,equador geografico
Trópico de Capricórnio|tipo=linha imaginária|descrição=paralelo ao sul do Equador que cruza o Brasil perto de São Paulo|aliases=capricornio,tropico de capricornio
Trópico de Câncer|tipo=linha imaginária|descrição=paralelo ao norte do Equador que cruza o México e o Egito|aliases=cancer,tropico de cancer
Meridiano de Greenwich|tipo=linha imaginária|descrição=meridiano de referência, divide a Terra em leste e oeste e marca o fuso zero|aliases=greenwich
Escala de Mohs|tipo=escala|descrição=escala de dureza dos minerais, de 1 (talco) a 10 (diamante)|aliases=mohs,escala de mohs,dureza dos minerais
Escala Richter|tipo=escala|descrição=mede a magnitude dos terremotos de forma logarítmica|aliases=richter
Escala Beaufort|tipo=escala|descrição=mede a intensidade dos ventos em 12 graus|aliases=beaufort
Escala Celsius|tipo=escala|descrição=escala de temperatura em que a água congela a 0 °C e ferve a 100 °C|aliases=celsius
Monte Urais|tipo=cordilheira|local=Rússia|comprimento=cerca de 2.500 km|descrição=cordilheira que separa a Europa da Ásia|aliases=urais,montes urais
Monte Fuji (Japão)|tipo=montanha|local=Japão|altura=3.776 metros|descrição=vulcão mais alto do Japão e símbolo do país|aliases=fuji san
Rio Nilo (Egito)|tipo=rio|local=África|comprimento=6.650 km|atravessa=Cairo|descrição=rio associado à civilização egípcia, que deságua no Mediterrâneo formando o delta|aliases=nilo
"""

CIENCIA_COTIDIANO = """
Água|tipo=substância|fórmula=H2O|descrição=molécula de dois átomos de hidrogênio e um de oxigênio, ferve a 100 °C ao nível do mar|aliases=agua,formula da agua
Gás carbônico|tipo=gás|fórmula=CO2|descrição=dióxido de carbono, absorvido pelas plantas na fotossíntese e emitido na respiração|aliases=co2,dioxido de carbono,gas carbonico,gás carbônico
Oxigênio|tipo=elemento químico|símbolo=O|numero_atomico=8|descrição=gás essencial à respiração, cerca de 21% do ar|aliases=oxigenio
Nitrogênio|tipo=elemento químico|símbolo=N|numero_atomico=7|descrição=gás mais abundante na atmosfera, com cerca de 78% do ar|aliases=nitrogenio,gas mais abundante no ar
Hidrogênio|tipo=elemento químico|símbolo=H|numero_atomico=1|descrição=elemento mais leve e primeiro da tabela periódica|aliases=hidrogenio,elemento 1
Mercúrio (metal)|tipo=elemento químico|símbolo=Hg|numero_atomico=80|descrição=único metal líquido à temperatura ambiente, usado em termômetros antigos|aliases=mercurio metal,metal liquido
Ouro|tipo=elemento químico|símbolo=Au|numero_atomico=79|descrição=metal nobre amarelo, símbolo Au do latim aurum|aliases=ouro
Prata|tipo=elemento químico|símbolo=Ag|numero_atomico=47|descrição=metal nobre, o melhor condutor de eletricidade|aliases=prata
Ferro|tipo=elemento químico|símbolo=Fe|numero_atomico=26|descrição=metal base do aço, essencial à hemoglobina|aliases=ferro
Oxigênio (gás)|tipo=elemento químico|símbolo=O|numero_atomico=8|descrição=gás vital para a respiração aeróbica|aliases=o2
Fotossíntese|tipo=processo|descrição=processo em que plantas usam luz, água e gás carbônico para produzir glicose e oxigênio|aliases=fotossintese
Elétron|tipo=partícula|descrição=partícula do átomo com carga negativa, descoberta por J. J. Thomson em 1897|aliases=eletron
Próton|tipo=partícula|descrição=partícula do núcleo atômico com carga positiva|aliases=proton
Nêutron|tipo=partícula|descrição=partícula do núcleo sem carga elétrica, descoberta por Chadwick em 1932|aliases=neutron
Ohm|tipo=unidade|descrição=unidade de resistência elétrica no Sistema Internacional|aliases=ohms
Ampère|tipo=unidade|descrição=unidade de corrente elétrica no Sistema Internacional|aliases=ampere,amperes
Volt|tipo=unidade|descrição=unidade de tensão elétrica, o volt|aliases=volts
Watt|tipo=unidade|descrição=unidade de potência no Sistema Internacional|aliases=watts
Joule|tipo=unidade|descrição=unidade de energia no Sistema Internacional|aliases=joules
Newton (unidade)|tipo=unidade|descrição=unidade de força no Sistema Internacional|aliases=newton unidade
Barômetro|tipo=instrumento|descrição=instrumento que mede a pressão atmosférica, inventado por Torricelli em 1643|aliases=barometro
Termômetro|tipo=instrumento|descrição=instrumento que mede a temperatura|aliases=termometro
Higrômetro|tipo=instrumento|descrição=instrumento que mede a umidade do ar|aliases=higrometro
Bússola (instrumento)|tipo=instrumento|descrição=aponta o norte magnético e orienta navegadores|aliases=bussola
Microscópio (instrumento)|tipo=instrumento|descrição=amplia objetos minúsculos para observação|aliases=microscopio
"""

CONQUISTAS = """
Tenochtitlan|tipo=cidade antiga|povo=astecas (mexicas)|fundação=1325|local=lago Texcoco, atual Cidade do México|descrição=capital do império asteca, fundada pelos mexicas em 1325 e destruída por Cortés em 1521|aliases=tenochtitlan
Astecas|tipo=civilização|povo=astecas|local=México central|descrição=civilização mesoamericana que fundou Tenochtitlan em 1325 e foi derrotada por Hernán Cortés em 1521|aliases=asteca,mexicas,mexica
Incas|tipo=civilização|local=Andes, América do Sul|descrição=civilização andina que construiu Machu Picchu no século XV, com capital em Cusco|aliases=inca,império inca
Machu Picchu (civilização)|tipo=sítio arqueológico|povo=incas|local=Peru|descrição=cidade inca do século XV, redescoberta por Hiram Bingham em 1911|aliases=machu picchu inca
Maias|tipo=civilização|local=Mesoamérica|descrição=civilização que desenvolveu escrita e astronomia, com cidades como Tikal e Chichén Itzá|aliases=maia,império maia
Marie Curie (primeira Nobel)|tipo=feito|descrição=Marie Curie foi a primeira mulher a ganhar um Prêmio Nobel, em 1903 (Física), e a única pessoa com dois Nobéis em áreas diferentes|aliases=primeira mulher a receber um premio nobel,primeira mulher a ganhar um nobel,primeira mulher nobel
Primeiro voo espacial|tipo=feito|data=12 de abril de 1961|descrição=Yuri Gagarin foi o primeiro ser humano a viajar ao espaço, a bordo da Vostok 1|aliases=primeira pessoa a viajar ao espaco,primeiro homem no espaco,primeiro ser humano no espaco
Primeiro pouso na Lua|tipo=feito|data=20 de julho de 1969|descrição=Neil Armstrong foi a primeira pessoa a pisar na Lua, na missão Apollo 11|aliases=primeira pessoa a pisar na lua,primeiro homem a pisar na lua
"""

MITOLOGIA = """
Zeus|tipo=deus|mitologia=grega|descrição=deus do céu e do trovão, senhor do Olimpo|aliases=zeus
Poseidon|tipo=deus|mitologia=grega|descrição=deus dos mares e dos terremotos, irmão de Zeus|aliases=poseidon,netuno
Atena|tipo=deusa|mitologia=grega|descrição=deusa da sabedoria e da guerra estratégica, nasceu da cabeça de Zeus|aliases=atena,minerva
Afrodite|tipo=deusa|mitologia=grega|descrição=deusa do amor e da beleza, equivalente a Vênus|aliases=afrodite,venus deusa
Apolo|tipo=deus|mitologia=grega|descrição=deus do sol, da música e da profecia|aliases=apolo
Hércules|tipo=herói|mitologia=grega|descrição=herói dos doze trabalhos, filho de Zeus|aliases=hercules
Odin|tipo=deus|mitologia=nórdica|descrição=pai de todos, deus da sabedoria e da guerra na mitologia nórdica|aliases=odin
Thor|tipo=deus|mitologia=nórdica|descrição=deus do trovão, dono do martelo Mjolnir|aliases=thor
Exu|tipo=orixá|mitologia=afro-brasileira|descrição=orixá mensageiro e guardião dos caminhos|aliases=exu
Iemanjá|tipo=orixá|mitologia=afro-brasileira|descrição=orixá das águas salgadas, rainha do mar|aliases=iemanja
"""

BRASIL_EXTRA = """
Brasília|tipo=cidade|capital de=Brasil|inauguração=21 de abril de 1960|população=cerca de 3 milhões de habitantes|descrição=capital federal planejada por Lúcio Costa e Oscar Niemeyer, Patrimônio da Humanidade|aliases=brasilia
Salvador|tipo=cidade|capital de=Bahia|fundação=29 de março de 1549|descrição=primeira capital do Brasil, fundada por Tomé de Sousa, conhecida pela cultura afro-brasileira|aliases=salvador
Rio de Janeiro|tipo=cidade|capital de=Rio de Janeiro|fundação=1 de março de 1565|descrição=cidade maravilhosa, capital do Brasil de 1763 a 1960, com o Cristo Redentor e o Pão de Açúcar|aliases=rio de janeiro,cidade maravilhosa
São Paulo (cidade)|tipo=cidade|capital de=São Paulo|fundação=25 de janeiro de 1554|população=cerca de 11 milhões de habitantes|descrição=maior cidade do Brasil e a mais populosa da América do Sul|aliases=sao paulo cidade
Pão de Açúcar|tipo=monumento|local=Rio de Janeiro|altura=396 metros|descrição=morro granítico acessado por bondinho desde 1912|aliases=pao de acucar
Pelourinho|tipo=monumento|local=Salvador, Bahia|descrição=centro histórico colonial, Patrimônio Mundial da UNESCO|aliases=pelourinho
Fernando de Noronha|tipo=arquipélago|local=Pernambuco|descrição=arquipélago de 21 ilhas, Patrimônio Natural da Humanidade|aliases=fernando de noronha
Cataratas do Iguaçu (Brasil)|tipo=queda|local=Paraná|descrição=275 quedas no rio Iguaçu, Patrimônio Natural da Humanidade|aliases=iguacu parana
Pantanal (Brasil)|tipo=bioma|local=Mato Grosso e Mato Grosso do Sul|descrição=maior planície alagável do planeta, com jacarés, capivaras e araras|aliases=pantanal brasileiro
Capivara|tipo=animal|descrição=maior roedor do mundo, comum nas margens de rios brasileiros|aliases=capivara
Arara|tipo=animal|descrição=ave colorida da Amazônia e do Pantanal, ameaçada pelo tráfico|aliases=arara
Tucano|tipo=animal|descrição=ave de bico grande e colorido das florestas tropicais|aliases=tucano
Real|tipo=moeda|descrição=moeda oficial do Brasil desde 1994, com o Plano Real|aliases=real brasileiro,moeda do brasil
Cruzeiro|tipo=moeda|descrição=moeda brasileira usada antes do real, em várias versões|aliases=cruzeiro moeda
Ordem e Progresso|tipo=lema|descrição=lema da bandeira do Brasil, inspirado no positivismo de Auguste Comte|aliases=ordem e progresso
Hino Nacional|tipo=hino|autor=letra de Joaquim Osório Duque-Estrada e música de Francisco Manuel da Silva|descrição=hino oficial do Brasil, com letra de 1909|aliases=hino nacional
Bandeira do Brasil|tipo=símbolo|descrição=verde, amarela, azul e branca, com 27 estrelas que representam os estados e o DF|aliases=bandeira do brasil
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
    for bloco, tipo in ((CORPO, "corpo humano"), (ANIMAIS, "animal"),
                        (ESPACO, "espaço"), (MUSICA_INSTRUMENTOS, "música"),
                        (HISTORIA_MILITAR, "história"), (ARTE_ARQUITETURA, "arte"),
                        (GEOGRAFIA_EXTRA, "geografia"), (CIENCIA_COTIDIANO, "ciência"),
                        (MITOLOGIA, "mitologia"), (BRASIL_EXTRA, "brasil"),
                        (CONQUISTAS, "conquista")):
        for linha in bloco.strip().splitlines():
            linha = linha.strip()
            if not linha:
                continue
            item = _attrs(linha)
            item["t"] = item["a"].pop("tipo", tipo)
            entidades.append(item)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"categoria": "geral", "entidades": entidades},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(entidades)} entidades")


if __name__ == "__main__":
    main()
