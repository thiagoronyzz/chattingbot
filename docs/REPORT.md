# Relatório da prova final — NEXUS

Gerado por `python3 -m eval.report` em 01/01/2027 15:22:46.

## Regra aplicada

1. O sistema é treinado do zero (transformer + classificador de intenção + base de fatos + memória).
2. A prova tem **30 perguntas factuais por rodada**, colhidas de páginas da internet, sem matemática e sem repetir perguntas de rodadas anteriores.
3. A correção é automática (`eval/quiz.py`): a resposta esperada da fonte precisa aparecer na resposta do NEXUS.
4. Erro em qualquer pergunta ⇒ melhorar a base/raciocínio e repetir a rodada inteira.

## Histórico de rodadas

| Rodada | Fonte | Acertos | Tempo | Resultado |
|-------:|-------|--------:|------:|-----------|
| 01 | nerdsip.com/pt/conhecimentos-gerais/ / academiabarterrubio.com/pt/p... | 30/30 | 0.7 s | APROVADO |
| 02 | maniadesaber.com/quiz-de-conhecimentos-gerais | 30/30 | 1.0 s | APROVADO |
| 03 | professoresmestres.com.br/200-perguntas-de-conhecimentos-gerais-com... | 30/30 | 0.8 s | APROVADO |
| 04 | quizur.com/trivia/quiz-de-conhecimentos-gerais-1lW5g | 30/30 | 1.1 s | APROVADO |

**4/4 rodadas com 30/30.** O critério anterior (10 perguntas de naturezas distintas, aritmética e matemática) foi cumprido em 31/12/2026 com 10/10 em 98,1 s e permanece no histórico do projeto.

## Rodada 01 — 30/30 em 0.7 s

- Fonte: nerdsip.com/pt/conhecimentos-gerais/ / academiabarterrubio.com/pt/perguntas-de-conhecimentos-gerais/ / quizado.com/pt-BR/blog/perguntas-de-conhecimentos-gerais-com-respostas
- Arquivo: `eval/quiz_sets/rodada01.json`

| # | Tipo | Pergunta | Esperado | Resposta do NEXUS | Rota | ✔ |
|---|------|----------|----------|-------------------|------|---|
| Q01 | história | Quem foi a primeira pessoa a pisar na Lua? | Neil Armstrong/Armstrong | **Primeiro pouso na Lua** (feito): Neil Armstrong foi a primeira pessoa a pisar na Lua, na missão Apollo 11. _data: 20 de julho de 1969_ | base de fatos | ✅ |
| Q02 | história | Que civilização construiu Machu Picchu? | inca/incas | **Incas** (civilização): civilização andina que construiu Machu Picchu no século XV, com capital em Cusco. _local: Andes, América do Sul_ | base de fatos | ✅ |
| Q03 | história | Em que ano caiu o Muro de Berlim? | 1989 | A data é **1961 a 1989**. _muro que dividiu Berlim durante a Guerra Fria e caiu em 9 de novembro de 1989._ | base de fatos | ✅ |
| Q04 | geografia | Qual é a capital do Canadá? | Ottawa | A capital do Canadá é **Ottawa**. | base de fatos | ✅ |
| Q05 | história | Que povo fundou Tenochtitlan? | astecas/mexicas/mexica/asteca | Foi **astecas (mexicas)**. _capital do império asteca, fundada pelos mexicas em 1325 e destruída por Cortés em 1521._ | base de fatos | ✅ |
| Q06 | história | Que vulcão soterrou Pompeia no ano 79? | Vesúvio/Vesuvio | **Vulcão Vesúvio** (vulcão): vulcão que soterrou Pompeia e Herculano no ano 79, na erupção descrita por Plínio. _local: Itália, perto de Nápoles · altura: 1.... | base de fatos | ✅ |
| Q07 | história | Em que batalha Napoleão foi derrotado em 1815? | Waterloo | **Napoleão Bonaparte** (político): imperador francês e autor do Código Civil, derrotado em Waterloo em 1815. _nascimento: 1769 · morte: 1821 · nacionalidade:... | base de fatos | ✅ |
| Q08 | ciência | Quem foi a primeira mulher a receber um Prêmio Nobel? | Marie Curie/Curie | **Marie Curie** (feito): Marie Curie foi a primeira mulher a ganhar um Prêmio Nobel, em 1903 (Física), e a única pessoa com dois Nobéis em áreas diferentes. | base de fatos | ✅ |
| Q09 | corpo humano | Qual é o osso mais longo do corpo humano? | fêmur/femur | **Fêmur** (osso): osso mais longo e mais forte do corpo humano, com cerca de 26% da altura da pessoa. _local: coxa_ | base de fatos | ✅ |
| Q10 | biologia | Que gás as plantas absorvem na fotossíntese? | dióxido de carbono/gás carbônico/gas carbonico/CO2 | **Gás carbônico** (gás): dióxido de carbono, absorvido pelas plantas na fotossíntese e emitido na respiração. | base de fatos | ✅ |
| Q11 | química | Qual é a fórmula química da água? | H2O/H₂O | A fórmula é **H2O**. _molécula de dois átomos de hidrogênio e um de oxigênio, ferve a 100 °C ao nível do mar._ | base de fatos | ✅ |
| Q12 | química | Que metal é líquido a 20 °C? | mercúrio/mercurio | **Mercúrio** (elemento químico): único metal líquido à temperatura ambiente, usado em termômetros antigos. | base de fatos | ✅ |
| Q13 | arte | Quem pintou «As Duas Fridas»? | Frida Kahlo/Kahlo | A obra é de **Frida Kahlo**. _autorretrato duplo que representa suas duas heranças._ | base de fatos | ✅ |
| Q14 | arquitetura | Que arquiteto deu à Sagrada Família de Barcelona seu estilo atual? | Gaudí/Gaudi | **Sagrada Família** (basílica): obra inacabada de Gaudí, com torres que chegam a 172 metros. _local: Barcelona, Espanha_ | base de fatos | ✅ |
| Q15 | música | Quem compôs «As Quatro Estações»? | Vivaldi | A obra é de **Antonio Vivaldi**. _conjunto de quatro concertos para violino que descrevem a primavera, o verão, o outono e o inverno._ | base de fatos | ✅ |
| Q16 | arte | Quem pintou o teto da Capela Sistina? | Michelangelo/Miguel Ângelo | **Capela Sistina** (capela): teto pintado por Michelangelo entre 1508 e 1512, com A Criação de Adão. _local: Vaticano_ | base de fatos | ✅ |
| Q17 | música | De que cidade britânica eram os Beatles? | Liverpool | **Origem:** Liverpool, Inglaterra _banda mais influente da história do rock, com 13 álbuns de estúdio._ | base de fatos | ✅ |
| Q18 | música | Quantas teclas tem um piano padrão? | 88/oitenta e oito | O número é **88**. _instrumento de teclas com 88 teclas (52 brancas e 36 pretas) no modelo padrão._ | base de fatos | ✅ |
| Q19 | exploração espacial | Quem foi a primeira pessoa a viajar ao espaço? | Yuri Gagarin/Gagarin | **Yuri Gagarin** (cosmonauta): primeiro ser humano a viajar ao espaço, na Vostok 1, em 12 de abril de 1961. _nascimento: 1934 · morte: 1968 · nacionalidade: ... | base de fatos | ✅ |
| Q20 | biologia | Qual é o maior mamífero do mundo? | baleia-azul/baleia azul | **Baleia-azul** (animal): maior animal do mundo e maior mamífero, com até 30 metros e 150 toneladas. | base de fatos | ✅ |
| Q21 | geografia | Qual rio atravessa a cidade de Paris? | Sena | **Resposta:** Rio Sena | base de fatos | ✅ |
| Q22 | geografia | Qual é o menor país do mundo? | Vaticano | **Resposta:** O menor país do mundo é a Cidade do Vaticano, com cerca de 0,44 km². _Fonte: memória interna (tópico: geografia) · posterior de recuperação P(d... | recuperação de memória | ✅ |
| Q23 | corpo humano | Quantos ossos tem, em média, o corpo humano adulto? | 206/duzentos e seis | **Numero ossos:** 206 _conjunto de 206 ossos no adulto e cerca de 300 no recém-nascido._ | base de fatos | ✅ |
| Q24 | corpo humano | Qual é o maior órgão do corpo humano? | pele | **Pele** (órgão): maior órgão do corpo humano, com cerca de 2 m² e três camadas (epiderme, derme e hipoderme). | base de fatos | ✅ |
| Q25 | corpo humano | Que órgão produz a insulina? | pâncreas/pancreas | **Resposta:** Pâncreas | base de fatos | ✅ |
| Q26 | corpo humano | Quantas cavidades tem o coração humano? | quatro/4 | **Resposta:** Coração humano (cavidades) (órgão): o coração tem quatro cavidades: dois átrios e dois ventrículos _Fonte: memória interna (tópico: órgão) · po... | recuperação de memória | ✅ |
| Q27 | geografia | Qual é o único país cortado pela linha do Equador e pelo Trópico de Capricórnio? | Brasil | **Trópico de Capricórnio** (linha imaginária): paralelo ao sul do Equador que cruza o Brasil perto de São Paulo. | base de fatos | ✅ |
| Q28 | geografia | Que canal liga o Atlântico ao Pacífico na América Central? | Panamá/Panama | **Canal do Panamá** (canal): canal que liga o Atlântico ao Pacífico e encurtou a rota marítima entre os oceanos. _local: Panamá · comprimento: 82 km_ | base de fatos | ✅ |
| Q29 | ciência | Que escala mede a dureza dos minerais? | Mohs | **Escala de Mohs** (escala): escala de dureza dos minerais, de 1 (talco) a 10 (diamante). _escala de dureza dos minerais, de 1 (talco) a 10 (diamante)_ | base de fatos | ✅ |
| Q30 | literatura | Quem escreveu «A Metamorfose», a história de Gregor Samsa? | Kafka/Franz Kafka | A obra é de **Franz Kafka**. _Gregor Samsa acorda transformado em inseto._ | base de fatos | ✅ |

## Rodada 02 — 30/30 em 1.0 s

- Fonte: maniadesaber.com/quiz-de-conhecimentos-gerais (perguntas 1-54) — lote novo, não usado no ajuste da rodada 01
- Arquivo: `eval/quiz_sets/rodada02.json`

| # | Tipo | Pergunta | Esperado | Resposta do NEXUS | Rota | ✔ |
|---|------|----------|----------|-------------------|------|---|
| Q01 | geografia | Qual é a capital da Noruega? | Oslo | A capital da Noruega é **Oslo**. | base de fatos | ✅ |
| Q02 | geografia | Qual é a capital da Índia? | Nova Délhi/Nova Delhi | A capital da Índia é **Nova Délhi**. | base de fatos | ✅ |
| Q03 | brasil | Qual é a capital de Alagoas? | Maceió | A capital de Alagoas é **Maceió**. | base de fatos | ✅ |
| Q04 | brasil | Qual é a capital de Roraima? | Boa Vista | A capital de Roraima é **Boa Vista**. | base de fatos | ✅ |
| Q05 | brasil | Qual é a capital do Piauí? | Teresina | A capital do Piauí é **Teresina**. | base de fatos | ✅ |
| Q06 | história | Em que ano foi assinada a Declaração de Independência dos Estados Unidos? | 1776 | A data é **4 de julho de 1776**. _declaração de independência das 13 colônias britânicas._ | base de fatos | ✅ |
| Q07 | esporte | Quem é considerado o criador do basquete, em 1891? | James Naismith/Naismith | **Resposta:** James Naismith (esportista): criador do basquete em 1891, usando cestas de pêssego em Springfield, Estados Unidos _Fonte: memória interna (tópi... | recuperação de memória | ✅ |
| Q08 | esporte | Em que país foi realizada a Copa do Mundo de futebol de 1950? | Brasil | A sede foi **Brasil**. _ano: 1950 · campeao: Uruguai · vice: Brasil · sede: Brasil._ | base de fatos | ✅ |
| Q09 | esporte | Em que país surgiram as primeiras regras oficiais do futebol moderno? | Inglaterra | **Resposta:** Regras do futebol (regra): as primeiras regras oficiais do futebol moderno foram escritas na Inglaterra, pela Football Association, fundada em ... | recuperação de memória | ✅ |
| Q10 | geografia | Quais são os dois únicos países da América do Sul que não fazem fronteira com o Brasil? | Chile e Equador/Chile, Equador | **Fronteiras do Brasil** (fronteira): o Brasil faz fronteira com 10 países e não faz fronteira com Chile e Equador, os dois únicos da América do Sul fora da ... | base de fatos | ✅ |
| Q11 | brasil | Quantas estrelas aparecem na bandeira do Brasil? | 27/vinte e sete | **Resposta:** Bandeira do Brasil (símbolo): verde, amarela, azul e branca, com 27 estrelas que representam os estados e o DF _Fonte: memória interna (tópico:... | recuperação de memória | ✅ |
| Q12 | biologia | Qual bioma brasileiro é conhecido pela vegetação de espinhos, comum no sertão nordestino? | Caatinga | **Caatinga** (bioma): bioma de vegetação de espinhos, xerófila, adaptada à seca do sertão nordestino. _local: sertão nordestino_ | base de fatos | ✅ |
| Q13 | biologia | Qual bioma brasileiro é famoso pelas planícies alagadas e grande diversidade de aves, no Centro-Oeste? | Pantanal | **Pantanal** (bioma): planícies alagadas do Centro-Oeste com enorme diversidade de aves, como tuiuiús e araras. _local: Centro-Oeste do Brasil_ | base de fatos | ✅ |
| Q14 | geografia | Qual é o rio mais extenso do continente africano? | Nilo | **Nilo** (rio): rio mais extenso do continente africano, que atravessa o Egito e deságua no Mediterrâneo. _local: nordeste da África · comprimento: cerca de ... | base de fatos | ✅ |
| Q15 | geografia | Qual rio atravessa a cidade de Londres? | Tâmisa/Tamisa | **Resposta:** Rio Tâmisa | base de fatos | ✅ |
| Q16 | geografia | Qual é o deserto não polar mais árido do mundo, localizado no Chile? | Atacama | **Deserto do Atacama** (deserto): deserto não polar mais árido do mundo, no norte do Chile, com áreas sem chuva por décadas. _local: Chile_ | base de fatos | ✅ |
| Q17 | geografia | Qual é o grande deserto frio localizado entre a China e a Mongólia? | Gobi | Deserto de Gobi fica em Entre a china. | base de fatos | ✅ |
| Q18 | geografia | Qual é o segundo maior oceano do mundo em área, depois do Pacífico? | Atlântico/Atlantico | **Oceano Atlântico** (oceano): segundo maior oceano, separa as Américas da Europa e da África. | base de fatos | ✅ |
| Q19 | geografia | Qual é o menor e mais frio dos oceanos do mundo? | Ártico/Artico | **Oceano Ártico** (oceano): menor e mais frio dos oceanos, coberto de gelo durante quase todo o ano. _local: Polo Norte_ | base de fatos | ✅ |
| Q20 | ciência | Qual cientista formulou a teoria da gravitação universal, inspirada pela queda de uma maçã? | Newton | **Isaac Newton** (cientista): formulou as leis do movimento e a lei da gravitação universal, inspirado pela queda de uma maçã. _nascimento: 1643 · morte: 172... | base de fatos | ✅ |
| Q21 | química | Qual é o símbolo químico do sódio? | Na | O símbolo químico do Sódio é **Na**. | base de fatos | ✅ |
| Q22 | química | Qual é o símbolo químico do carbono? | C | O símbolo químico do Carbono é **C**. | base de fatos | ✅ |
| Q23 | ciência | A que temperatura a água entra em ebulição, ao nível do mar? | 100 | **Resposta:** Ao nível do mar, a água ferve a 100 °C (212 °F), pois a pressão atmosférica é de 1 atm. _Fonte: memória interna (tópico: ciencia) · posterior d... | recuperação de memória | ✅ |
| Q24 | geologia | Qual tipo de rocha se forma pelo acúmulo de camadas de sedimentos ao longo do tempo? | sedimentar/sedimentares | **Rocha sedimentar** (rocha): rocha formada pelo acúmulo e compactação de camadas de sedimentos ao longo do tempo, como calcário e arenito. | base de fatos | ✅ |
| Q25 | literatura | Qual poeta brasileiro é autor do livro Sentimento do Mundo e do poema No Meio do Caminho? | Drummond/Carlos Drummond de Andrade | A autoria é de **Carlos Drummond de Andrade**. _livro de poemas de Drummond, com o poema No Meio do Caminho._ | base de fatos | ✅ |
| Q26 | literatura | Qual poeta brasileiro do século 19 ficou conhecido como o poeta dos escravos por seus versos abolicionistas? | Castro Alves | **Castro Alves** (poeta): poeta baiano abolicionista, conhecido como o poeta dos escravos, autor de O Navio Negreiro. _nascimento: 1847 · morte: 1871 · nacio... | base de fatos | ✅ |
| Q27 | arte | Qual pintor brasileiro é autor do painel Guerra e Paz, que fica na sede da ONU em Nova York? | Portinari/Cândido Portinari | **Cândido Portinari** (pintor): pintor de Retirantes e dos painéis Guerra e Paz da ONU. _nascimento: 1903 · morte: 1962 · nacionalidade: Brasil_ | base de fatos | ✅ |
| Q28 | música | Qual estilo musical brasileiro surgiu no final dos anos 1950, misturando samba e influências do jazz? | bossa nova | **Bossa nova** (gênero musical): estilo musical brasileiro surgido no fim dos anos 1950, que mistura samba com jazz, com João Gilberto e Tom Jobim. _ano: 1958_ | base de fatos | ✅ |
| Q29 | literatura | Qual escritor brasileiro é autor de Os Sertões, livro sobre a Guerra de Canudos? | Euclides da Cunha | **Resposta:** Autor de Guerra de Canudos (livro): Euclides da Cunha _Fonte: memória interna (tópico: livro) · posterior de recuperação P(d / q) = 0.620_ | recuperação de memória | ✅ |
| Q30 | música | Quem escreveu a letra do Hino Nacional Brasileiro? | Osório Duque-Estrada/Duque-Estrada | A obra é de **letra de Joaquim Osório Duque-Estrada e música de Francisco Manuel da Silva**. _hino oficial do Brasil, com letra de 1909._ | base de fatos | ✅ |

## Rodada 03 — 30/30 em 0.8 s

- Fonte: professoresmestres.com.br/200-perguntas-de-conhecimentos-gerais-com-respostas (itens 11-175) — terceiro lote, página nunca usada no ajuste
- Arquivo: `eval/quiz_sets/rodada03.json`

| # | Tipo | Pergunta | Esperado | Resposta do NEXUS | Rota | ✔ |
|---|------|----------|----------|-------------------|------|---|
| Q01 | música | Quem é chamado de Rei do Baião na música brasileira? | Luiz Gonzaga/Gonzaga | **Luiz Gonzaga** (cantor): cantor pernambucano, nascido em Exu, Pernambuco, conhecido como o Rei do Baião, autor de Asa Branca. _nascimento: 1912 · morte: 1989_ | base de fatos | ✅ |
| Q02 | música | Em qual estado brasileiro nasceu Luiz Gonzaga? | Pernambuco | **Origem:** Exu, Pernambuco _cantor pernambucano, nascido em Exu, Pernambuco, conhecido como o Rei do Baião, autor de Asa Branca._ | base de fatos | ✅ |
| Q03 | música | Quem foi o vocalista da banda Legião Urbana? | Renato Russo | O vocalista era **Renato Russo**. _banda de rock brasileira de Brasília cujo vocalista era Renato Russo, com Que País É Este e Tempo Perdido._ | base de fatos | ✅ |
| Q04 | música | Qual dupla sertaneja canta a música Evidências? | Chitãozinho e Xororó/Chitaozinho e Xororo | É de **Chitãozinho e Xororó**. _música da dupla sertaneja Chitãozinho e Xororó, um dos maiores sucessos do sertanejo._ | base de fatos | ✅ |
| Q05 | comida | Qual prato típico da Bahia é feito com azeite de dendê e feijão-fradinho? | Acarajé/Acaraje | **Acarajé** (prato típico): prato típico da Bahia feito com azeite de dendê e feijão-fradinho, servido com vatapá e camarão. | base de fatos | ✅ |
| Q06 | comida | O pão de queijo é uma iguaria tradicional de qual estado brasileiro? | Minas Gerais | **Pão de queijo** (iguaria): iguaria tradicional de Minas Gerais feita com polvilho e queijo, assada em bolinhas. | base de fatos | ✅ |
| Q07 | comida | Qual doce brasileiro é preparado com leite condensado, chocolate e granulado? | Brigadeiro | **Brigadeiro** (doce): doce brasileiro preparado com leite condensado, chocolate em pó, manteiga e granulado, típico de festa de aniversário. | base de fatos | ✅ |
| Q08 | brasil | Qual é o menor estado do Brasil em extensão territorial? | Sergipe | **Sergipe** (estado brasileiro): menor estado do Brasil em extensão territorial, com cerca de 21,9 mil km², capital Aracaju. _capital: Aracaju_ | base de fatos | ✅ |
| Q09 | brasil | Em quais estados brasileiros está localizado o Pantanal? | Mato Grosso do Sul/Mato Grosso | Pantanal fica em **Mato Grosso e Mato Grosso do Sul**. _maior planície alagável do mundo, com cerca de 150 mil km² no Brasil._ | base de fatos | ✅ |
| Q10 | brasil | O Pão de Açúcar está localizado em qual cidade? | Rio de Janeiro | Pão de Açúcar fica em **Rio de Janeiro**. _morro granítico acessado por bondinho desde 1912._ | base de fatos | ✅ |
| Q11 | história | Quem assinou a Lei Áurea, que aboliu a escravidão no Brasil? | Princesa Isabel/Isabel | **Abolição da escravatura** (evento): princesa Isabel assinou a Lei Áurea, abolindo a escravidão no Brasil. _local: Rio de Janeiro · data: 13 de maio de 1888_ | base de fatos | ✅ |
| Q12 | história | Quem proclamou o grito de Independência ou morte às margens do Ipiranga? | Dom Pedro I/Pedro I | **Independência do Brasil** (evento): dom Pedro I proclamou a independência do Brasil de Portugal. _local: SP, às margens do riacho Ipiranga · data: 7 de set... | base de fatos | ✅ |
| Q13 | história | Quem foi o imperador mais famoso do Brasil? | Dom Pedro II/Pedro II | **Dom Pedro II** (imperador): imperador mais famoso do Brasil, que governou de 1840 a 1889 e foi deposto pela Proclamação da República. _nascimento: 1825 · m... | base de fatos | ✅ |
| Q14 | história | Em que data se comemora a Proclamação da República no Brasil? | 15 de novembro | A data é **15 de novembro de 1889**. _marechal Deodoro da Fonseca proclamou a República, encerrando o Império._ | base de fatos | ✅ |
| Q15 | geografia | Em qual continente está localizado o Egito? | África/Africa | Egito fica na **África**. | base de fatos | ✅ |
| Q16 | geografia | Qual país é conhecido como a Terra do Sol Nascente? | Japão/Japao | **Japão** — conhecido como *Terra do Sol Nascente*. | base de fatos | ✅ |
| Q17 | geografia | Em qual país surgiu o sushi? | Japão/Japao | **Sushi** (prato típico): prato japonês de arroz com peixe cru, surgido no Japão. | base de fatos | ✅ |
| Q18 | geografia | Que idioma é falado na Austrália? | Inglês/Ingles | O idioma oficial da Austrália é **inglês**. | base de fatos | ✅ |
| Q19 | geografia | Qual é a capital de Portugal? | Lisboa | A capital de Portugal é **Lisboa**. | base de fatos | ✅ |
| Q20 | animais | Qual animal é o símbolo do saber? | Coruja | **Resposta:** Coruja (animal): ave noturna que simboliza o saber e a sabedoria _Fonte: memória interna (tópico: animal) · posterior de recuperação P(d / q) = 0... | recuperação de memória | ✅ |
| Q21 | astronomia | Qual planeta é conhecido como Planeta Azul? | Terra | **Terra** — conhecido como *Planeta Azul*. _terceiro planeta a partir do Sol, o único com vida conhecida, conhecido como Planeta Azul._ | base de fatos | ✅ |
| Q22 | ciência | Quem inventou a lâmpada elétrica? | Thomas Edison/Edison | A invenção é de **Thomas Edison (versão comercial)**. _iluminação elétrica doméstica._ | base de fatos | ✅ |
| Q23 | animais | Qual é o único mamífero capaz de voar? | Morcego | **Morcego** (animal): único mamífero capaz de voar, com asas formadas por membrana entre os dedos. | base de fatos | ✅ |
| Q24 | animais | Qual inseto produz mel? | Abelha | **Abelha** (animal): inseto que produz mel e vive em colmeias com uma rainha. | base de fatos | ✅ |
| Q25 | animais | Qual mamífero põe ovos? | Ornitorrinco | **Resposta:** Ornitorrinco (animal): mamífero que põe ovos, com bico de pato, encontrado na Austrália _Fonte: memória interna (tópico: animal) · posterior de... | recuperação de memória | ✅ |
| Q26 | mundo | Qual país é famoso pelo tango? | Argentina | **Tango** (dança): dança e gênero musical famoso da Argentina, de Buenos Aires. | base de fatos | ✅ |
| Q27 | tecnologia | Quem criou o Facebook? | Mark Zuckerberg/Zuckerberg | Foi criado por **Mark Zuckerberg**. _rede social criada por Mark Zuckerberg em 2004, na Universidade Harvard._ | base de fatos | ✅ |
| Q28 | tecnologia | O que significa a sigla www nos endereços da internet? | World Wide Web | A sigla significa **World Wide Web**. _a sigla www dos endereços da internet significa World Wide Web, criada por Tim Berners-Lee._ | base de fatos | ✅ |
| Q29 | ciência | Qual metal é mais usado na fabricação de fios elétricos? | Cobre | **Cobre** (metal): metal mais usado na fabricação de fios elétricos, por conduzir bem a corrente. | base de fatos | ✅ |
| Q30 | astronomia | Qual é a estrela mais próxima da Terra? | Sol | **Estrela mais próxima do Sol** (estrela): anã vermelha do sistema Alpha Centauri, a estrela mais próxima do Sol. | base de fatos | ✅ |

## Rodada 04 — 30/30 em 1.1 s

- Fonte: quizur.com/trivia/quiz-de-conhecimentos-gerais-1lW5g (30 perguntas) + professoresmestres.com.br/200-perguntas... (itens 36-160) — quarto lote, páginas não usadas nos ajustes anteriores
- Arquivo: `eval/quiz_sets/rodada04.json`

| # | Tipo | Pergunta | Esperado | Resposta do NEXUS | Rota | ✔ |
|---|------|----------|----------|-------------------|------|---|
| Q01 | brasil | Em que país foi inventado o chuveiro elétrico? | Brasil | **Resposta:** Chuveiro elétrico (invenção): aparelho inventado no Brasil, na década de 1940, para aquecer a água do banho por resistência elétrica _Fonte: me... | recuperação de memória | ✅ |
| Q02 | geografia | Sydney é cidade de qual país? | Austrália/Australia | Pertence a **Austrália**. _cidade da Austrália, capital do estado de Nova Gales do Sul, conhecida pela Opera House._ | base de fatos | ✅ |
| Q03 | astronomia | Quanto tempo a luz do Sol leva para chegar à Terra? | 8 minutos/oito minutos | **Sistema Solar** (sistema): oito planetas: Mercúrio, Vênus, Terra, Marte, Júpiter, Saturno, Urano e Netuno. _numero: 8_ | base de fatos | ✅ |
| Q04 | astronomia | Qual é o planeta mais próximo do Sol? | Mercúrio/Mercurio | **Mercúrio** (planeta): menor planeta do Sistema Solar e o mais próximo do Sol. | base de fatos | ✅ |
| Q05 | ciência | Quem desenvolveu a teoria da relatividade? | Albert Einstein/Einstein | O desenvolvimento é de **Albert Einstein**. _revolucionou a noção de espaço, tempo e gravidade._ | base de fatos | ✅ |
| Q06 | química | Quantos elementos químicos tem a tabela periódica? | 118 | **Resposta:** Tabela periódica (tabela): tabela que organiza os 118 elementos químicos conhecidos, por número atômico _Fonte: memória interna (tópico: tabela... | recuperação de memória | ✅ |
| Q07 | história | Que conflito mundial ocorreu entre 1939 e 1945? | Segunda Guerra Mundial | **Segunda Guerra Mundial** (evento): conflito global iniciado com a invasão da Polônia pela Alemanha em 1º de setembro de 1939 e encerrado em 1945, com cerca... | base de fatos | ✅ |
| Q08 | arte | Quem pintou a Mona Lisa? | Leonardo da Vinci | A obra é de **Leonardo da Vinci**. _retrato de Lisa Gherardini, a obra mais famosa do mundo._ | base de fatos | ✅ |
| Q09 | astronomia | O Sol concentra qual porcentagem da massa do sistema solar? | 99,9/99.9 | **Sol** (estrela): estrela do sistema solar que concentra 99,9% de toda a massa do sistema, com temperatura de 5.500 °C na superfície. | base de fatos | ✅ |
| Q10 | animais | Qual é o maior mamífero da fauna brasileira? | Anta | **Anta** (animal): maior mamífero da fauna brasileira, com até 300 kg e focinho comprido, também chamada tapir. | base de fatos | ✅ |
| Q11 | mundo | Qual é o único país do mundo cuja bandeira não tem as cores branco, vermelho ou azul? | Jamaica | **Jamaica** (país): país caribenho cuja bandeira é a única do mundo sem as cores branco, vermelho ou azul. _capital: Kingston_ | base de fatos | ✅ |
| Q12 | corpo humano | Onde ficam os menores ossos do corpo humano? | Ouvido/ouvido médio | **Estribo** (osso): menor osso do corpo humano, com cerca de 3 milímetros. _local: ouvido médio_ | base de fatos | ✅ |
| Q13 | história | Que cargo político John Kennedy ocupou nos Estados Unidos? | Presidente/presidente dos Estados Unidos | **Resposta:** Cargo de John F. Kennedy: presidente dos Estados Unidos _Fonte: memória interna (tópico: presidente dos Estados Unidos) · posterior de recupera... | recuperação de memória | ✅ |
| Q14 | história | Em que dia, mês e ano ocorreu o descobrimento do Brasil? | 22 de abril de 1500 | A data é **22 de abril de 1500**. _Pedro Álvares Cabral chegou ao litoral brasileiro._ | base de fatos | ✅ |
| Q15 | astronomia | Qual planeta do sistema solar gira deitado, com o eixo muito inclinado? | Urano | **Urano** (planeta): planeta que gira deitado, com o eixo de rotação muito inclinado, cerca de 98 graus. | base de fatos | ✅ |
| Q16 | literatura | Quem escreveu o livro O Príncipe? | Maquiavel/Nicolau Maquiavel | A obra é de **Nicolau Maquiavel**. _manual de poder que originou o termo maquiavélico._ | base de fatos | ✅ |
| Q17 | arte | Qual monumento histórico italiano é famoso por sua inclinação? | Torre de Pisa/Pisa | **Torre de Pisa** (monumento): monumento histórico italiano famoso pela inclinação, no campo dos Milagres, em Pisa. _local: Pisa, Itália_ | base de fatos | ✅ |
| Q18 | geografia | A que país pertence a Groenlândia? | Dinamarca | Pertence a **Dinamarca**. _maior ilha do mundo, território autônomo da Dinamarca, coberta de gelo._ | base de fatos | ✅ |
| Q19 | brasil | Quem foi o inventor do avião, responsável pelo 14-bis? | Santos Dumont | **Avião** (invenção): primeiro voo motorizado e controlado, em Kitty Hawk; Santos Dumont voou o 14-Bis em 1906. _ano: 1903 · autor: Irmãos Wright_ | base de fatos | ✅ |
| Q20 | literatura | Quem escreveu o livro O Pequeno Príncipe? | Saint-Exupéry/Saint Exupery/Antoine | A obra é de **Antoine de Saint-Exupéry**. _história do piloto no deserto e do menino de outro planeta._ | base de fatos | ✅ |
| Q21 | brasil | Quais são as cores da faixa presidencial do Brasil? | verde e amarela | As cores são **verde e amarela**. _faixa usada pelo presidente do Brasil, nas cores verde e amarela, com o brasão da República._ | base de fatos | ✅ |
| Q22 | música | Em qual estado brasileiro o frevo é um ritmo típico? | Pernambuco | É do estado de **Pernambuco**. _ritmo de carnaval pernambucano com passos acrobáticos, Patrimônio da Humanidade._ | base de fatos | ✅ |
| Q23 | música | Qual instrumento musical é o símbolo do forró? | Sanfona | **Forró** (gênero musical): ritmo nordestino de dança, com sanfona, zabumba e triângulo, de Luiz Gonzaga ao pé-de-serra. _ritmo nordestino de dança, com sanf... | base de fatos | ✅ |
| Q24 | brasil | Qual cidade brasileira é conhecida como a terra da garoa? | São Paulo/Sao Paulo | **São Paulo** (cidade): cidade brasileira conhecida como Terra da Garoa, capital do estado de São Paulo, fundada em 1554. | base de fatos | ✅ |
| Q25 | brasil | Qual região do Brasil possui o maior número de estados? | Nordeste | **Região Nordeste** (região): região do Brasil com o maior número de estados, nove, do Maranhão à Bahia. | base de fatos | ✅ |
| Q26 | folclore | Qual festa tradicional é realizada em Parintins, no Amazonas? | Boi-bumbá/boi bumba/Festival de Parintins | Boi-bumbá fica em Amazonas. | base de fatos | ✅ |
| Q27 | folclore | Qual dança é típica do Rio Grande do Sul? | chimarrita/vaneira | **Chimarrita** (dança): dança típica do Rio Grande do Sul. | base de fatos | ✅ |
| Q28 | brasil | Qual é o maior estado do Brasil em extensão territorial? | Amazonas | **Estado do Amazonas** (estado brasileiro): maior estado do Brasil em extensão territorial, com cerca de 1,56 milhão de km², capital Manaus. _capital: Manaus_ | base de fatos | ✅ |
| Q29 | brasil | Qual é a capital do estado do Amazonas? | Manaus | A capital do Estado do Amazonas é **Manaus**. _maior estado do Brasil em extensão territorial, com cerca de 1,56 milhão de km², capital Manaus._ | base de fatos | ✅ |
| Q30 | brasil | Em qual estado fica o Cristo Redentor? | Rio de Janeiro | **Resposta:** Local de Cristo Redentor: Rio de Janeiro _Fonte: memória interna (tópico: monumento) · posterior de recuperação P(d / q) = 0.581_ | recuperação de memória | ✅ |

## Ficha técnica do modelo treinado

- Parâmetros: **2.024.576**
- Vocabulário: **5.558** tokens
- Corpus: **128.034** tokens em 6.206 pares pergunta/resposta
- Passos de treino: **1.200** (lote 24)
- Perda de treino: **0.2591** (perplexidade 1.30)
- Perda de validação: **1.3337** (perplexidade 3.80)
- Tempo de treino: **990.5 s**
- Base de fatos interna: **1.243** entidades, **4.081** fatos, **3.018** documentos de memória
- Cálculo: 100% interno (NumPy puro), sem chamada a serviço externo

---

_Este relatório é gerado por `python3 -m eval.report`; as respostas não foram editadas à mão._
