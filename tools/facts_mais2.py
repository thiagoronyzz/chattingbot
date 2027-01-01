"""Gera data/facts/mais2.json — invenções brasileiras, geografia mundial,
corpo humano, astronomia e símbolos nacionais que faltavam na base.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "facts" / "mais2.json"

BLOCO = """
Chuveiro elétrico|tipo=invenção|origem=Brasil|ano=1940|descrição=aparelho inventado no Brasil, na década de 1940, para aquecer a água do banho por resistência elétrica|aliases=chuveiro eletrico,chuveiro
Sydney|tipo=cidade|país=Austrália|descrição=cidade da Austrália, capital do estado de Nova Gales do Sul, conhecida pela Opera House|aliases=sydney
Tabela periódica|tipo=tabela|numero=118|descrição=tabela que organiza os 118 elementos químicos conhecidos, por número atômico|aliases=tabela periodica,tabela de elementos
Sol (massa)|tipo=estrela|massa_sistema_solar=99,9%|descrição=estrela do sistema solar que concentra 99,9% de toda a massa do sistema, com temperatura de 5.500 °C na superfície|aliases=sol massa
Sol (estrela)|tipo=estrela|descrição=estrela mais próxima da Terra, que concentra 99,9% da massa do sistema solar|aliases=sol estrela
Anta|tipo=animal|descrição=maior mamífero da fauna brasileira, com até 300 kg e focinho comprido, também chamada tapir|aliases=anta,tapir
Jamaica|tipo=país|continente=América|capital=Kingston|descrição=país caribenho cuja bandeira é a única do mundo sem as cores branco, vermelho ou azul|aliases=jamaica
Estribo|tipo=osso|local=ouvido médio|descrição=menor osso do corpo humano, com 3 mm, localizado no ouvido médio, junto ao martelo e à bigorna|aliases=estribo
Torre de Pisa|tipo=monumento|local=Pisa, Itália|descrição=monumento histórico italiano famoso pela inclinação, no campo dos Milagres, em Pisa|aliases=torre de pisa,torre de pizza
Groenlândia|tipo=território|país=Dinamarca|descrição=maior ilha do mundo, território autônomo da Dinamarca, coberta de gelo|aliases=groenlandia
Faixa presidencial|tipo=símbolo|cores=verde e amarela|descrição=faixa usada pelo presidente do Brasil, nas cores verde e amarela, com o brasão da República|aliases=faixa presidencial
Estado do Amazonas|tipo=estado brasileiro|capital=Manaus|area=1,56 milhão de km²|descrição=maior estado do Brasil em extensão territorial, com cerca de 1,56 milhão de km², capital Manaus|aliases=amazonas estado,maior estado do brasil
Região Nordeste|tipo=região|estados=9|descrição=região do Brasil com o maior número de estados, nove, do Maranhão à Bahia|aliases=regiao nordeste,nordeste regiao
São Paulo (cidade)|tipo=cidade|estado=São Paulo|descrição=cidade brasileira conhecida como Terra da Garoa, capital do estado de São Paulo, fundada em 1554|aliases=terra da garoa,sao paulo cidade
Opera House de Sydney|tipo=monumento|local=Sydney, Austrália|descrição=teatro de ópera à beira do porto de Sydney, na Austrália, patrimônio da humanidade|aliases=opera house
Kilimanjaro|tipo=montanha|local=Tanzânia|altura=5.895 m|descrição=montanha mais alta da África, na Tanzânia|aliases=kilimanjaro
Machu Picchu (Peru)|tipo=sítio arqueológico|local=Peru|descrição=cidade inca no Peru, descoberta por Hiram Bingham em 1911|aliases=machu picchu peru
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
    for linha in BLOCO.strip().splitlines():
        linha = linha.strip()
        if not linha:
            continue
        item = _attrs(linha)
        item["t"] = item["a"].pop("tipo", "fato")
        entidades.append(item)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"categoria": "mais2", "entidades": entidades},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(entidades)} entidades")


if __name__ == "__main__":
    main()
