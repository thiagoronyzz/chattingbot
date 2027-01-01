"""Gera data/facts/esporte.json — Copas do Mundo, Olimpíadas, atletas e recordes."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "facts" / "esporte.json"

COPAS = """
1930|Uruguai|Argentina|Uruguai|13
1934|Itália|Tchecoslováquia|Itália|16
1938|Itália|Hungria|França|15
1950|Uruguai|Brasil|Brasil|13
1954|Alemanha Ocidental|Hungria|Suíça|16
1958|Brasil|Suécia|Suécia|16
1962|Brasil|Tchecoslováquia|Chile|16
1966|Inglaterra|Alemanha Ocidental|Inglaterra|16
1970|Brasil|Itália|México|16
1974|Alemanha Ocidental|Holanda|Alemanha Ocidental|16
1978|Argentina|Holanda|Argentina|16
1982|Itália|Alemanha Ocidental|Espanha|24
1986|Argentina|Alemanha Ocidental|México|24
1990|Alemanha Ocidental|Argentina|Itália|24
1994|Brasil|Itália|Estados Unidos|24
1998|França|Brasil|França|32
2002|Brasil|Alemanha|Coreia do Sul e Japão|32
2006|Itália|França|Alemanha|32
2010|Espanha|Holanda|África do Sul|32
2014|Alemanha|Argentina|Brasil|32
2018|França|Croácia|Rússia|32
2022|Argentina|França|Catar|32
"""

ARTILHEIROS = """
1930|Guillermo Stábile|Argentina|8
1934|Oldřich Nejedlý|Tchecoslováquia|5
1938|Leônidas|Brasil|7
1950|Ademir de Menezes|Brasil|8
1954|Sándor Kocsis|Hungria|11
1958|Just Fontaine|França|13
1962|Garrincha e Vavá (entre outros)|Brasil|4
1966|Eusébio|Portugal|9
1970|Gerd Müller|Alemanha Ocidental|10
1974|Grzegorz Lato|Polônia|7
1978|Mario Kempes|Argentina|6
1982|Paolo Rossi|Itália|6
1986|Gary Lineker|Inglaterra|6
1990|Salvatore Schillaci|Itália|6
1994|Oleg Salenko e Hristo Stoichkov|Rússia e Bulgária|6
1998|Davor Šuker|Croácia|6
2002|Ronaldo Fenômeno|Brasil|8
2006|Miroslav Klose|Alemanha|5
2010|Thomas Müller|Alemanha|5
2014|James Rodríguez|Colômbia|6
2018|Harry Kane|Inglaterra|6
2022|Kylian Mbappé|França|8
"""

OLIMPIADAS = """
1896|Atenas|Grécia|verão|primeira edição da era moderna, com 14 países
1900|Paris|França|verão|primeira participação de mulheres
1924|Paris|França|verão|inspirou o filme Carruagens de Fogo
1936|Berlim|Alemanha|verão|Jesse Owens ganhou quatro ouros sob o regime nazista
1948|Londres|Reino Unido|verão|primeira edição após a Segunda Guerra
1952|Helsinque|Finlândia|verão|edição marcada pela estreia da União Soviética
1960|Roma|Itália|verão|primeira transmissão televisiva ampla
1964|Tóquio|Japão|verão|primeira edição na Ásia
1968|Cidade do México|México|verão|protesto dos atletas negros no pódio
1972|Munique|Alemanha Ocidental|verão|marca o atentado contra a delegação israelense
1976|Montreal|Canadá|verão|edição com boicote de países africanos
1980|Moscou|União Soviética|verão|boicotada pelos Estados Unidos
1984|Los Angeles|Estados Unidos|verão|boicotada pela União Soviética
1988|Seul|Coreia do Sul|verão|Ben Johnson é desclassificado por doping
1992|Barcelona|Espanha|verão|edição com o Dream Team do basquete
1996|Atlanta|Estados Unidos|verão|centenário dos Jogos modernos
2000|Sydney|Austrália|verão|edição considerada uma das melhores da história
2004|Atenas|Grécia|verão|retorno dos Jogos à Grécia
2008|Pequim|China|verão|Michael Phelps ganhou 8 medalhas de ouro
2012|Londres|Reino Unido|verão|terceira edição em Londres
2016|Rio de Janeiro|Brasil|verão|primeira edição na América do Sul
2020 (realizada em 2021)|Tóquio|Japão|verão|adiada pela pandemia de covid-19
2024|Paris|França|verão|terceira edição em Paris
2028|Los Angeles|Estados Unidos|verão|próxima edição
2032|Brisbane|Austrália|verão|edição confirmada em 2021
"""

ATLETAS = """
Pelé|tipo=futebolista|nacionalidade=Brasil|nascimento=1940|morte=2022|descrição=único jogador tricampeão mundial (1958, 1962 e 1970), com 1.283 gols na carreira|aliases=pele,edson arantes do nascimento,rei do futebol
Diego Maradona|tipo=futebolista|nacionalidade=Argentina|nascimento=1960|morte=2020|descrição=campeão do mundo em 1986, autor do gol do século contra a Inglaterra|aliases=maradona
Lionel Messi|tipo=futebolista|nacionalidade=Argentina|nascimento=1987|descrição=campeão do mundo em 2022 e recordista de Bolas de Ouro, com 8|aliases=messi
Cristiano Ronaldo|tipo=futebolista|nacionalidade=Portugal|nascimento=1985|descrição=cinco vezes campeão da Liga dos Campeões e maior artilheiro de seleções|aliases=cristiano ronaldo,cr7
Ronaldo Fenômeno|tipo=futebolista|nacionalidade=Brasil|nascimento=1976|descrição=artilheiro da Copa de 2002 e duas vezes Bola de Ouro|aliases=ronaldo fenomeno,ronaldo
Ronaldinho Gaúcho|tipo=futebolista|nacionalidade=Brasil|nascimento=1980|descrição=campeão do mundo em 2002 e Bola de Ouro de 2005, no Barcelona|aliases=ronaldinho
Garrincha|tipo=futebolista|nacionalidade=Brasil|nascimento=1933|morte=1983|descrição=bicampeão mundial (1958 e 1962), apelidado de Alegria do Povo|aliases=garrincha,manuel dos santos
Neymar|tipo=futebolista|nacionalidade=Brasil|nascimento=1992|descrição=maior artilheiro da seleção brasileira masculina, revelado pelo Santos|aliases=neymar
Zinedine Zidane|tipo=futebolista|nacionalidade=França|nascimento=1972|descrição=campeão do mundo em 1998 e Bola de Ouro, técnico do Real Madrid|aliases=zidane
Ayrton Senna|tipo=piloto|nacionalidade=Brasil|nascimento=1960|morte=1994|descrição=tricampeão mundial de Fórmula 1 (1988, 1990 e 1991)|aliases=senna,ayrton senna
Michael Schumacher|tipo=piloto|nacionalidade=Alemanha|nascimento=1969|descrição=heptacampeão mundial de Fórmula 1|aliases=schumacher
Lewis Hamilton|tipo=piloto|nacionalidade=Reino Unido|nascimento=1985|descrição=heptacampeão de Fórmula 1, recordista de poles|aliases=hamilton
Usain Bolt|tipo=atleta|nacionalidade=Jamaica|nascimento=1986|recorde=100 m em 9,58 s e 200 m em 19,19 s|descrição=o homem mais rápido do mundo, octacampeão olímpico|aliases=bolt,usain bolt
Michael Phelps|tipo=nadador|nacionalidade=Estados Unidos|nascimento=1985|recorde=23 medalhas de ouro olímpicas|descrição=maior medalhista olímpico da história|aliases=phelps
Michael Jordan|tipo=basquetebolista|nacionalidade=Estados Unidos|nascimento=1963|descrição=seis títulos da NBA com o Chicago Bulls, ícone do basquete|aliases=michael jordan,jordan
LeBron James|tipo=basquetebolista|nacionalidade=Estados Unidos|nascimento=1984|descrição=maior pontuador da história da NBA|aliases=lebron,lebron james
Roger Federer|tipo=tenista|nacionalidade=Suíça|nascimento=1981|descrição=20 títulos de Grand Slam, recordista de semanas no topo|aliases=federer
Rafael Nadal|tipo=tenista|nacionalidade=Espanha|nascimento=1986|descrição=22 títulos de Grand Slam, 14 deles em Roland Garros|aliases=nadal,rafael nadal
Novak Djokovic|tipo=tenista|nacionalidade=Sérvia|nascimento=1987|descrição=recorde de 24 títulos de Grand Slam no tênis masculino|aliases=djokovic
Serena Williams|tipo=tenista|nacionalidade=Estados Unidos|nascimento=1981|descrição=23 títulos de Grand Slam em simples|aliases=serena williams,serena
Marta|tipo=futebolista|nacionalidade=Brasil|nascimento=1986|descrição=seis vezes eleita a melhor jogadora do mundo pela FIFA|aliases=marta silva,marta vieira
Simone Biles|tipo=ginasta|nacionalidade=Estados Unidos|nascimento=1997|descrição=maior ginasta da história, com mais de 30 medalhas mundiais|aliases=simone biles,biles
Gustavo Kuerten|tipo=tenista|nacionalidade=Brasil|nascimento=1976|descrição=tricampeão de Roland Garros (1997, 2000 e 2001), o Guga|aliases=guga,kuerten
Hortência|tipo=basquetebolista|nacionalidade=Brasil|nascimento=1959|descrição=maior cestinha da história da seleção brasileira feminina|aliases=hortencia
Robert Lewandowski|tipo=futebolista|nacionalidade=Polônia|nascimento=1988|descrição=artilheiro e duas vezes melhor do mundo pela FIFA|aliases=lewandowski
Kylian Mbappé|tipo=futebolista|nacionalidade=França|nascimento=1998|descrição=campeão do mundo em 2018 e artilheiro da Copa de 2022|aliases=mbappe,mbappé
"""

ESPORTE_GERAL = """
Copa do Mundo|tipo=competição|organização=FIFA|periocidade=a cada quatro anos|primeira_edição=1930|maior_campeão=Brasil, com 5 títulos (1958, 1962, 1970, 1994 e 2002)|descrição=principal torneio de futebol do mundo|aliases=copa do mundo,copa do mundo fifa
Liga dos Campeões|tipo=competição|organização=UEFA|periocidade=anual|primeira_edição=1955|maior_campeão=Real Madrid, com 15 títulos|descrição=principal torneio europeu de clubes|aliases=liga dos campeoes,champions league
Brasileirão|tipo=competição|organização=CBF|periocidade=anual|primeira_edição=1959 (Taça Brasil)|maior_campeão=Palmeiras, com 12 títulos brasileiros|descrição=campeonato brasileiro de futebol da série A|aliases=brasileirao,campeonato brasileiro
Jogos Olímpicos|tipo=competição|organização=COI|periocidade=a cada quatro anos|primeira_edição=1896|descrição=maior evento esportivo multiesportivo do mundo|aliases=olimpiadas,jogos olimpicos
NBA|tipo=liga|organização=Estados Unidos|primeira_edição=1946|maior_campeão=Boston Celtics, com 18 títulos|descrição=principal liga de basquete do mundo|aliases=nba
Maracanã|tipo=estádio|local=Rio de Janeiro|capacidade=78.838 espectadores na configuração atual|inauguração=16 de junho de 1950|descrição=Estádio Jornalista Mário Filho, palco da final de 1950 e da abertura de 2014|aliases=maracana,estádio do maracanã
Mineirão|tipo=estádio|local=Belo Horizonte|capacidade=61.846 espectadores|inauguração=5 de setembro de 1965|descrição=Estádio Governador Magalhães Pinto, palco do 7 a 1 em 2014|aliases=mineirao
"""


def main() -> None:
    entidades = []
    for linha in COPAS.strip().splitlines():
        ano, campeao, vice, sede, times = [p.strip() for p in linha.split("|")]
        entidades.append({
            "n": f"Copa do Mundo de {ano}", "t": "edição de Copa do Mundo",
            "al": [f"copa de {ano}", f"copa do mundo {ano}", f"mundial de {ano}"],
            "a": {"ano": ano, "campeao": campeao, "vice": vice, "sede": sede,
                  "numero_de_selecoes": times},
        })
    for linha in ARTILHEIROS.strip().splitlines():
        ano, jogador, pais, gols = [p.strip() for p in linha.split("|")]
        entidades.append({
            "n": f"Artilheiro da Copa de {ano}", "t": "artilheiro de Copa",
            "al": [f"artilheiro da copa de {ano}", f"artilheiro de {ano}"],
            "a": {"ano": ano, "jogador": jogador, "pais": pais, "gols": gols},
        })
    for linha in OLIMPIADAS.strip().splitlines():
        partes = [p.strip() for p in linha.split("|")]
        ano, cidade, pais, estacao, nota = partes[0], partes[1], partes[2], partes[3], partes[4]
        entidades.append({
            "n": f"Jogos Olímpicos de {ano}", "t": "edição olímpica",
            "al": [f"olimpiadas de {ano}", f"olimpíadas de {ano}", f"jogos de {ano}"],
            "a": {"ano": ano, "cidade": cidade, "pais": pais, "estacao": estacao,
                  "nota": nota},
        })
    for bloco in (ATLETAS, ESPORTE_GERAL):
        for linha in bloco.strip().splitlines():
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
            tipo = attrs.pop("tipo", "esportista")
            entidades.append({"n": nome.strip(), "t": tipo, "al": aliases, "a": attrs})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"categoria": "esporte", "entidades": entidades},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(entidades)} entidades")


if __name__ == "__main__":
    main()
