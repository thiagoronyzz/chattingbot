"""Gera data/facts/cultura.json — obras literárias, filmes, músicos e artes visuais."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "facts" / "cultura.json"

LIVROS = """
Dom Casmurro|autor=Machado de Assis|ano=1899|gênero=romance realista brasileiro|descrição=narrado por Bento Santiago, discute a possível traição de Capitu|aliases=dom casmurro
Memórias Póstumas de Brás Cubas|autor=Machado de Assis|ano=1881|gênero=romance|descrição=narrado por um defunto, marco do realismo no Brasil|aliases=memorias postumas de bras cubas,brás cubas
Quincas Borba|autor=Machado de Assis|ano=1891|gênero=romance|descrição=continuação do universo de Brás Cubas, com a filosofia do humanitismo|aliases=quincas borba
O Cortiço|autor=Aluísio Azevedo|ano=1890|gênero=romance naturalista|descrição=retrata a vida em um cortiço carioca e o determinismo do meio|aliases=o cortico,cortiço
Iracema|autor=José de Alencar|ano=1865|gênero=romance indianista|descrição=história da índia Iracema e do colonizador Martim, símbolo do Ceará|aliases=iracema
O Guarani|autor=José de Alencar|ano=1857|gênero=romance indianista|descrição=aventura de Peri e Ceci, base da ópera de Carlos Gomes|aliases=o guarani
A Moreninha|autor=Joaquim Manuel de Macedo|ano=1844|gênero=romance romântico|descrição=primeiro grande sucesso do romantismo brasileiro|aliases=a moreninha
Senhora|autor=José de Alencar|ano=1875|gênero=romance|descrição=história de Aurélia Camargo e a compra do marido|aliases=senhora
O Ateneu|autor=Raul Pompeia|ano=1888|gênero=romance|descrição=memórias de um internato, obra do realismo brasileiro|aliases=o ateneu
Os Sertões|autor=Euclides da Cunha|ano=1902|gênero=ensaio e reportagem|descrição=relato da Guerra de Canudos, dividido em A Terra, O Homem e A Luta|aliases=os sertoes,sertões
Canaã|autor=Graça Aranha|ano=1902|gênero=romance|descrição=romance de ideias sobre imigração no Espírito Santo|aliases=canaa
Macunaíma|autor=Mário de Andrade|ano=1928|gênero=rapsódia modernista|descrição=o herói sem nenhum caráter, síntese do modernismo brasileiro|aliases=macunaima
Grande Sertão: Veredas|autor=João Guimarães Rosa|ano=1956|gênero=romance|descrição=monólogo de Riobaldo sobre o jagunço Diadorim|aliases=grande sertao veredas,grande sertão
Sagarana|autor=João Guimarães Rosa|ano=1946|gênero=contos|descrição=primeiro livro de Guimarães Rosa, com nove contos sertanejos|aliases=sagarana
Vidas Secas|autor=Graciliano Ramos|ano=1938|gênero=romance regionalista|descrição=a saga de Fabiano e sua família fugindo da seca no sertão|aliases=vidas secas
São Bernardo|autor=Graciliano Ramos|ano=1934|gênero=romance|descrição=narrado por Paulo Honório, sobre poder e solidão|aliases=sao bernardo
Capitães da Areia|autor=Jorge Amado|ano=1937|gênero=romance|descrição=meninos de rua de Salvador liderados por Pedro Bala|aliases=capitaes da areia
Gabriela, Cravo e Canela|autor=Jorge Amado|ano=1958|gênero=romance|descrição=retrato de Ilhéus na era do cacau|aliases=gabriela cravo e canela
Dona Flor e Seus Dois Maridos|autor=Jorge Amado|ano=1966|gênero=romance|descrição=história de Dona Flor, Vadinho e Teodoro, em Salvador|aliases=dona flor
A Hora da Estrela|autor=Clarice Lispector|ano=1977|gênero=romance|descrição=a história da nordestina Macabéa, narrada por Rodrigo S.M.|aliases=a hora da estrela,macabea
A Paixão Segundo G.H.|autor=Clarice Lispector|ano=1964|gênero=romance|descrição=monólogo existencial de uma mulher que esmaga uma barata|aliases=a paixao segundo gh
Perto do Coração Selvagem|autor=Clarice Lispector|ano=1943|gênero=romance|descrição=estreia de Clarice, escrita aos 23 anos|aliases=perto do coracao selvagem
Morte e Vida Severina|autor=João Cabral de Melo Neto|ano=1955|gênero=poema dramático|descrição=trajetória do retirante Severino, do sertão ao Recife|aliases=morte e vida severina
Libertinagem|autor=Manuel Bandeira|ano=1930|gênero=poesia|descrição=livro com Vou-me Embora pra Pasárgada e Profundamente|aliases=libertinagem,pasargada
Toda Poesia|autor=Paulo Leminski|ano=1980|gênero=poesia|descrição=poesia concreta e coloquial de Leminski|aliases=leminski
Dom Quixote|autor=Miguel de Cervantes|ano=1605|gênero=romance|descrição=as aventuras de Dom Quixote e Sancho Pança contra os moinhos de vento|aliases=dom quixote,quixote
Romeu e Julieta|autor=William Shakespeare|ano=1597 (aprox.)|gênero=tragédia|descrição=amor proibido entre as famílias Montecchio e Capuleto em Verona|aliases=romeu e julieta
Hamlet|autor=William Shakespeare|ano=1601 (aprox.)|gênero=tragédia|descrição=o príncipe da Dinamarca e o dilema "ser ou não ser"|aliases=hamlet
Macbeth|autor=William Shakespeare|ano=1606|gênero=tragédia|descrição=tragédia da ambição do general escocês e de Lady Macbeth|aliases=macbeth
Otelo|autor=William Shakespeare|ano=1603|gênero=tragédia|descrição=a tragédia do ciúme de Otelo, Desdêmona e Iago|aliases=otelo
Os Lusíadas|autor=Luís de Camões|ano=1572|gênero=poema épico|descrição=epopeia das navegações portuguesas, centrada em Vasco da Gama|aliases=os lusiadas,lusíadas
A Divina Comédia|autor=Dante Alighieri|ano=1320|gênero=poema épico|descrição=viagem de Dante pelo Inferno, Purgatório e Paraíso, guiado por Virgílio e Beatriz|aliases=a divina comedia,divina comédia
Ilíada|autor=Homero|ano=século VIII a.C.|gênero=poema épico|descrição=últimos dias da Guerra de Troia e a ira de Aquiles|aliases=iliada
Odisseia|autor=Homero|ano=século VIII a.C.|gênero=poema épico|descrição=o retorno de Ulisses a Ítaca após a Guerra de Troia|aliases=odisseia
1984|autor=George Orwell|ano=1949|gênero=distopia|descrição=o Grande Irmão vigia tudo em Oceânia; criou o conceito de duplipensar|aliases=1984,george orwell
A Revolução dos Bichos|autor=George Orwell|ano=1945|gênero=fábula política|descrição=animais da granja se rebelam e criam uma tirania|aliases=a revolucao dos bichos,fazenda dos animais,animal farm
O Senhor dos Anéis|autor=J. R. R. Tolkien|ano=1954|gênero=fantasia|descrição=trilogia sobre o Um Anel e a Terra Média, com Frodo e Gandalf|aliases=senhor dos aneis,o senhor dos anéis
O Hobbit|autor=J. R. R. Tolkien|ano=1937|gênero=fantasia|descrição=aventura de Bilbo Bolseiro com os anões e o dragão Smaug|aliases=o hobbit
Harry Potter e a Pedra Filosofal|autor=J. K. Rowling|ano=1997|gênero=fantasia|descrição=primeiro livro da saga do jovem bruxo em Hogwarts|aliases=harry potter
O Pequeno Príncipe|autor=Antoine de Saint-Exupéry|ano=1943|gênero=fábula poética|descrição=história do piloto no deserto e do menino de outro planeta|aliases=pequeno principe,o pequeno príncipe
Cem Anos de Solidão|autor=Gabriel García Márquez|ano=1967|gênero=realismo mágico|descrição=saga da família Buendía em Macondo|aliases=cem anos de solidao
Orgulho e Preconceito|autor=Jane Austen|ano=1813|gênero=romance|descrição=Elizabeth Bennet e o Sr. Darcy na Inglaterra georgiana|aliases=orgulho e preconceito
Jane Eyre|autor=Charlotte Brontë|ano=1847|gênero=romance|descrição=história da governanta Jane Eyre e de Rochester|aliases=jane eyre
O Morro dos Ventos Uivantes|autor=Emily Brontë|ano=1847|gênero=romance|descrição=amor destrutivo de Heathcliff e Catherine|aliases=morro dos ventos uivantes
Moby Dick|autor=Herman Melville|ano=1851|gênero=romance|descrição=a caçada do capitão Ahab à baleia branca|aliases=moby dick
Crime e Castigo|autor=Fiodor Dostoiévski|ano=1866|gênero=romance|descrição=Raskólnikov assassina uma velha usurária e enfrenta a culpa|aliases=crime e castigo
Guerra e Paz|autor=Leon Tolstói|ano=1869|gênero=romance histórico|descrição=a sociedade russa durante as guerras napoleônicas|aliases=guerra e paz
Anna Karenina|autor=Leon Tolstói|ano=1878|gênero=romance|descrição=a tragédia do adultério de Anna na Rússia aristocrática|aliases=anna karenina
Ulisses|autor=James Joyce|ano=1922|gênero=romance|descrição=um dia em Dublin, em paralelo com a Odisseia|aliases=ulisses
O Processo|autor=Franz Kafka|ano=1925|gênero=romance|descrição=Josef K. é processado por um crime que não conhece|aliases=o processo
A Metamorfose|autor=Franz Kafka|ano=1915|gênero=novela|descrição=Gregor Samsa acorda transformado em inseto|aliases=a metamorfose
O Estrangeiro|autor=Albert Camus|ano=1942|gênero=romance|descrição=Meursault e o absurdo existencial|aliases=o estrangeiro
O Grande Gatsby|autor=F. Scott Fitzgerald|ano=1925|gênero=romance|descrição=a Era do Jazz e a obsessão de Gatsby por Daisy|aliases=grande gatsby
Admirável Mundo Novo|autor=Aldous Huxley|ano=1932|gênero=distopia|descrição=sociedade controlada por engenharia genética e soma|aliases=admiravel mundo novo
Fahrenheit 451|autor=Ray Bradbury|ano=1953|gênero=distopia|descrição=bombeiros que queimam livros em uma sociedade censora|aliases=fahrenheit 451
Ensaio sobre a Cegueira|autor=José Saramago|ano=1995|gênero=romance|descrição=epidemia de cegueira branca em uma cidade sem nome|aliases=ensaio sobre a cegueira
Memorial do Convento|autor=José Saramago|ano=1982|gênero=romance histórico|descrição=construção do convento de Mafra e o casal Baltasar e Blimunda|aliases=memorial do convento
Mensagem|autor=Fernando Pessoa|ano=1934|gênero=poesia|descrição=único livro publicado em vida por Pessoa, sobre o sebastianismo|aliases=mensagem
O Príncipe|autor=Nicolau Maquiavel|ano=1532|gênero=tratado político|descrição=manual de poder que originou o termo maquiavélico|aliases=o principe
A Origem das Espécies|autor=Charles Darwin|ano=1859|gênero=tratado científico|descrição=apresenta a teoria da evolução por seleção natural|aliases=origem das especies
Sapiens|autor=Yuval Noah Harari|ano=2011|gênero=divulgação histórica|descrição=história da humanidade, da revolução cognitiva à científica|aliases=sapiens
"""

FILMES = """
Cidadão Kane|diretor=Orson Welles|ano=1941|descrição=retrato do magnata da imprensa Charles Foster Kane, frequentemente eleito o melhor filme da história|aliases=citizen kane,cidadao kane
O Poderoso Chefão|diretor=Francis Ford Coppola|ano=1972|descrição=a saga da família Corleone, com Marlon Brando e Al Pacino|aliases=o poderoso chefao,godfather
O Poderoso Chefão II|diretor=Francis Ford Coppola|ano=1974|descrição=continuação com o passado de Vito Corleone e a ascensão de Michael|aliases=poderoso chefao 2
Pulp Fiction|diretor=Quentin Tarantino|ano=1994|descrição=narrativa não linear com Vincent Vega e Jules Winnfield|aliases=pulp fiction
Titanic|diretor=James Cameron|ano=1997|descrição=romance a bordo do navio que naufragou em 1912, ganhador de 11 Oscars|aliases=titanic
Avatar|diretor=James Cameron|ano=2009|descrição=franquia de ficção científica em Pandora, recordista de bilheteria|aliases=avatar
E.T. o Extraterrestre|diretor=Steven Spielberg|ano=1982|descrição=o menino Elliott e o alienígena perdido|aliases=et,o extraterrestre
Tubarão|diretor=Steven Spielberg|ano=1975|descrição=o tubarão branco que aterroriza a ilha de Amity|aliases=tubarao
Jurassic Park|diretor=Steven Spielberg|ano=1993|descrição=dinossauros clonados em um parque temático|aliases=jurassic park,parque dos dinossauros
A Lista de Schindler|diretor=Steven Spielberg|ano=1993|descrição=Oskar Schindler salva judeus do Holocausto|aliases=a lista de schindler
Star Wars|diretor=George Lucas|ano=1977|descrição=Luke Skywalker, Darth Vader e a Força, início da saga espacial|aliases=star wars,guerra nas estrelas
Matrix|diretor=irmãs Wachowski|ano=1999|descrição=Neo descobre que vive em uma simulação, com a pílula vermelha e azul|aliases=matrix
Psicose|diretor=Alfred Hitchcock|ano=1960|descrição=o Motel Bates e a cena do chuveiro, com Norman Bates|aliases=psicose
Um Corpo que Cai|diretor=Alfred Hitchcock|ano=1958|descrição=o medo de altura de Scottie Ferguson em Vertigo|aliases=um corpo que cai,vertigo
2001: Uma Odisseia no Espaço|diretor=Stanley Kubrick|ano=1968|descrição=a evolução humana guiada pelo monolito e o computador HAL 9000|aliases=2001,odisseia no espaco
O Iluminado|diretor=Stanley Kubrick|ano=1980|descrição=o Hotel Overlook e a loucura de Jack Torrance|aliases=the shining,o iluminado
Laranja Mecânica|diretor=Stanley Kubrick|ano=1971|descrição=Alex DeLarge e a ultraviolência em Londres futurista|aliases=laranja mecanica
Cidade de Deus|diretor=Fernando Meirelles|ano=2002|descrição=retrato da violência na favela carioca, com Zé Pequeno e Buscapé|aliases=cidade de deus
Central do Brasil|diretor=Walter Salles|ano=1998|descrição=Dora e o menino Josué cruzando o Brasil em busca do pai|aliases=central do brasil
Tropa de Elite|diretor=José Padilha|ano=2007|descrição=o capitão Nascimento e o BOPE no Rio de Janeiro|aliases=tropa de elite
Bacurau|diretor=Kleber Mendonça Filho e Juliano Dornelles|ano=2019|descrição=distopia sobre um vilarejo do sertão apagado do mapa|aliases=bacurau
O Auto da Compadecida|diretor=Guel Arraes|ano=2000|descrição=comédia com João Grilo e Chicó, de Ariano Suassuna|aliases=auto da compadecida
Dona Flor e Seus Dois Maridos (filme)|diretor=Bruno Barreto|ano=1976|descrição=adaptação do romance de Jorge Amado, com Sônia Braga|aliases=dona flor filme
Parasita|diretor=Bong Joon-ho|ano=2019|descrição=primeiro filme de língua não inglesa a ganhar o Oscar de melhor filme|aliases=parasita,parasite
Oppenheimer|diretor=Christopher Nolan|ano=2023|descrição=biografia de J. Robert Oppenheimer e a bomba atômica, vencedor do Oscar de 2024|aliases=oppenheimer
A Origem|diretor=Christopher Nolan|ano=2010|descrição=roubo de segredos dentro dos sonhos com Dom Cobb|aliases=a origem,inception
Interestelar|diretor=Christopher Nolan|ano=2014|descrição=viagem espacial em busca de um novo lar para a humanidade, com buracos negros|aliases=interestelar
Coringa|diretor=Todd Phillips|ano=2019|descrição=origem do vilão de Gotham com Joaquin Phoenix|aliases=coringa,joker
Vingadores: Ultimato|diretor=Irmãos Russo|ano=2019|descrição=conclusão da saga do Infinito, com o estalo de Thanos revertido|aliases=vingadores ultimato
De Volta para o Futuro|diretor=Robert Zemeckis|ano=1985|descrição=Marty McFly e Doc Brown com o DeLorean que viaja no tempo|aliases=de volta para o futuro
O Rei Leão|diretor=Roger Allers e Rob Minkoff|ano=1994|descrição=Simba e a savana africana, animação da Disney|aliases=rei leao
Toy Story|diretor=John Lasseter|ano=1995|descrição=primeira animação totalmente em CGI, com Woody e Buzz|aliases=toy story
A Bela e a Fera|diretor=Gary Trousdale e Kirk Wise|ano=1991|descrição=animação da Disney indicada ao Oscar de melhor filme|aliases=bela e a fera
Frozen|diretor=Chris Buck e Jennifer Lee|ano=2013|descrição=Elsa, Anna e a música Let It Go|aliases=frozen,uma aventura congelante
O Senhor dos Anéis: O Retorno do Rei|diretor=Peter Jackson|ano=2003|descrição=conclusão da trilogia, com 11 Oscars|aliases=retorno do rei
Forrest Gump|diretor=Robert Zemeckis|ano=1994|descrição=a vida de Forrest atravessando a história americana, com Tom Hanks|aliases=forrest gump
A Vida é Bela|diretor=Roberto Benigni|ano=1997|descrição=um pai protege o filho em um campo de concentração|aliases=a vida e bela,vida é bela
Cidade dos Sonhos (La La Land)|diretor=Damien Chazelle|ano=2016|descrição=musical sobre jazz em Los Angeles com Ryan Gosling e Emma Stone|aliases=la la land,cidade dos sonhos
Bacurau (2019) x|diretor=x|ano=0
"""

ARTES = """
Mona Lisa|tipo=pintura|autor=Leonardo da Vinci|ano=1503 a 1506|local=Museu do Louvre, Paris|descrição=retrato de Lisa Gherardini, a obra mais famosa do mundo|aliases=mona lisa,gioconda
A Última Ceia|tipo=pintura|autor=Leonardo da Vinci|ano=1495 a 1498|local=Milão, Itália|descrição=mural no refeitório de Santa Maria delle Grazie|aliases=ultima ceia,a santa ceia
A Criação de Adão|tipo=pintura|autor=Michelangelo|ano=1512|local=Capela Sistina, Vaticano|descrição=afresco em que Deus toca o dedo de Adão|aliases=criacao de adao
Davi|tipo=escultura|autor=Michelangelo|ano=1504|local=Galleria dell'Accademia, Florença|descrição=estátua de mármore de 5,17 metros do herói bíblico|aliases=davi de michelangelo
Noite Estrelada|tipo=pintura|autor=Vincent van Gogh|ano=1889|local=Museu de Arte Moderna de Nova York|descrição=paisagem noturna pintada no asilo de Saint-Rémy|aliases=noite estrelada,a noite estrelada
Os Girassóis|tipo=pintura|autor=Vincent van Gogh|ano=1888|local=National Gallery, Londres|descrição=série de telas com girassóis em um vaso|aliases=girassois,os girassois
O Grito|tipo=pintura|autor=Edvard Munch|ano=1893|local=Galeria Nacional de Oslo|descrição=expressão do existencialismo e do expressionismo, com um céu vermelho|aliases=o grito
Guernica|tipo=pintura|autor=Pablo Picasso|ano=1937|local=Museu Reina Sofia, Madri|descrição=denúncia do bombardeio da cidade basca na Guerra Civil Espanhola|aliases=guernica
A Persistência da Memória|tipo=pintura|autor=Salvador Dalí|ano=1931|local=MoMA, Nova York|descrição=os relógios derretidos do surrealismo|aliases=persistencia da memoria,relogios derretidos
O Beijo|tipo=pintura|autor=Gustav Klimt|ano=1908|local=Belvedere, Viena|descrição=casal abraçado em ouro, símbolo da secessão vienense|aliases=o beijo
Moça com Brinco de Pérola|tipo=pintura|autor=Johannes Vermeer|ano=1665|local=Mauritshuis, Haia|descrição=retrato de uma jovem com brinco de pérola, exemplo do barroco holandês|aliases=moca com brinco de perola
O Nascimento de Vênus|tipo=pintura|autor=Sandro Botticelli|ano=1486|local=Galeria Uffizi, Florença|descrição=a deusa saindo do mar em uma concha|aliases=nascimento de venus
A Escola de Atenas|tipo=pintura|autor=Rafael|ano=1511|local=Palácio Apostólico, Vaticano|descrição=afresco com Platão e Aristóteles, ícone do Renascimento|aliases=escola de atenas
Impressão, Nascer do Sol|tipo=pintura|autor=Claude Monet|ano=1872|local=Museu Marmottan, Paris|descrição=obra que deu nome ao movimento impressionista|aliases=impressao nascer do sol
O Jardim das Delícias Terrenas|tipo=pintura|autor=Hieronymus Bosch|ano=1503 (aprox.)|local=Museu do Prado, Madri|descrição=tríptico fantástico do Renascimento nórdico|aliases=jardim das delicias
Abaporu|tipo=pintura|autor=Tarsila do Amaral|ano=1928|local=Museu de Arte Latino-Americana de Buenos Aires|descrição=tela que inspirou o Manifesto Antropofágico de Oswald de Andrade|aliases=abaporu
Operários|tipo=pintura|autor=Tarsila do Amaral|ano=1933|local=Palácio Boa Vista, Campos do Jordão|descrição=retrato da classe operária paulista|aliases=operarios
O Lavrador de Café|tipo=pintura|autor=Cândido Portinari|ano=1934|local=Museu de Arte de São Paulo|descrição=retrato do trabalhador rural brasileiro|aliases=lavrador de cafe
Guerra e Paz|tipo=pintura|autor=Cândido Portinari|ano=1956|local=Sede da ONU, Nova York|descrição=painéis doados pelo Brasil à ONU|aliases=guerra e paz portinari
Independência ou Morte|tipo=pintura|autor=Pedro Américo|ano=1888|local=Museu Paulista, São Paulo|descrição=o grito do Ipiranga, também chamada de Grito do Ipiranga|aliases=independencia ou morte,grito do ipiranga
A Primeira Missa no Brasil|tipo=pintura|autor=Victor Meirelles|ano=1861|local=Museu Nacional de Belas Artes, Rio de Janeiro|descrição=primeira grande tela histórica brasileira|aliases=primeira missa no brasil
A Negra|tipo=pintura|autor=Tarsila do Amaral|ano=1923|local=Museu de Arte Contemporânea da USP|descrição=tela modernista de forte geometrização|aliases=a negra
"""

MUSICA = """
The Beatles|tipo=banda|origem=Liverpool, Inglaterra|formação=1960|integrantes=John Lennon, Paul McCartney, George Harrison e Ringo Starr|descrição=banda mais influente da história do rock, com 13 álbuns de estúdio|aliases=beatles
Rolling Stones|tipo=banda|origem=Londres, Inglaterra|formação=1962|integrantes=Mick Jagger, Keith Richards, Ronnie Wood e Charlie Watts (até 2021)|descrição=banda britânica de rock com mais de 60 anos de estrada|aliases=rolling stones,stones
Queen|tipo=banda|origem=Londres, Inglaterra|formação=1970|integrantes=Freddie Mercury, Brian May, Roger Taylor e John Deacon|descrição=banda de rock com Bohemian Rhapsody e o show de Live Aid|aliases=queen
Pink Floyd|tipo=banda|origem=Londres, Inglaterra|formação=1965|integrantes=Syd Barrett, Roger Waters, David Gilmour, Nick Mason e Richard Wright|descrição=banda de rock progressivo, com The Dark Side of the Moon|aliases=pink floyd
Nirvana|tipo=banda|origem=Aberdeen, Estados Unidos|formação=1987|integrantes=Kurt Cobain, Krist Novoselic e Dave Grohl|descrição=banda que popularizou o grunge com Nevermind|aliases=nirvana
Led Zeppelin|tipo=banda|origem=Londres, Inglaterra|formação=1968|integrantes=Robert Plant, Jimmy Page, John Paul Jones e John Bonham|descrição=banda de hard rock com Stairway to Heaven|aliases=led zeppelin
U2|tipo=banda|origem=Dublin, Irlanda|formação=1976|integrantes=Bono, The Edge, Adam Clayton e Larry Mullen Jr.|descrição=banda irlandesa de rock com ativismo político|aliases=u2
ABBA|tipo=banda|origem=Estocolmo, Suécia|formação=1972|integrantes=Agnetha, Björn, Benny e Anni-Frid|descrição=grupo sueco de pop, vencedor do Eurovision em 1974|aliases=abba
Legião Urbana|tipo=banda|origem=Brasília|formação=1982|integrantes=Renato Russo, Dado Villa-Lobos e Marcelo Bonfá|descrição=banda de rock brasileira com Que País É Este e Tempo Perdido|aliases=legiao urbana
Titãs|tipo=banda|origem=São Paulo|formação=1982|integrantes=Arnaldo Antunes, Nando Reis, Branco Mello, Sérgio Britto e outros|descrição=banda de rock brasileira com Comida e Epitáfio|aliases=titas
Barão Vermelho|tipo=banda|origem=Rio de Janeiro|formação=1981|integrantes=Cazuza, Frejat, Dé, Maurício e Guto|descrição=banda de rock com Exagerado, de Cazuza|aliases=barao vermelho
Os Mutantes|tipo=banda|origem=São Paulo|formação=1966|integrantes=Rita Lee, Arnaldo Baptista e Sérgio Dias|descrição=banda tropicalista que misturou rock e psicodelia|aliases=os mutantes
Michael Jackson|tipo=cantor|origem=Gary, Estados Unidos|nascimento=1958|morte=2009|descrição=o Rei do Pop, com Thriller, o álbum mais vendido da história|aliases=michael jackson,rei do pop
Elvis Presley|tipo=cantor|origem=Tupelo, Estados Unidos|nascimento=1935|morte=1977|descrição=o Rei do Rock, ícone dos anos 1950|aliases=elvis,elvis presley,rei do rock
Madonna|tipo=cantor|origem=Bay City, Estados Unidos|nascimento=1958|descrição=a Rainha do Pop, com Like a Virgin e Vogue|aliases=madonna
Freddie Mercury|tipo=cantor|origem=Zanzibar (nascido Farrokh Bulsara)|nascimento=1946|morte=1991|descrição=vocalista do Queen, autor de Bohemian Rhapsody|aliases=freddie mercury
Bob Marley|tipo=cantor|origem=Nine Mile, Jamaica|nascimento=1945|morte=1981|descrição=ícone do reggae com No Woman, No Cry|aliases=bob marley
John Lennon|tipo=cantor|origem=Liverpool, Inglaterra|nascimento=1940|morte=1980|descrição=ex-Beatle e ativista, autor de Imagine|aliases=john lennon
Paul McCartney|tipo=cantor|origem=Liverpool, Inglaterra|nascimento=1942|descrição=ex-Beatle, autor de Hey Jude e Let It Be|aliases=paul mccartney
Tom Jobim|tipo=compositor|origem=Rio de Janeiro|nascimento=1927|morte=1994|descrição=maestro da bossa nova e coautor de Garota de Ipanema|aliases=tom jobim,antonio carlos jobim
Vinicius de Moraes|tipo=compositor|origem=Rio de Janeiro|nascimento=1913|morte=1980|descrição=poeta e parceiro de Tom Jobim em Garota de Ipanema|aliases=vinicius de moraes
Garota de Ipanema|tipo=canção|autor=Tom Jobim e Vinicius de Moraes|ano=1962|descrição=uma das músicas brasileiras mais gravadas do mundo, inspirada em Helô Pinheiro|aliases=garota de ipanema,girl from ipanema
Chico Buarque|tipo=cantor|origem=Rio de Janeiro|nascimento=1944|descrição=cantor e compositor, autor de Construção e Apesar de Você|aliases=chico buarque
Caetano Veloso|tipo=cantor|origem=Santo Amaro da Purificação, Bahia|nascimento=1942|descrição=fundador do tropicalismo com Alegria, Alegria|aliases=caetano veloso
Gilberto Gil|tipo=cantor|origem=Salvador|nascimento=1942|descrição=tropicalista e ex-ministro da Cultura, com Aquele Abraço|aliases=gilberto gil
Elis Regina|tipo=cantor|origem=Porto Alegre|nascimento=1945|morte=1982|descrição=a Pimentinha, uma das maiores intérpretes da MPB|aliases=elis regina
Luiz Gonzaga|tipo=cantor|origem=Exu, Pernambuco|nascimento=1912|morte=1989|descrição=o Rei do Baião, autor de Asa Branca|aliases=luiz gonzaga,rei do baião
Raul Seixas|tipo=cantor|origem=Salvador|nascimento=1945|morte=1989|descrição=o Maluco Beleza, autor de Metamorfose Ambulante|aliases=raul seixas
Tim Maia|tipo=cantor|origem=Rio de Janeiro|nascimento=1942|morte=1998|descrição=pioneiro da soul music brasileira, com Você e Eu|aliases=tim maia
Cartola|tipo=cantor|origem=Rio de Janeiro|nascimento=1908|morte=1980|descrição=sambista fundador da Mangueira, autor de As Rosas Não Falam|aliases=cartola
Pixinguinha|tipo=compositor|origem=Rio de Janeiro|nascimento=1897|morte=1973|descrição=pioneiro do choro, autor de Carinhoso|aliases=pixinguinha
Anitta|tipo=cantor|origem=Rio de Janeiro|nascimento=1993|descrição=cantora de pop e funk que levou o ritmo brasileiro ao mundo|aliases=anitta
Ivete Sangalo|tipo=cantor|origem=Juazeiro, Bahia|nascimento=1972|descrição=cantora de axé e uma das maiores vendedoras de shows do Brasil|aliases=ivete sangalo
Ludwig van Beethoven|tipo=compositor|origem=Bonn, Alemanha|nascimento=1770|morte=1827|descrição=compositor da Nona Sinfonia e da Ode à Alegria, mesmo surdo|aliases=beethoven
Wolfgang Amadeus Mozart|tipo=compositor|origem=Salzburgo, Áustria|nascimento=1756|morte=1791|descrição=prodigio austríaco com mais de 600 obras, como A Flauta Mágica|aliases=mozart
Johann Sebastian Bach|tipo=compositor|origem=Eisenach, Alemanha|nascimento=1685|morte=1750|descrição=mestre do barroco, com as Variações Goldberg e a Paixão Segundo São Mateus|aliases=bach
Frédéric Chopin|tipo=compositor|origem=Polônia|nascimento=1810|morte=1849|descrição=compositor de noturnos e polonaises para piano|aliases=chopin
Pyotr Tchaikovsky|tipo=compositor|origem=Votkinsk, Rússia|nascimento=1840|morte=1893|descrição=autor de O Lago dos Cisnes e O Quebra-Nozes|aliases=tchaikovsky,chaikovsky
Heitor Villa-Lobos|tipo=compositor|origem=Rio de Janeiro|nascimento=1887|morte=1959|descrição=maior compositor brasileiro, autor das Bachianas Brasileiras|aliases=villa-lobos,villa lobos
Carlos Gomes|tipo=compositor|origem=Campinas|nascimento=1836|morte=1896|descrição=compositor da ópera O Guarani|aliases=carlos gomes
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
    for bloco, tipo in ((LIVROS, "obra literária"), (FILMES, "filme"),
                        (ARTES, "obra de arte"), (MUSICA, "música")):
        for linha in bloco.strip().splitlines():
            linha = linha.strip()
            if not linha:
                continue
            item = _attrs(linha)
            if set(item["a"]) <= {"diretor", "ano"} and item["a"].get("ano") == "0":
                continue                       # linha de rascunho
            item["t"] = item["a"].pop("tipo", tipo)
            entidades.append(item)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"categoria": "cultura", "entidades": entidades},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(entidades)} entidades")


if __name__ == "__main__":
    main()
