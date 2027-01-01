"""Gera data/facts/cultura3.json — comida típica, música pop brasileira,
tecnologia e animais com descrições "ricas" (a busca textual casa as palavras
da pergunta com estas descrições).
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "facts" / "cultura3.json"

BLOCO = """
Acarajé|tipo=prato típico|origem=Bahia|descrição=prato típico da Bahia feito com azeite de dendê e feijão-fradinho, servido com vatapá e camarão|aliases=acaraje,bolinho de feijao fradinho
Brigadeiro|tipo=doce|origem=Brasil|descrição=doce brasileiro preparado com leite condensado, chocolate em pó, manteiga e granulado, típico de festa de aniversário|aliases=brigadeiro,negrinho
Pão de queijo|tipo=iguaria|origem=Minas Gerais|descrição=iguaria tradicional de Minas Gerais feita com polvilho e queijo, assada em bolinhas|aliases=pao de queijo
Feijoada|tipo=prato típico|origem=Brasil|descrição=prato brasileiro feito com arroz, feijão preto, farofa, couve e laranja, com carnes de porco|aliases=feijoada
Quentão|tipo=bebida|origem=Nordeste do Brasil|descrição=bebida quente tradicional das festas juninas do Nordeste, feita com cachaça, gengibre e açúcar|aliases=quentao
Tapioca|tipo=iguaria|origem=Nordeste do Brasil|descrição=iguaria nordestina feita com goma de mandioca, servida com recheios doces ou salgados|aliases=tapioca
Coxinha|tipo=salgado|origem=São Paulo|descrição=salgado brasileiro de massa de batata com frango desfiado, em formato de gota|aliases=coxinha
Pastel|tipo=salgado|origem=Brasil|descrição=salgado de massa fina frita, típico de feiras livres, com recheio de carne ou queijo|aliases=pastel
Evidências|tipo=canção|artista=Chitãozinho e Xororó|ano=1990|descrição=música da dupla sertaneja Chitãozinho e Xororó, um dos maiores sucessos do sertanejo|aliases=evidencias
Renato Russo|tipo=cantor|nacionalidade=Brasil|nascimento=1960|morte=1996|descrição=vocalista e líder da banda de rock Legião Urbana, autor de Que País É Este e Tempo Perdido|aliases=renato russo
Legião Urbana (vocalista)|tipo=banda|vocalista=Renato Russo|descrição=banda de rock de Brasília cujo vocalista era Renato Russo|aliases=legiao urbana vocalista
Chitãozinho e Xororó|tipo=dupla sertaneja|nacionalidade=Brasil|descrição=dupla sertaneja brasileira que canta Evidências e outros sucessos|aliases=chitaozinho e xororo,chitaozinho xororo
Michel Teló|tipo=cantor|nacionalidade=Brasil|descrição=cantor sertanejo do sucesso Ai Se Eu Te Pego|aliases=michel telo
Roberto Carlos|tipo=cantor|nacionalidade=Brasil|descrição=conhecido como o Rei da música popular brasileira, autor de Como É Grande o Meu Amor por Você|aliases=roberto carlos
Anitta|tipo=cantor|nacionalidade=Brasil|descrição= cantora brasileira de pop e funk, do bordão Ih, papai|aliases=anitta
Luiz Gonzaga (Pernambuco)|tipo=cantor|naturalidade=Pernambuco|descrição=cantor pernambucano conhecido como Rei do Baião, autor de Asa Branca|aliases=luiz gonzaga pernambuco
Facebook|tipo=rede social|criador=Mark Zuckerberg|ano=2004|descrição=rede social criada por Mark Zuckerberg em 2004, na Universidade Harvard|aliases=facebook
World Wide Web (www)|tipo=serviço|significado=World Wide Web|descrição=a sigla www dos endereços da internet significa World Wide Web, criada por Tim Berners-Lee|aliases=www,sigla www
Ornitorrinco|tipo=animal|descrição=mamífero que põe ovos, com bico de pato, encontrado na Austrália|aliases=ornitorrinco
Morcego|tipo=animal|descrição=único mamífero capaz de voar, com asas formadas por membrana entre os dedos|aliases=morcego
Bicho-preguiça|tipo=animal|descrição=animal mais lento do mundo, que dorme a maior parte do dia nas árvores|aliases=bicho preguica,preguica
Abelha|tipo=animal|descrição=inseto que produz mel e vive em colmeias com uma rainha|aliases=abelha
Coruja|tipo=animal|descrição=ave noturna que simboliza o saber e a sabedoria|aliases=coruja
Canguru|tipo=animal|origem=Austrália|descrição=mamífero australiano que carrega os filhotes em uma bolsa, o marsúpio|aliases=canguru
Leão|tipo=animal|descrição=felino conhecido como Rei da Selva, com juba nos machos|aliases=leao,rei da selva
Elefante|tipo=animal|descrição=maior animal terrestre, com tromba e presas de marfim|aliases=elefante
Sushi|tipo=prato típico|origem=Japão|descrição=prato japonês de arroz com peixe cru, surgido no Japão|aliases=sushi
Tango|tipo=dança|origem=Argentina|descrição=dança e gênero musical famoso da Argentina, de Buenos Aires|aliases=tango
Chimarrita|tipo=dança|origem=Rio Grande do Sul|descrição=dança típica do Rio Grande do Sul|aliases=chimarrita
Cobre (fios)|tipo=metal|descrição=metal mais usado na fabricação de fios elétricos, por conduzir bem a corrente|aliases=cobre fios
Boi-bumbá|tipo=festa|local=Parintins, Amazonas|descrição=festival de Parintins no Amazonas, com Boi Garantido e Boi Caprichoso|aliases=parintins,boi garantido,boi caprichoso
Círio de Nazaré|tipo=festa|local=Belém do Pará|descrição=procissão religiosa realizada em Belém do Pará, uma das maiores do mundo|aliases=cirio de nazare
Sanfona|tipo=instrumento musical|origem=Nordeste|descrição=instrumento de teclas e fole, símbolo do forró|aliases=sanfona,acordeon
Frevo (Pernambuco)|tipo=dança|origem=Pernambuco|descrição=ritmo e dança de carnaval típicos de Pernambuco, com sombrinha e passos acrobáticos|aliases=frevo pernambuco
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
    OUT.write_text(json.dumps({"categoria": "cultura3", "entidades": entidades},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(entidades)} entidades")


if __name__ == "__main__":
    main()
