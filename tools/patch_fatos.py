"""Aplica correções e complementos às bases já geradas (idempotente).

Deve rodar **depois** dos geradores `tools/facts_*.py`, pois reescreve os JSONs
de `data/facts/`. Cada patch adiciona/atualiza atributos, aliases ou a
descrição de uma entidade existente — nunca inventa resposta nova, apenas
registra fatos que faltavam.

Uso:
    python3 tools/patch_fatos.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FACTS = ROOT / "data" / "facts"

# nome da entidade → ajustes
PATCHES: dict[str, dict] = {
    "Luiz Gonzaga": {
        "attrs": {"naturalidade": "Pernambuco",
                  "descrição": "cantor pernambucano, nascido em Exu, Pernambuco, "
                               "conhecido como o Rei do Baião, autor de Asa Branca"},
        "aliases": ["luiz gonzaga pernambuco"],
    },
    "Legião Urbana": {
        "attrs": {"vocalista": "Renato Russo",
                  "descrição": "banda de rock brasileira de Brasília cujo vocalista "
                               "era Renato Russo, com Que País É Este e Tempo Perdido"},
    },
    "Japão": {
        "attrs": {"capital": "Tóquio", "apelido": "Terra do Sol Nascente"},
        "aliases": ["terra do sol nascente", "pais do sol nascente"],
    },
    "Terra": {
        "attrs": {"descrição": "terceiro planeta a partir do Sol, o único com vida "
                               "conhecida, conhecido como Planeta Azul",
                  "apelido": "Planeta Azul"},
        "aliases": ["planeta azul"],
    },
    "Sergipe": {
        "attrs": {"posicao": "menor estado do Brasil em extensão territorial",
                  "descrição": "menor estado do Brasil em extensão territorial, "
                               "com cerca de 21,9 mil km², capital Aracaju"},
    },
    "Dom Pedro II": {
        "attrs": {"descrição": "imperador mais famoso do Brasil, que governou de "
                               "1840 a 1889 e foi deposto pela Proclamação da República"},
    },
    "Cobre": {
        "attrs": {"descrição": "metal mais usado na fabricação de fios elétricos, "
                               "por ser ótimo condutor de corrente elétrica"},
    },
    "Mark Zuckerberg": {
        "attrs": {"descrição": "empresário que criou o Facebook em 2004, na "
                               "Universidade Harvard"},
    },
    "World Wide Web": {
        "attrs": {"significado": "World Wide Web",
                  "descrição": "a sigla www dos endereços da internet significa "
                               "World Wide Web, criada por Tim Berners-Lee"},
    },
    "Esqueleto humano": {
        "attrs": {"numero_ossos": "206", "numero_ossos_bebe": "300",
                  "descrição": "conjunto de 206 ossos no adulto e cerca de 300 no "
                               "recém-nascido"},
    },
    "Nilo": {
        "attrs": {"descrição": "rio mais extenso do continente africano, que "
                               "atravessa o Egito e deságua no Mediterrâneo"},
    },
    "Rio Amazonas": {
        "attrs": {"descrição": "rio mais extenso e mais caudaloso do mundo, com "
                               "cerca de 6.992 km, na América do Sul"},
    },
    "Urano": {
        "attrs": {"descrição": "planeta que gira deitado, com o eixo de rotação "
                               "muito inclinado, cerca de 98 graus"},
    },
    "brasil:São Paulo": {
        "attrs": {"descrição": "estado do Sudeste do Brasil, capital São Paulo, "
                               "o mais populoso do país"},
    },
    "Frevo": {
        "attrs": {"estado": "Pernambuco", "origem": "Pernambuco"},
    },
    "Argentina": {
        "attrs": {"descrição": "país da América do Sul famoso pelo tango e pelo "
                               "futebol, capital Buenos Aires"},
    },
    "Bahia": {
        "attrs": {"descrição": "estado brasileiro do Nordeste, capital Salvador, "
                               "famoso pelo acarajé, pelo axé e pelo carnaval"},
    },
    "Mercúrio (metal)": {
        "aliases": ["mercurio metal"],
    },
}


def main() -> int:
    alterados = 0
    for arquivo in sorted(FACTS.glob("*.json")):
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        mudou = False
        for item in dados["entidades"]:
            patch = PATCHES.get(item["n"]) or PATCHES.get(
                f"{dados.get('categoria', '')}:{item['n']}")
            if not patch:
                continue
            for chave, valor in patch.get("attrs", {}).items():
                if item["a"].get(chave) != valor:
                    item["a"][chave] = valor
                    mudou = True
            for alias in patch.get("aliases", []):
                if alias not in item["al"]:
                    item["al"].append(alias)
                    mudou = True
        if mudou:
            arquivo.write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n",
                               encoding="utf-8")
            alterados += 1
            print(f"patch: {arquivo.relative_to(ROOT)}")
    existentes = set()
    for f in FACTS.glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        for it in d["entidades"]:
            existentes.add(it["n"])
            existentes.add(f"{d.get('categoria', '')}:{it['n']}")
    faltando = [n for n in PATCHES if n not in existentes]
    if faltando:
        print("sem entidade correspondente:", ", ".join(faltando))
    print(f"{alterados} arquivo(s) atualizado(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
