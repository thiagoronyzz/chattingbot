"""Gera data/facts/paises.json — países com capital, moeda, continente e idioma.

Formato compacto por linha:  nome|capital|moeda|idioma|aliases (vírgula)
O continente vem do bloco. Fonte: conhecimento enciclopédico geral (ONU, 2024);
populações e áreas ficam nas entradas específicas quando relevantes.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "facts" / "paises.json"

SUL = """
Brasil|Brasília|real (BRL)|português|brazil,república federativa do brasil
Argentina|Buenos Aires|peso argentino|espanhol|
Chile|Santiago|peso chileno|espanhol|
Uruguai|Montevidéu|peso uruguaio|espanhol|uruguay
Paraguai|Assunção|guarani|espanhol e guarani|paraguay
Bolívia|Sucre (La Paz é a sede do governo)|boliviano|espanhol|bolivia
Peru|Lima|sol|espanhol|
Colômbia|Bogotá|peso colombiano|espanhol|colombia
Venezuela|Caracas|bolívar|espanhol|
Equador|Quito|dólar americano|espanhol|equador,ecuador
Guiana|Georgetown|dólar guianense|inglês|guiana inglesa
Suriname|Paramaribo|dólar surinamês|neerlandês|
"""

NORTE = """
Estados Unidos|Washington, D.C.|dólar americano|inglês|eua,usa,estados unidos da américa,america
Canadá|Ottawa|dólar canadense|inglês e francês|canada
México|Cidade do México|peso mexicano|espanhol|mexico
Guatemala|Cidade da Guatemala|quetzal|espanhol|
Belize|Belmopan|dólar de Belize|inglês|
Honduras|Tegucigalpa|lempira|espanhol|
El Salvador|San Salvador|dólar americano|espanhol|
Nicarágua|Manágua|córdoba|espanhol|nicaragua
Costa Rica|São José|colón costarriquenho|espanhol|san josé
Panamá|Cidade do Panamá|balboa|espanhol|panama
Cuba|Havana|peso cubano|espanhol|
Jamaica|Kingston|dólar jamaicano|inglês|
Haiti|Porto Príncipe|gourde|francês e crioulo haitiano|
República Dominicana|Santo Domingo|peso dominicano|espanhol|
Bahamas|Nassau|dólar bahamense|inglês|
Trinidad e Tobago|Port of Spain|dólar de Trinidad e Tobago|inglês|
Barbados|Bridgetown|dólar de Barbados|inglês|
Granada|St. George's|dólar do Caribe Oriental|inglês|
Santa Lúcia|Castries|dólar do Caribe Oriental|inglês|
São Vicente e Granadinas|Kingstown|dólar do Caribe Oriental|inglês|
Antígua e Barbuda|Saint John's|dólar do Caribe Oriental|inglês|
Dominica|Roseau|dólar do Caribe Oriental|inglês|
São Cristóvão e Névis|Basseterre|dólar do Caribe Oriental|inglês|
"""

EUROPA = """
Portugal|Lisboa|euro|português|
Espanha|Madri|euro|espanhol|españa
França|Paris|euro|francês|franca
Alemanha|Berlim|euro|alemão|germany
Itália|Roma|euro|italiano|italia
Reino Unido|Londres|libra esterlina|inglês|uk,inglaterra,grã-bretanha,gra bretanha
Irlanda|Dublin|euro|inglês e irlandês|
Países Baixos|Amsterdã|euro|neerlandês|holanda,netherlands
Bélgica|Bruxelas|euro|neerlandês, francês e alemão|belgica
Luxemburgo|Cidade de Luxemburgo|euro|luxemburguês|
Suíça|Berna|franco suíço|alemão, francês, italiano e romanche|suica
Áustria|Viena|euro|alemão|austria
Dinamarca|Copenhague|coroa dinamarquesa|dinamarquês|
Noruega|Oslo|coroa norueguesa|norueguês|
Suécia|Estocolmo|coroa sueca|sueco|suecia
Finlândia|Helsinque|euro|finlandês e sueco|finlandia
Islândia|Reykjavík|coroa islandesa|islandês|islandia
Polônia|Varsóvia|zlóti|polonês|polonia
Chéquia|Praga|coroa tcheca|tcheco|república tcheca,republica tcheca,chequia
Eslováquia|Bratislava|euro|eslovaco|eslovaquia
Hungria|Budapeste|forint|húngaro|
Romênia|Bucareste|leu romeno|romeno|romenia
Bulgária|Sófia|lev|búlgaro|bulgaria
Grécia|Atenas|euro|grego|grecia
Croácia|Zagreb|euro|croata|croacia
Eslovênia|Liubliana|euro|esloveno|eslovenia
Sérvia|Belgrado|dinar sérvio|sérvio|servia
Bósnia e Herzegovina|Sarajevo|marco conversível|bósnio|bosnia
Montenegro|Podgorica|euro|montenegrino|
Macedônia do Norte|Skopje|denar|macedônio|macedonia
Albânia|Tirana|lek|albanês|albania
Kosovo|Pristina|euro|albanês|
Estônia|Tallinn|euro|estoniano|estonia
Letônia|Riga|euro|letão|letonia
Lituânia|Vilnius|euro|lituano|lituania
Bielorrússia|Minsk|rublo bielorrusso|bielorrusso|belarus
Ucrânia|Kiev|hryvnia|ucraniano|ucrania
Moldávia|Chisinau|leu moldavo|romeno|moldavia
Rússia|Moscou|rublo russo|russo|russia
Geórgia|Tbilisi|lari|georgiano|georgia
Armênia|Yerevan|dram|armênio|armenia
Azerbaijão|Baku|manat|azerbaijano|azerbaijao
Turquia|Ancara|lira turca|turco|
Chipre|Nicósia|euro|grego e turco|chipre
Malta|A Valeta|euro|maltês e inglês|
Vaticano|Cidade do Vaticano|euro|italiano e latim|santa sé
San Marino|San Marino|euro|italiano|
Mônaco|Mônaco|euro|francês|monaco
Andorra|Andorra-a-Velha|euro|catalão|
Liechtenstein|Vaduz|franco suíço|alemão|
"""

ASIA = """
China|Pequim|renminbi (yuan)|mandarim|
Japão|Tóquia|iene|japonês|japao,tokyo
Coreia do Sul|Seul|won sul-coreano|coreano|coreia do sul
Coreia do Norte|Pyongyang|won norte-coreano|coreano|
Índia|Nova Délhi|rupia indiana|hindi e inglês|india
Paquistão|Islamabad|rupia paquistanesa|urdu e inglês|paquistao
Bangladesh|Dhaka|taka|bengali|
Sri Lanka|Sri Jayawardenepura Kotte|rupia do Sri Lanka|cingalês e tâmil|
Nepal|Katmandu|rupia nepalesa|nepalês|
Butão|Thimphu|ngultrum|dzongkha|butao
Mianmar|Naypyidaw|kyat|birmanês|myanmar,birmânia
Tailândia|Bangkok|baht|tailandês|tailandia
Vietnã|Hanói|dong|vietnamita|vietna
Camboja|Phnom Penh|riel|khmer|
Laos|Vienciana|kip|lao|
Malásia|Kuala Lumpur|ringgit|malaio|malasia
Singapura|Singapura|dólar de Singapura|inglês, malaio, mandarim e tâmil|
Indonésia|Jacarta|rupia indonésia|indonésio|indonesia
Filipinas|Manila|peso filipino|filipino e inglês|
Brunei|Bandar Seri Begawan|dólar de Brunei|malaio|
Timor-Leste|Díli|dólar americano|tétum e português|timor leste
Mongólia|Ulan Bator|tugrik|mongol|mongolia
Cazaquistão|Astana|tenge|cazaque e russo|cazaquistao
Uzbequistão|Tashkent|som uzbeque|uzbeque|uzbequistao
Turcomenistão|Ashgabat|manat turcomeno|turcomeno|turcomenistao
Quirguistão|Bishkek|som quirguiz|quirguiz|quirguistao
Tajiquistão|Dushanbe|somoni|tajique|tajiquistao
Afeganistão|Cabul|afegane|pachto e dari|afeganistao
Irã|Teerã|rial iraniano|persa|ira
Iraque|Bagdá|dinar iraquiano|árabe e curdo|iraque
Síria|Damasco|libra síria|árabe|siria
Líbano|Beirute|libra libanesa|árabe|libano
Jordânia|Amã|dinar jordaniano|árabe|jordania
Israel|Jerusalém (disputada)|novo shekel|hebraico|
Arábia Saudita|Riade|riyal saudita|árabe|arabia saudita
Iêmen|Sanaa|rial iemenita|árabe|iemen
Omã|Mascate|rial omani|árabe|oma
Emirados Árabes Unidos|Abu Dhabi|dirham|árabe|emirados arabes unidos
Catar|Doha|riyal catariano|árabe|qatar
Kuwait|Cidade do Kuwait|dinar kuwaitiano|árabe|
Bahrein|Manama|dinar bareinita|árabe|
Maldivas|Malé|rufiyaa|divehi|
Taiwan|Taipei|dólar taiwanês|mandarim|
"""

AFRICA = """
Egito|Cairo|libra egípcia|árabe|egypt
Nigéria|Abuja|naira|inglês|nigeria
África do Sul|Pretória (Cidade do Cabo legislativa, Bloemfontein judicial)|rand|11 línguas oficiais|africa do sul
Quênia|Nairóbi|xelim queniano|suaíli e inglês|quenia
Etiópia|Adis Abeba|birr|amárico|etiopia
Argélia|Argel|dinar argelino|árabe|argelia
Marrocos|Rabat|dirham marroquino|árabe e berbere|
Tunísia|Túnis|dinar tunisiano|árabe|tunisia
Líbia|Trípoli|dinar líbio|árabe|libia
Sudão|Cartum|libra sudanesa|árabe|sudao
Sudão do Sul|Juba|libra sul-sudanesa|inglês|
Gana|Acra|cedi|inglês|
Costa do Marfim|Yamoussoukro|franco CFA|francês|
Senegal|Dacar|franco CFA|francês|
Mali|Bamako|franco CFA|francês|
Níger|Niamey|franco CFA|francês|niger
Burkina Faso|Uagadugu|franco CFA|francês|
Guiné|Conacri|franco guineense|francês|guine
Guiné-Bissau|Bissau|franco CFA|português|
Serra Leoa|Freetown|leone|inglês|
Libéria|Monróvia|dólar liberiano|inglês|liberia
Togo|Lomé|franco CFA|francês|
Benim|Porto Novo|franco CFA|francês|
Camarões|Yaoundé|franco CFA|francês e inglês|camaroes
Chade|N'Djamena|franco CFA|árabe e francês|
República Centro-Africana|Bangui|franco CFA|francês|
República do Congo|Brazzaville|franco CFA|francês|congo
República Democrática do Congo|Kinshasa|franco congolês|francês|rd congo,congo
Gabão|Libreville|franco CFA|francês|gabao
Guiné Equatorial|Malabo|franco CFA|espanhol, francês e português|
Angola|Luanda|kwanza|português|
Moçambique|Maputo|metical|português|mocambique
Zâmbia|Lusaka|kwacha|inglês|zambia
Zimbábue|Harare|dólar zimbabuano|inglês|zimbabue
Malaui|Lilongwe|kwacha|inglês|malawi
Tanzânia|Dodoma|xelim tanzaniano|suaíli e inglês|tanzania
Uganda|Kampala|xelim ugandense|inglês e suaíli|
Ruanda|Kigali|franco ruandês|quiniaruanda, inglês e francês|rwanda
Burundi|Gitega|franco burundinês|quirundi|
Somália|Mogadíscio|xelim somaliano|somali e árabe|somalia
Djibuti|Djibuti|franco djibutiano|árabe e francês|jibuti
Eritreia|Asmara|nakfa|tigrínia e árabe|
Namíbia|Windhoek|dólar namibiano|inglês|namibia
Botsuana|Gaborone|pula|inglês|botswana
Lesoto|Maseru|loti|sesoto e inglês|
Essuatíni|Mbabane|lilangeni|inglês e suázi|suazilândia,swazilandia
Madagascar|Antananarivo|ariary|malgaxe e francês|
Maurício|Port Louis|rupia mauriciana|inglês e francês|mauricio
Seicheles|Vitória|rupia seichelense|crioulo, inglês e francês|
Comores|Moroni|franco comoriano|árabe e francês|
Cabo Verde|Praia|escudo cabo-verdiano|português|
São Tomé e Príncipe|São Tomé|dobra|português|sao tome e principe
Mauritânia|Nouakchott|ouguiya|árabe|mauritania
Gâmbia|Banjul|dalasi|inglês|gambia
"""

OCEANIA = """
Austrália|Camberra|dólar australiano|inglês|australia
Nova Zelândia|Wellington|dólar neozelandês|inglês e maori|nova zelandia
Papua-Nova Guiné|Port Moresby|kina|inglês e tok pisin|papua nova guine
Fiji|Suva|dólar fijiano|inglês e fijiano|
Ilhas Salomão|Honiara|dólar das Ilhas Salomão|inglês|ilhas salomao
Vanuatu|Port Vila|vatu|bislama, inglês e francês|
Samoa|Apia|tala|samoano e inglês|
Tonga|Nuku'alofa|pa'anga|tonganês e inglês|
Kiribati|Tarawa|dólar australiano|kiribatiano e inglês|
Micronésia|Palikir|dólar americano|inglês|micronesia
Palau|Ngerulmud|dólar americano|palauano e inglês|
Ilhas Marshall|Majuro|dólar americano|marshalês e inglês|
Nauru|Yaren (sem capital oficial)|dólar australiano|nauruano|
Tuvalu|Funafuti|dólar australiano|tuvaluano|
"""


def main() -> None:
    entidades = []
    for continente, bloco in (("América do Sul", SUL), ("América", NORTE),
                              ("Europa", EUROPA), ("Ásia", ASIA),
                              ("África", AFRICA), ("Oceania", OCEANIA)):
        for linha in bloco.strip().splitlines():
            linha = linha.strip()
            if not linha:
                continue
            partes = [p.strip() for p in linha.split("|")]
            nome, capital, moeda, idioma = partes[0], partes[1], partes[2], partes[3]
            aliases = [a.strip() for a in partes[4].split(",") if a.strip()] if len(partes) > 4 else []
            entidades.append({
                "n": nome,
                "t": "país",
                "al": aliases,
                "a": {"capital": capital, "moeda": moeda,
                      "continente": continente, "idioma": idioma},
            })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"categoria": "paises", "entidades": entidades},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(entidades)} países")


if __name__ == "__main__":
    main()
