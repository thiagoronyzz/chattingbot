"""Gera data/facts/brasil.json — estados, capitais, biomas, rios, monumentos e história.

Formato por linha:  nome|attr=valor|attr=valor|aliases (vírgula)
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "facts" / "brasil.json"

ESTADOS = """
Acre|AC|Rio Branco|Norte
Alagoas|AL|Maceió|Nordeste
Amapá|AP|Macapá|Norte
Amazonas|AM|Manaus|Norte
Bahia|BA|Salvador|Nordeste
Ceará|CE|Fortaleza|Nordeste
Distrito Federal|DF|Brasília|Centro-Oeste
Espírito Santo|ES|Vitória|Sudeste
Goiás|GO|Goiânia|Centro-Oeste
Maranhão|MA|São Luís|Nordeste
Mato Grosso|MT|Cuiabá|Centro-Oeste
Mato Grosso do Sul|MS|Campo Grande|Centro-Oeste
Minas Gerais|MG|Belo Horizonte|Sudeste
Pará|PA|Belém|Norte
Paraíba|PB|João Pessoa|Nordeste
Paraná|PR|Curitiba|Sul
Pernambuco|PE|Recife|Nordeste
Piauí|PI|Teresina|Nordeste
Rio de Janeiro|RJ|Rio de Janeiro|Sudeste
Rio Grande do Norte|RN|Natal|Nordeste
Rio Grande do Sul|RS|Porto Alegre|Sul
Rondônia|RO|Porto Velho|Norte
Roraima|RR|Boa Vista|Norte
Santa Catarina|SC|Florianópolis|Sul
São Paulo|SP|São Paulo|Sudeste
Sergipe|SE|Aracaju|Nordeste
Tocantins|TO|Palmas|Norte
"""

FATOS = """
Amazônia|tipo=bioma|local=América do Sul (Brasil e países vizinhos)|descrição=maior floresta tropical do mundo, com cerca de 5,5 milhões de km², abrigando a maior biodiversidade do planeta|aliases=floresta amazônica,amazonia
Cerrado|tipo=bioma|local=Brasil central|descrição=savana brasileira, segunda maior formação vegetal do país em área, considerada a savana com maior biodiversidade do mundo|aliases=cerrado brasileiro
Caatinga|tipo=bioma|local=semiárido do Nordeste brasileiro|descrição=único bioma exclusivamente brasileiro, de vegetação xerófila adaptada à seca|aliases=caatinga brasileira
Mata Atlântica|tipo=bioma|local=litoral do Brasil|descrição=floresta tropical úmida que cobre a faixa litorânea, do Rio Grande do Norte ao Rio Grande do Sul|aliases=mata atlantica,floresta atlântica
Pantanal|tipo=bioma|local=Mato Grosso e Mato Grosso do Sul|descrição=maior planície alagável do mundo, com cerca de 150 mil km² no Brasil|aliases=pantanal mato-grossense
Pampa|tipo=bioma|local=Rio Grande do Sul|descrição=vegetação de campos do sul do Brasil, também chamada de campos sulinos|aliases=pampa,pampas,bioma pampa
Rio Amazonas|tipo=rio|local=Amazônia, desembocando no Atlântico|descrição=rio mais extenso e mais caudaloso do mundo, com cerca de 6.992 km e vazão de 209 mil m³/s|aliases=rio amazonas,rio mais extenso,amazonas
Rio São Francisco|tipo=rio|local=da Serra da Canastra (MG) até Alagoas e Sergipe|descrição=rio perene de 2.863 km, chamado de Velho Chico, essencial para o abastecimento do semiárido|aliases=velho chico,são francisco,rio sao francisco
Rio Tietê|tipo=rio|local=São Paulo e interior paulista|descrição=rio paulista de 1.136 km, que corta a capital e segue para o interior até o Paraná|aliases=rio tiete,tiête
Rio Paraná|tipo=rio|local=da confluência do Paranaíba e Rio Grande até o Prata|descrição=rio de 4.880 km que forma a bacia do Paraná e abriga Itaipu|aliases=rio parana,parana
Rio Doce|tipo=rio|local=Minas Gerais até o Espírito Santo|descrição=rio de 853 km marcado pelo rompimento da barragem de Mariana em 2015|aliases=rio doce
Cristo Redentor|tipo=monumento|local=Rio de Janeiro (morro do Corcovado)|altura=38 metros com o pedestal (30 metros a estátua)|inauguração=1931|descrição=estátua de Jesus Cristo em concreto e pedra-sabão, um dos símbolos do Brasil e uma das Sete Maravilhas do Mundo Moderno|aliases=cristo redentor,corcovado
Estátua da Liberdade|tipo=monumento|local=Nova York, Estados Unidos|altura=93 metros com o pedestal|inauguração=1886|descrição=presente da França aos Estados Unidos, obra de Frédéric Auguste Bartholdi com estrutura de Gustave Eiffel|aliases=estatua da liberdade,statue of liberty
Torre Eiffel|tipo=monumento|local=Paris, França|altura=330 metros (com antenas)|inauguração=1889|descrição=torre de ferro construída por Gustave Eiffel para a Exposição Universal de 1889|aliases=torre eiffel,eiffel
Cristo de mármore no Andes (Cristo Redentor dos Andes)|tipo=monumento|local=fronteira entre Argentina e Chile|descrição=monumento de 1904 que celebra a paz entre Argentina e Chile|aliases=cristo redentor dos andes
Muro das Lamentações|tipo=monumento|local=Jerusalém|descrição=remanescente do segundo templo de Jerusalém, local sagrado do judaísmo|aliases=muro das lamentacoes
Coliseu|tipo=monumento|local=Roma, Itália|inauguração=80|descrição=anfiteatro romano com capacidade para cerca de 50 mil espectadores|aliases=coliseu de roma,coliseu
Machu Picchu|tipo=monumento|local=Peru, próximidades de Cusco|descrição=cidade inca do século XV, situada a 2.430 metros de altitude nos Andes|aliases=machu picchu,machu picchu
Pirâmide de Gizé (Quéops)|tipo=monumento|local=Gizé, Egito|altura=146 metros na origem (138 hoje)|descrição=maior das pirâmides do Egito e única das Sete Maravilhas do Mundo Antigo que resiste|aliases=pirâmide de quéops,pirâmide de gize,piramide de queops,grande pirâmide
Muralha da China|tipo=monumento|local=norte da China|comprimento=cerca de 21.196 km somando todos os trechos|descrição=conjunto de fortificações construídas ao longo de séculos para proteger a China de invasões|aliases=muralha da china,grande muralha
Petra|tipo=monumento|local=Jordânia|descrição=cidade esculpida em rocha pelos nabateus, capital de seu reino|aliases=petra
Taj Mahal|tipo=monumento|local=Agra, Índia|inauguração=1653|descrição=mausoléu de mármore branco mandado construir pelo imperador Shah Jahan em memória da esposa|aliases=taj mahal
Chichén Itzá|tipo=monumento|local=península de Iucatã, México|descrição=cidade maia com a pirâmide de Kukulcán, uma das Sete Maravilhas do Mundo Moderno|aliases=chichen itza
Independência do Brasil|tipo=evento|data=7 de setembro de 1822|local=SP, às margens do riacho Ipiranga|descrição=dom Pedro I proclamou a independência do Brasil de Portugal|aliases=independencia do brasil,7 de setembro,ipiranga,grito do ipiranga
Proclamação da República|tipo=evento|data=15 de novembro de 1889|local=Rio de Janeiro|descrição=marechal Deodoro da Fonseca proclamou a República, encerrando o Império|aliases=proclamacao da republica,15 de novembro
Abolição da escravatura|tipo=evento|data=13 de maio de 1888|local=Rio de Janeiro|descrição=princesa Isabel assinou a Lei Áurea, abolindo a escravidão no Brasil|aliases=abolicao da escravatura,lei aurea,13 de maio,abolição
Descobrimento do Brasil|tipo=evento|data=22 de abril de 1500|local=Porto Seguro, Bahia|descrição=Pedro Álvares Cabral chegou ao litoral brasileiro|aliases=descobrimento do brasil,chegada dos portugueses,22 de abril,cabral
Inconfidência Mineira|tipo=evento|data=1789|local=Vila Rica, Minas Gerais|descrição=conspiração separatista mineira que teve Tiradentes como mártir|aliases=inconfidencia mineira,tiradentes
Revolução Farroupilha|tipo=evento|data=1835 a 1845|local=Rio Grande do Sul|descrição=revolta republicana gaúcha que durou dez anos|aliases=revolucao farroupilha,farrapos
Semana de Arte Moderna|tipo=evento|data=fevereiro de 1922|local=Theatro Municipal de São Paulo|descrição=marco do modernismo brasileiro, com Mário de Andrade, Oswald de Andrade e Anita Malfatti|aliases=semana de arte moderna,1922
Ditadura Militar no Brasil|tipo=evento|data=1964 a 1985|local=Brasil|descrição=regime militar iniciado com o golpe de 31 de março de 1964 e encerrado com a posse de José Sarney|aliases=ditadura militar,regime militar,golpe de 1964
Constituição de 1988|tipo=evento|data=5 de outubro de 1988|local=Brasília|descrição=constituição cidadã que marcou a redemocratização do Brasil|aliases=constituicao de 1988,constituição cidadã
"""


def _attrs(linha: str) -> dict:
    nome, *resto = linha.split("|")
    attrs, aliases = {}, []
    for campo in resto:
        if "=" not in campo:
            continue
        chave, valor = campo.split("=", 1)
        if chave == "aliases":
            aliases = [a.strip() for a in valor.split(",") if a.strip()]
        else:
            attrs[chave.strip()] = valor.strip()
    return {"n": nome.strip(), "al": aliases, "a": attrs}


def main() -> None:
    entidades = []
    for linha in ESTADOS.strip().splitlines():
        nome, sigla, capital, regiao = [p.strip() for p in linha.split("|")]
        entidades.append({
            "n": f"{nome}", "t": "estado brasileiro", "al": [sigla.lower()],
            "a": {"capital": capital, "regiao": regiao, "sigla": sigla,
                  "pais": "Brasil"},
        })
    for linha in FATOS.strip().splitlines():
        linha = linha.strip()
        if not linha or "?" in linha.split("|")[0]:
            continue
        item = _attrs(linha)
        item["t"] = item["a"].pop("tipo", "fato")
        entidades.append(item)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"categoria": "brasil", "entidades": entidades},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(entidades)} entidades")


if __name__ == "__main__":
    main()
