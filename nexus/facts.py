"""Consulta estruturada de fatos: entidade + relação → valor, com composição em pt-BR.

A memória "estatística" (nexus/kb.py) responde por similaridade de texto. Esta
camada responde por **consulta**, como um banco de dados semântico:

    pergunta → entidade reconhecida → relação pedida → valor da base → frase

Por ser composicional, a mesma pergunta funciona em dezenas de formas ("qual a
capital da Argentina?", "a Argentina tem qual capital?", "capital argentina?").
Três mecanismos extras cobrem o que a consulta direta não pega:

* **busca reversa** — a pergunta cita o valor ("qual país tem Brasília como
  capital?") e o índice valor → (entidade, relação) acha o par;
* **superlativos** — "qual o rio mais extenso do mundo" procura o fato cujo
  texto contém aquele superlativo, sem precisar de uma entrada por frase;
* **ordinais** — "quem foi o primeiro presidente do Brasil" ordena o conjunto
  por número/mandato e devolve o primeiro.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from .tokenizer import strip_accents

FACTS_DIR = Path(__file__).resolve().parent.parent / "data" / "facts"

# --------------------------------------------------------------------------- #
# Léxico de relações: frase na pergunta → atributos aceitos na base.
# Frases mais específicas primeiro (o casamento escolhe a mais longa).
# --------------------------------------------------------------------------- #
RELATIONS: List[Tuple[str, Tuple[str, ...]]] = [
    ("quem escreveu", ("autor",)),
    ("quem e o autor", ("autor",)),
    ("quem foi o autor", ("autor",)),
    ("quem pintou", ("autor",)),
    ("quem compos", ("autor",)),
    ("quem cantou", ("autor",)),
    ("quem dirigiu", ("diretor",)),
    ("quem e o diretor", ("diretor",)),
    ("quem inventou", ("autor", "inventor")),
    ("quem criou", ("autor", "criador")),
    ("quem descobriu", ("autor", "descobridor")),
    ("quem fundou", ("autor", "fundador")),
    ("quem desenvolveu", ("autor", "criador")),
    ("quem prop", ("autor",)),
    ("quem formulou", ("autor",)),
    ("quem construiu", ("autor", "construtor")),
    ("autoria", ("autor",)),
    ("autor", ("autor",)),
    ("diretor", ("diretor",)),
    ("capital", ("capital",)),
    ("moeda", ("moeda",)),
    ("dinheiro", ("moeda",)),
    ("continente", ("continente",)),
    ("idioma", ("idioma",)),
    ("lingua oficial", ("idioma",)),
    ("linguas", ("idioma",)),
    ("lingua", ("idioma",)),
    ("populacao", ("populacao",)),
    ("habitantes", ("populacao",)),
    ("quantas pessoas", ("populacao",)),
    ("extensao territorial", ("area",)),
    ("area", ("area",)),
    ("tamanho", ("area",)),
    ("localizacao", ("local",)),
    ("onde fica", ("local",)),
    ("onde esta", ("local",)),
    ("onde se localiza", ("local",)),
    ("local", ("local",)),
    ("regiao", ("regiao",)),
    ("sigla", ("sigla",)),
    ("altura", ("altura",)),
    ("quao alto", ("altura",)),
    ("metros de altura", ("altura",)),
    ("comprimento", ("comprimento",)),
    ("profundidade", ("profundidade",)),
    ("quao profundo", ("profundidade",)),
    ("distancia do sol", ("distancia_sol", "distancia_terra")),
    ("distancia da terra", ("distancia_terra",)),
    ("quantas luas", ("luas",)),
    ("luas", ("luas",)),
    ("diametro", ("diametro",)),
    ("orbita", ("orbita",)),
    ("quando nasceu", ("nascimento",)),
    ("ano de nascimento", ("nascimento",)),
    ("quando morreu", ("morte",)),
    ("mandato", ("mandato",)),
    ("quando governou", ("mandato",)),
    ("em que ano", ("data", "ano", "nascimento", "morte", "inauguracao",
                    "fundacao", "formacao")),
    ("que ano", ("data", "ano", "nascimento", "morte", "inauguracao",
                 "fundacao", "formacao")),
    ("quando foi", ("data", "ano", "inauguracao", "fundacao")),
    ("quando ocorreu", ("data", "ano")),
    ("quando aconteceu", ("data", "ano")),
    ("que dia", ("data",)),
    ("data de", ("data", "ano")),
    ("ano", ("ano", "data", "nascimento", "inauguracao")),
    ("quem ganhou a copa", ("campeao",)),
    ("quem venceu a copa", ("campeao",)),
    ("quem foi o campeao", ("campeao",)),
    ("campeao", ("campeao",)),
    ("vice", ("vice",)),
    ("segundo lugar", ("vice",)),
    ("quem sediou", ("sede",)),
    ("pais-sede", ("sede",)),
    ("sede", ("sede",)),
    ("artilheiro", ("jogador",)),
    ("quantos gols", ("gols",)),
    ("numero atomico", ("numero_atomico",)),
    ("simbolo", ("simbolo",)),
    ("tabela periodica", ("tabela",)),
    ("valor", ("valor",)),
    ("constante", ("valor",)),
    ("nacionalidade", ("nacionalidade",)),
    ("de que pais", ("nacionalidade", "pais")),
    ("cargo", ("cargo",)),
    ("numero do", ("numero",)),
    ("partido", ("partido",)),
    ("genero", ("genero",)),
    ("de que cidade", ("origem", "cidade", "local")),
    ("que cidade", ("origem", "cidade", "local")),
    ("onde nasceu", ("nascimento", "local", "nacionalidade")),
    ("em que pais nasceu", ("nacionalidade", "pais")),
    ("em que pais", ("nacionalidade", "pais", "local")),
    ("que organo produz", ("produz", "produtor")),
    ("que orgao produz", ("produz", "produtor")),
    ("qualified", ("produtor",)),
    ("produz", ("produz", "produtor")),
    ("que rio atravessa", ("atravessa",)),
    ("rio que atravessa", ("atravessa",)),
    ("atravessa", ("atravessa",)),
    ("que canal liga", ("liga",)),
    ("canal que liga", ("liga",)),
    ("liga", ("liga",)),
    ("quantas teclas", ("numero",)),
    ("quantos ossos", ("numero",)),
    ("quantas cordas", ("numero",)),
    ("quantas cavidades", ("numero",)),
    ("que povo", ("povo",)),
    ("qual povo", ("povo",)),
    ("quem fundou tenochtitlan", ("povo",)),
    ("em que pais foi realizada", ("sede",)),
    ("onde foi realizada", ("sede", "local")),
    ("em que pais aconteceu", ("sede", "local")),
    ("formulou", ("autor",)),
    ("nasceu", ("naturalidade", "nascimento_local")),
    ("conhecido como", ("apelido",)),
    ("e conhecido como", ("apelido",)),
    ("em que estado", ("estado", "origem", "regiao")),
    ("em qual estado", ("estado", "origem", "regiao")),
    ("realizada em", ("local",)),
    ("realizado em", ("local",)),
    ("acontece em", ("local",)),
    ("em que regiao", ("regiao",)),
    ("de qual pais", ("pais", "local")),
    ("a que pais pertence", ("pais",)),
    ("pertence", ("pais",)),
    ("quantos elementos", ("numero", "total")),
    ("que cores", ("cores",)),
    ("quais sao as cores", ("cores",)),
    ("em que data", ("data",)),
    ("que data", ("data",)),
    ("em que dia", ("data",)),
    ("em que estado nasceu", ("naturalidade", "nascimento_local")),
    ("vocalista", ("vocalista",)),
    ("significa a sigla", ("significado",)),
    ("o que significa", ("significado",)),
    ("quem criou", ("criador",)),
    ("criou", ("criador",)),
    ("canta", ("artista", "interprete")),
    ("quem canta", ("artista", "interprete")),
    ("de que estado", ("naturalidade", "origem")),
    ("que temperatura", ("valor", "temperatura")),
    ("entra em ebulicao", ("valor", "temperatura")),
    ("ebulicao", ("valor", "temperatura")),
    ("fronteira", ("fronteiras",)),
    ("quantas estrelas", ("estrelas", "numero")),
    ("que povo", ("povo",)),
    ("formula quimica", ("formula",)),
    ("formula", ("formula",)),
    ("que escala", ("descricao",)),
    ("que instrumento", ("descricao",)),
    ("qual instrumento", ("descricao",)),
    ("de que pais e", ("nacionalidade", "pais")),
    ("de que trata", ("descricao",)),
    ("sobre o que", ("descricao",)),
]

REVERSE_OK = {"capital", "moeda", "continente", "idioma", "autor", "diretor",
              "campeao", "sede", "local", "nacionalidade", "data", "ano",
              "produz", "atravessa", "liga", "origem"}

GENERIC_DESCRIBE = ("quem foi", "quem e", "o que e", "o que foi", "me fale sobre",
                    "fale sobre", "defina", "descreva", "me explique", "explica",
                    "me conta sobre", "conte sobre")

# Artigos: nomes que dispensam artigo ("de Portugal") e os masculinos que
# terminam em vogal aberta ("do Canadá").
NO_ARTICLE = {
    "portugal", "israel", "marrocos", "cabo verde", "andorra", "monaco",
    "angola", "mocambique", "honduras", "el salvador", "madagascar",
    "timor-leste", "brunei", "mianmar", "tonga", "vanuatu", "fiji", "nauru",
    "tuvalu", "palau", "kiribati", "liechtenstein", "cuba", "malta", "chipre",
    "singapura", "oma", "guine-bissau", "sao tome e principe", "sri lanka",
    "comores", "sergipe", "goias", "minas gerais", "alagoas", "pernambuco",
    "rondonia", "roraima", "santa catarina", "acre", "sergipe?"}
MASC_OVERRIDE = {"canada", "panama", "catar", "japao", "vietna", "vietnam",
                 "nepal", "uruguai", "paraguai", "vaticano", "kuwait",
                 "bahrein", "ira", "iraque", "libano", "chade", "mali",
                 "niger", "gabao", "benim", "togo", "zimbabue", "lesoto",
                 "laos", "equador", "mexico", "peru", "chile", "butao",
                 "camboja", "azerbaijao", "cazaquistao", "uzbequistao",
                 "tajiquistao", "quirguistao", "afeganistao", "paquistao",
                 "sundo?", "sudao", "essuatini", "esuatini", "islandia?",
                 "para", "amapa", "ceara", "maranhao", "piaui", "tocantins",
                 "amazonas", "mato grosso", "espirito santo", "distrito federal",
                 "rio grande do norte", "rio grande do sul", "goias?"}
PLURAL_M = {"estados unidos", "estados unidos da america", "emirados arabes unidos",
            "paises baixos", "emirados"}
PLURAL_F = {"filipinas", "maldivas", "bahamas", "seicheles", "comores",
            "ilhas salomao", "ilhas marshall", "mauricio?", "antilhas"}

# Palavras funcionais que são nome de entidade mas não podem ser casadas soltas
# (ex.: "para" é o estado Pará, mas na frase "tempo para amanhã" é preposição).
STOP_ALIASES = {
    "para", "por", "pelo", "pela", "como", "mais", "menos", "sobre", "entre",
    "desde", "apos", "ate", "sem", "sob", "num", "numa", "que", "qual", "quais",
    "quem", "onde", "quando", "era", "foi", "tem", "ter", "sao", "ser", "dos",
    "das", "uma", "uns", "umas", "sol?", "mar?", "ato?", "fez?", "rio?",
}

ORDINALS = {
    "primeiro": 1, "primeira": 1, "1": 1,
    "segundo": 2, "segunda": 2, "2": 2,
    "terceiro": 3, "terceira": 3, "3": 3,
    "quarto": 4, "quarta": 4, "4": 4,
    "quinto": 5, "quinta": 5, "5": 5,
    "ultimo": -1, "ultima": -1,
}


_PERGUNTA_ATRIBUTO = ("quem ", "em que", "quantos", "quantas", "que ano",
                      "qual o", "qual a", "onde", "de que", "que dia")


def _tem_relacao_forte(q: str) -> bool:
    """True quando a pergunta pede um atributo (quem/onde/quando...).

    Nesses casos a descrição genérica da entidade não basta — é preciso achar a
    relação certa — e a busca textual fica como plano B.
    """
    return any(q.startswith(p) or f" {p.strip()} " in q for p in _PERGUNTA_ATRIBUTO)


def _attr_key(name: str) -> str:
    """Nome de atributo canônico: país → pais, numero de ossos → numero_de_ossos."""
    return _norm(str(name)).replace(" ", "_").replace("-", "_")


def _stem(word: str) -> str:
    """Normaliza plurais leves: paineis→painel, originais→original, maçãs→maçã."""
    if len(word) <= 4:
        return word
    if word.endswith("eis"):
        return word[:-3] + "el"
    if word.endswith("ais"):
        return word[:-3] + "al"
    if word.endswith("ns"):
        return word[:-2] + "m"
    if word.endswith("oes"):
        return word[:-3] + "ao"
    if word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def _norm(text: str) -> str:
    text = strip_accents((text or "").lower())
    text = re.sub(r"[^a-z0-9,%\s\-]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _clean_set(values: Sequence[str]) -> set:
    return {v.rstrip("?") for v in values}


GENERIC_VALUES = {"mundo", "terra", "planeta", "global", "nacional", "geral",
                  "todos", "todas", "europa", "america", "africa", "asia",
                  "oceania", "brasil?", "variados"}

STOP_ALIASES = _clean_set(STOP_ALIASES)
GENERIC_VALUES = _clean_set(GENERIC_VALUES)
NO_ARTICLE = _clean_set(NO_ARTICLE)
MASC_OVERRIDE = _clean_set(MASC_OVERRIDE)
PLURAL_M = _clean_set(PLURAL_M)
PLURAL_F = _clean_set(PLURAL_F)


def _de(entity: str) -> str:
    """Contração 'de' + artigo para um nome próprio (heurística linguística)."""
    n = _norm(entity)
    first = n.split(" ")[0]
    rest = n.split(" ", 1)[1] if " " in n else ""
    if n in PLURAL_M or first in PLURAL_M:
        return f"dos {entity}"
    if n in PLURAL_F or first in PLURAL_F or n.startswith("ilhas"):
        return f"das {entity}"
    if n in NO_ARTICLE or first in NO_ARTICLE:
        return f"de {entity}"
    if n in MASC_OVERRIDE or first in MASC_OVERRIDE:
        return f"do {entity}"
    if n.startswith(("estado ", "rio ", "monte ", "lago ", "oceano ", "mar ",
                     "vulcao ", "deserto ", "arquipelago ", "canal ")):
        return f"do {entity}"
    if n.startswith(("cidade ", "ilha ", "serra ", "cordilheira ", "fossa ",
                     "peninsula ", "baia ")):
        return f"da {entity}"
    if rest and first in ("ilha", "cidade"):
        return f"da {entity}"
    vowels_f = ("a", "á", "ã", "as", "ãs")
    if entity.strip().lower().endswith(vowels_f):
        return f"das {entity}" if entity.strip().lower().endswith(("as",)) else f"da {entity}"
    return f"do {entity}"


def _verbo(phrase: str) -> str:
    """Frase de abertura coerente com o verbo que o usuário usou."""
    tabela = {
        "quem escreveu": "A obra é de",
        "quem pintou": "A obra é de",
        "quem compos": "A obra é de",
        "quem cantou": "A interpretação é de",
        "quem descobriu": "A descoberta é de",
        "quem inventou": "A invenção é de",
        "quem criou": "A criação é de",
        "quem fundou": "O fundador é",
        "quem desenvolveu": "O desenvolvimento é de",
        "quem construiu": "A construção é de",
        "quem prop": "A proposta é de",
        "quem formulou": "A formulação é de",
    }
    return tabela.get(phrase, "A autoria é de")


@dataclass
class Entity:
    key: str
    name: str
    tipo: str
    aliases: List[str]
    attrs: Dict[str, str]
    categoria: str

    def get(self, *names: str) -> Optional[str]:
        for n in names:
            chave = _attr_key(n)
            if chave in self.attrs and str(self.attrs[chave]).strip():
                return str(self.attrs[chave]).strip()
        return None

    @property
    def short(self) -> str:
        return re.sub(r"\s*\([^)]*\)\s*$", "", self.name)

    def text(self) -> str:
        return _norm(" ".join(str(v) for v in self.attrs.values()) + " " +
                     " ".join(self.aliases))


@dataclass
class FactHit:
    entity: Entity
    relation: str
    value: str
    detail: Optional[str] = None
    subject: Optional[str] = None
    reverse: bool = False
    phrase: str = ""
    score: float = 1.0
    steps: List[str] = field(default_factory=list)


class FactStore:
    """Índice de entidades, aliases, relações e valores."""

    def __init__(self, path: str | Path | None = None):
        self.entities: List[Entity] = []
        self.alias_index: Dict[str, List[int]] = {}
        self.value_index: Dict[str, List[Tuple[int, str]]] = {}
        self._load(Path(path) if path else FACTS_DIR)

    # ------------------------------------------------------------------ carga
    def _load(self, path: Path) -> None:
        files = sorted(path.glob("*.json")) if path.is_dir() else [path]
        for file in files:
            data = json.loads(file.read_text(encoding="utf-8"))
            categoria = data.get("categoria", file.stem)
            for item in data["entidades"]:
                self._add(Entity(key=_norm(item["n"]), name=item["n"],
                                 tipo=item.get("t", "fato"),
                                 aliases=[a for a in item.get("al", []) if a],
                                 attrs={_attr_key(k): v
                                        for k, v in item.get("a", {}).items()},
                                 categoria=categoria))

    def _add(self, entity: Entity) -> None:
        idx = len(self.entities)
        self.entities.append(entity)
        for alias in [entity.name] + entity.aliases:
            key = _norm(alias)
            if len(key) >= 3:
                self.alias_index.setdefault(key, []).append(idx)
        for attr, value in entity.attrs.items():
            for part in re.split(r"[,;/]| e (?=[a-z])", str(value)):
                vkey = _norm(part)
                if len(vkey) >= 5 and vkey not in GENERIC_VALUES:
                    self.value_index.setdefault(vkey, []).append((idx, attr))

    # ------------------------------------------------------------------ infos
    def size(self) -> int:
        return len(self.entities)

    def n_facts(self) -> int:
        return sum(len(e.attrs) for e in self.entities)

    # ---------------------------------------------------------------- matching
    def _match_relation(self, q: str) -> Tuple[Optional[str], List[str], str]:
        best: Tuple[int, Optional[str], List[str], str] = (0, None, [], "")
        for phrase, attrs in RELATIONS:
            if phrase in q and len(phrase) > best[0]:
                best = (len(phrase), attrs[0], list(attrs), phrase)
        return best[1], best[2], best[3]

    def _match_entities(self, q: str, raw: str = "") -> List[Tuple[int, str]]:
        padded = f" {q} "
        raw_norm = re.sub(r"\s+", " ", (raw or ""))
        hits: List[Tuple[int, str, int]] = []
        for alias, idxs in self.alias_index.items():
            if alias in STOP_ALIASES:
                # palavra funcional só vale como nome se vier capitalizada
                # ("Pará") ou em posição de substantivo ("do para")
                plano = strip_accents(raw_norm)
                capitalizado = re.search(r"\b" + re.escape(alias.capitalize()) + r"\b",
                                         plano)
                artigo = re.search(r"\b(d[oae]s?|n[oae]s?|em)\s+" +
                                   re.escape(alias) + r"\b", plano.lower())
                if not (capitalizado or artigo):
                    continue
            if f" {alias} " in padded:
                for idx in idxs:
                    hits.append((len(alias), alias, idx))
        # aliases com palavras intercaladas: "Copa do Mundo de futebol de 1950"
        palavras = q.split()
        for alias, idxs in self.alias_index.items():
            toks = alias.split()
            if len(toks) < 3 or len(alias) < 12 or f" {alias} " in padded:
                continue
            if alias in STOP_ALIASES:
                continue
            if toks[0] not in palavras:
                continue
            pos, gaps, ok = palavras.index(toks[0]) + 1, 0, True
            for t in toks[1:]:
                while pos < len(palavras) and palavras[pos] != t:
                    pos += 1
                    gaps += 1
                if pos >= len(palavras):
                    ok = False
                    break
                pos += 1
            if ok and gaps <= 3:
                for idx in idxs:
                    hits.append((len(alias) - 1, alias, idx))

        hits.sort(key=lambda t: (-t[0], t[1]))
        aceitos: List[str] = []
        out: List[Tuple[int, str]] = []
        for _, alias, idx in hits:
            if any(alias in a for a in aceitos):
                continue
            aceitos.append(alias)
            out.append((idx, alias))
            if len(out) >= 5:
                break
        return out

    def _type_bonus(self, entity: Entity, q: str) -> float:
        """Prefere a entidade cujo tipo casa com um substantivo da pergunta."""
        tipo = _norm(entity.tipo)
        bonus = 0.0
        for word in set(q.split()):
            if len(word) >= 4 and word in tipo:
                bonus += 0.35
        return bonus

    def _reverse(self, q: str, attrs: Sequence[str]) -> Optional[FactHit]:
        padded = f" {q} "
        best = None
        for vkey, pairs in self.value_index.items():
            if f" {vkey} " not in padded:
                continue
            for idx, attr in pairs:
                if attr not in attrs:
                    continue
                entity = self.entities[idx]
                score = len(vkey) + self._type_bonus(entity, q) * 5
                if best is None or score > best[0]:
                    best = (score, entity, attr, vkey)
        if not best:
            return None
        _, entity, attr, vkey = best
        return FactHit(entity=entity, relation=attr, value=entity.name,
                       subject=vkey, reverse=True, score=0.9,
                       steps=[f"busca reversa: o valor '{vkey}' aparece em "
                              f"{entity.name} ({entity.tipo})"])

    # ------------------------------------------------------------- textual
    TIPO_WORDS = ("bioma", "rocha", "oceano", "deserto", "instrumento", "escala",
                  "animal", "poeta", "escritor", "pintor", "rio", "montanha",
                  "planeta", "esporte", "cidade", "canal", "estreito", "mar",
                  "vulcão", "vulcao", "gênero", "genero", "país", "pais",
                  "moeda", "elemento", "osso", "órgão", "orgao", "tecido",
                  "linguagem", "droga", "prato", "doce", "estado", "metal",
                  "rede social", "dança", "danca", "iguaria", "bebida",
                  "salgado", "canção", "cancao", "banda", "dupla")

    def _textual(self, q: str, estrito: bool = False) -> Optional[FactHit]:
        """Casa a pergunta com a descrição de uma entidade do tipo pedido."""
        genericos = {"qual", "quais", "como", "onde", "quando", "porque", "para",
                     "sobre", "entre", "mundo", "brasileiro", "brasileira",
                     "conhecido", "conhecida", "famoso", "famosa", "grande",
                     "maior", "menor", "localizado", "localizada", "forma",
                     "durante", "tempo", "longo", "também", "tambem", "tipo",
                     "seguinte", "abaixo", "acima", "todos", "todas"}
        termos = [_stem(w) for w in q.split() if len(w) >= 5 and w not in genericos]
        if len(termos) < 2:
            return None
        docs = [set(_stem(w) for w in e.text().split()) for e in self.entities]
        total = max(1, len(docs))
        peso = {}
        for t in termos:
            df = sum(1 for d in docs if t in d)
            peso[t] = 1.0 + math.log(total / (1 + df))
        tipos = [t for t in self.TIPO_WORDS if t in q]
        melhor = None
        for e in self.entities:
            texto = e.text()
            if tipos:
                if estrito:
                    if not any(t in _norm(e.tipo) for t in tipos):
                        continue
                else:
                    alvo = _norm(e.tipo) + " " + texto
                    if not any(t in alvo for t in tipos):
                        continue
            palavras_e = set(_stem(w) for w in texto.split())
            acertos = [t for t in termos if t in palavras_e or t in texto]
            if len(acertos) < 2:
                continue
            pontos = sum(peso[t] for t in acertos)
            precisao = len(acertos) / len(termos)
            chave = (round(pontos, 3), precisao)
            if melhor is None or chave > melhor[0]:
                melhor = (chave, e)
        if not melhor:
            return None
        (pontos, precisao), entity = melhor
        if precisao < 0.4:
            return None
        return self._describe(entity, extra_steps=[
            f"casamento textual: {pontos}/{len(termos)} termos da pergunta "
            f"aparecem na descrição ({precisao:.0%})"])

    # -------------------------------------------------------------- ordinais
    def _ordinal(self, q: str) -> Optional[FactHit]:
        words = q.split()
        found = None
        for i, word in enumerate(words):
            if word in ORDINALS:
                found = (ORDINALS[word], i)
                break
        if not found:
            return None
        position, pos = found
        tail = " ".join(words[pos:])
        # qual conjunto? casa pelo atributo cargo / tipo das entidades
        best_set: List[Entity] = []
        if "presidente" in tail:
            alvo = "presidente do brasil" if "brasil" in tail else (
                "presidente dos estados unidos" if ("estados unidos" in tail or
                                                    "eua" in tail or "america" in tail)
                else "")
            if alvo:
                best_set = [e for e in self.entities if _norm(e.tipo) == alvo]
        if not best_set:
            return None
        def key(e: Entity):
            n = e.get("numero") or "0"
            try:
                return int(re.sub(r"\D", "", n) or 0)
            except ValueError:
                return 0
        ordered = sorted(best_set, key=key)
        if not ordered:
            return None
        idx = -1 if position == -1 else position - 1
        try:
            entity = ordered[idx]
        except IndexError:
            return None
        attrs = " · ".join(f"{k}: {v}" for k, v in entity.attrs.items()
                           if k in ("mandato", "cargo", "numero", "nota"))
        return FactHit(entity=entity, relation="descricao", value="",
                       detail=attrs, score=0.95,
                       steps=[f"ordinal reconhecido ({position}) sobre "
                              f"{len(ordered)} entidades do conjunto '{alvo}'"])

    # ----------------------------------------------------------- superlativos
    def _superlative(self, q: str) -> Optional[FactHit]:
        """Resolve 'o maior X', 'o mais alto Y' procurando o superlativo no texto."""
        m = re.search(r"\b(maior|menor|melhor|pior)(es)?\b|\b(mais\s+[a-z]{4,})\b", q)
        if not m:
            return None
        chave = re.sub(r"\s+", " ", m.group(0))
        palavras = q.split()
        inicio, fim = m.start(), m.end()
        antes = [w for w in q[:inicio].split() if len(w) >= 4][-2:]
        depois = [w for w in q[fim:].split() if len(w) >= 4][:3]
        genericos = {"mundo", "terra", "planeta", "sistema", "solar", "seria",
                     "existe", "conhecido", "voce", "pode", "dizer", "todo",
                     "todos", "qual", "quais", "planetas"}
        topicos = [w for w in antes + depois if w not in genericos]
        variantes = {chave, _stem(chave)}
        if chave.endswith("es"):
            variantes.add(chave[:-2])
        elif chave.endswith("s"):
            variantes.add(chave[:-1])
        candidatos = []
        for e in self.entities:
            texto = e.text()
            if not any(v in texto for v in variantes):
                continue
            pontos = sum(1 for w in topicos if w in texto)
            if not pontos:
                continue        # exige ao menos um termo de conteúdo
            # "segundo maior oceano" não pode vencer "o maior oceano"
            for ordinal in ("segundo", "terceiro", "quarto", "quinto", "menor"):
                if f"{ordinal} {chave}" in texto:
                    pontos -= 2
            for t in topicos:
                if f"{chave} {t}" in texto or f"{t} {chave}" in texto:
                    pontos += 2
            candidatos.append((pontos, len(e.get("descricao", "descrição") or ""), e))
        if not candidatos:
            return None
        candidatos.sort(key=lambda t: (-t[0], t[1]))
        melhor = candidatos[0]
        if melhor[0] <= 0:
            return None
        return self._describe(melhor[2], extra_steps=[
            f"superlativo '{chave}' localizado na base para "
            f"{', '.join(topicos[:3])}"])

    # -------------------------------------------------------------- "primeiros"
    SINONIMOS = {
        "pessoa": ("ser humano", "pessoa", "homem"),
        "mulher": ("mulher", "mulher a"),
        "homem": ("homem", "ser humano", "pessoa"),
        "pais": ("país", "pais"),
        "presidente": ("presidente",),
        "pintor": ("pintor", "pintora"),
        "escritor": ("escritor", "escritora"),
    }

    def _firsts(self, q: str) -> Optional[FactHit]:
        """Resolve 'a primeira mulher a...', 'o primeiro ser humano a...'."""
        m = re.search(r"\b(primeir[oa])\s+([a-z]{4,})", q)
        if not m:
            return None
        ord_, noun = m.group(1), m.group(2)
        termos = [w for w in q.split() if len(w) >= 4]
        melhor = None
        for e in self.entities:
            texto = e.text()
            if "primeir" not in texto:
                continue
            sinonimos = self.SINONIMOS.get(noun, (noun,))
            if not any(s in texto for s in sinonimos):
                continue
            pontos = sum(1 for w in termos if w in texto)
            if pontos < 2:
                continue
            if melhor is None or pontos > melhor[0]:
                melhor = (pontos, e)
        if not melhor:
            return None
        return self._describe(melhor[1], extra_steps=[
            f"fato de 'primeiro(a) {noun}' localizado para os termos "
            f"{', '.join(termos[:4])}"])

    # ------------------------------------------------------------ composição
    def _describe(self, entity: Entity, extra_steps: Optional[List[str]] = None) -> FactHit:
        desc = entity.get("descricao", "descrição")
        bits = []
        for attr in ("nascimento", "morte", "mandato", "numero", "nacionalidade",
                     "cargo", "local", "data", "ano", "autor", "altura",
                     "comprimento", "capital", "moeda"):
            value = entity.get(attr)
            if value and attr not in ("descricao", "descrição"):
                bits.append(f"{attr.replace('_', ' ')}: {value}")
        steps = [f"entidade reconhecida: {entity.name} ({entity.tipo})"]
        steps.extend(extra_steps or [])
        if desc:
            return FactHit(entity=entity, relation="descricao", value=desc,
                           detail=" · ".join(bits) or None, score=0.75, steps=steps)
        return FactHit(entity=entity, relation="descricao", value="",
                       detail=" · ".join(bits) or entity.tipo, score=0.72, steps=steps)

    def lookup(self, question: str) -> Optional[FactHit]:
        q = _norm(question)
        if not q:
            return None
        attr, attr_list, phrase = self._match_relation(q)
        candidates = self._match_entities(q, question)

        # 0) pergunta superlativa ("o segundo maior oceano em área"): o
        #    superlativo manda mais que a relação solta ("área" do Pacífico)
        if re.search(r"\b(maior|menor|melhor|pior)(es)?\b", q):
            hit = self._superlative(q)
            if hit:
                return hit

        # 1) entidade + relação (o caso mais forte)
        if candidates and attr:
            melhor: Optional[Tuple[float, FactHit]] = None
            for idx, alias in candidates:
                entity = self.entities[idx]
                nomes = list(attr_list)
                for chave in entity.attrs:      # numero → numero_ossos
                    for base in attr_list:
                        if chave.startswith(base) and chave not in nomes:
                            nomes.append(chave)
                for name in nomes:
                    value = entity.get(name)
                    if not value:
                        continue
                    score = 1.0 + self._type_bonus(entity, q) + min(0.05, 0.002 * len(alias))
                    extra = entity.get("descricao", "descrição")
                    if name in ("campeao", "vice", "sede"):
                        extra = " · ".join(
                            f"{k}: {v}" for k, v in entity.attrs.items()
                            if k in ("sede", "vice", "campeao", "ano"))
                    hit = FactHit(entity=entity, relation=name, value=value,
                                  detail=extra, phrase=phrase,
                                  score=score,
                                  steps=[f"entidade: {entity.name} ({entity.tipo})",
                                         f"relação: '{phrase}' → atributo '{name}'"])
                    if melhor is None or score > melhor[0]:
                        melhor = (score, hit)
            if melhor:
                return melhor[1]

        # 2) "primeiro(a) X" ("a primeira mulher a ganhar um Nobel")
        hit = self._firsts(q)
        if hit:
            return hit

        # 2b) superlativo ("o rio mais extenso do mundo")
        hit = self._superlative(q)
        if hit:
            return hit

        # 3) ordinal ("o primeiro presidente do Brasil")
        hit = self._ordinal(q)
        if hit:
            return hit

        # 4) busca reversa (a pergunta cita o valor: "rio que atravessa Paris")
        if attr and attr in REVERSE_OK:
            hit = self._reverse(q, attr_list)
            if hit:
                return hit

        pede_numero = bool(re.search(r"\b(quantos|quantas|qual o numero|"
                                     r"que numero|qual a quantidade)\b", q))

        # 4b) entidade citada por apelido específico ("terra da garoa")
        for idx, alias in candidates:
            entity = self.entities[idx]
            if " " in alias and self._type_bonus(entity, q) > 0:
                return self._describe(entity)

        # 5) busca textual restrita ao TIPO pedido ("qual prato típico ...")
        if not pede_numero:
            hit = self._textual(q, estrito=True)
            if hit and hit.score >= 0.6:
                return hit

        # 6) descrição pedida explicitamente ("quem foi X", "o que é X") ou
        #    entidade citada por nome próprio que casa com o tipo da pergunta
        if candidates and any(g in q for g in GENERIC_DESCRIBE):
            return self._describe(self.entities[candidates[0][0]])
        for idx, alias in candidates:
            entity = self.entities[idx]
            if " " in alias and self._type_bonus(entity, q) > 0:
                return self._describe(entity)

        # 6b) busca textual livre na descrição
        if not pede_numero:
            hit = self._textual(q)
            if hit:
                return hit

        # 7) só entidade, sem relação clara → descrição se houver conteúdo
        if candidates and not attr:
            entity = self.entities[candidates[0][0]]
            if entity.get("descricao", "descrição") or len(entity.attrs) >= 2:
                return self._describe(entity)
        return None

    # --------------------------------------------------------------- formato
    def compose(self, hit: FactHit) -> str:
        entity, value, attr = hit.entity, hit.value, hit.relation
        name = entity.short

        if hit.reverse:
            subject = (hit.subject or name).capitalize()
            templates = {
                "capital": f"{subject} é a capital {_de(entity.name)}.",
                "moeda": f"{subject} é a moeda {_de(name)}.",
                "continente": f"{subject} fica na {name}.",
                "idioma": f"{subject} é o idioma {_de(name)}.",
                "autor": f"A autoria é de {name}.",
                "diretor": f"A direção é de {name}.",
                "campeao": f"O campeão foi {name}.",
                "local": f"{name} fica em {subject}.",
            }
            text = templates.get(attr, f"**Resposta:** {name}")
            return text

        if attr == "descricao":
            tipo = "" if entity.tipo in ("fato", "personalidade", "") else f" ({entity.tipo})"
            if not value:
                return f"**{name}**{tipo} — {hit.detail}."
            text = f"**{name}**{tipo}: {value.rstrip('.')}."
            if hit.detail:
                text += f"\n\n_{hit.detail}_"
            return text

        templates = {
            "capital": lambda: f"A capital {_de(name)} é **{value}**.",
            "moeda": lambda: f"A moeda oficial {_de(name)} é **{value}**.",
            "continente": lambda: f"{name} fica na **{value}**.",
            "idioma": lambda: f"O idioma oficial {_de(name)} é **{value}**.",
            "populacao": lambda: f"A população {_de(name)} é de **{value}**.",
            "area": lambda: f"A área {_de(name)} é de **{value}**.",
            "local": lambda: f"{name} fica em **{value}**.",
            "regiao": lambda: f"{name} fica na região **{value}**.",
            "sigla": lambda: f"A sigla de {name} é **{value}**.",
            "autor": lambda: f"{_verbo(hit.phrase)} **{value}**.",
            "diretor": lambda: f"A direção é de **{value}**.",
            "ano": lambda: f"O ano é **{value}**.",
            "data": lambda: f"A data é **{value}**.",
            "nascimento": lambda: f"{name} nasceu em **{value}**.",
            "morte": lambda: f"{name} morreu em **{value}**.",
            "mandato": lambda: f"O mandato de {name} foi **{value}**.",
            "numero": lambda: f"O número é **{value}**.",
            "numero_atomico": lambda: f"O número atômico {_de(name)} é **{value}**.",
            "cargo": lambda: f"{name} foi **{value}**.",
            "campeao": lambda: f"O campeão foi **{value}**.",
            "vice": lambda: f"O vice-campeão foi **{value}**.",
            "sede": lambda: f"A sede foi **{value}**.",
            "altura": lambda: f"A altura é de **{value}**.",
            "comprimento": lambda: f"O comprimento é de **{value}**.",
            "profundidade": lambda: f"A profundidade é de **{value}**.",
            "distancia_sol": lambda: f"A distância do Sol é de **{value}**.",
            "luas": lambda: f"{name} tem **{value}** luas.",
            "simbolo": lambda: f"O símbolo químico {_de(name)} é **{value}**.",
            "nacionalidade": lambda: f"A nacionalidade é **{value}**.",
            "genero": lambda: f"O gênero é **{value}**.",
            "formula": lambda: f"A fórmula é **{value}**.",
            "povo": lambda: f"Foi **{value}**.",
            "temperatura": lambda: f"A temperatura é **{value}**.",
            "valor": lambda: f"O valor é **{value}**.",
            "fronteiras": lambda: f"{value}.",
            "estrelas": lambda: f"A bandeira tem **{value}** estrelas.",
            "apelido": lambda: f"**{name}** — conhecido como *{value}*.",
            "naturalidade": lambda: f"Nasceu em **{value}**.",
            "vocalista": lambda: f"O vocalista era **{value}**.",
            "significado": lambda: f"A sigla significa **{value}**.",
            "criador": lambda: f"Foi criado por **{value}**.",
            "estado": lambda: f"É do estado de **{value}**.",
            "pais": lambda: f"Pertence a **{value}**.",
            "cores": lambda: f"As cores são **{value}**.",
            "total": lambda: f"Total: **{value}**.",
            "artista": lambda: f"É de **{value}**.",
            "interprete": lambda: f"É de **{value}**.",
            "gols": lambda: f"Foram **{value}** gols.",
            "jogador": lambda: f"O artilheiro foi **{value}**.",
        }
        maker = templates.get(attr)
        text = maker() if maker else f"**{attr.replace('_', ' ').capitalize()}:** {value}"
        if hit.detail and hit.detail != value:
            text += f"\n\n_{hit.detail[:260].strip()}._"
        return text


# --------------------------------------------------------------------------- #
# Ponte com a memória estatística: cada fato vira um documento recuperável.
# --------------------------------------------------------------------------- #
_PERGUNTAS = {
    "capital": "Qual é a capital de {n}?",
    "moeda": "Qual é a moeda oficial de {n}?",
    "continente": "Em que continente fica {n}?",
    "idioma": "Qual é o idioma falado em {n}?",
    "populacao": "Qual é a população de {n}?",
    "area": "Qual é a área de {n}?",
    "local": "Onde fica {n}?",
    "regiao": "Em que região fica {n}?",
    "sigla": "Qual é a sigla de {n}?",
    "autor": "Quem é o autor de {n}?",
    "diretor": "Quem dirigiu {n}?",
    "ano": "Em que ano surgiu {n}?",
    "data": "Em que data ocorreu {n}?",
    "nascimento": "Quando nasceu {n}?",
    "morte": "Quando morreu {n}?",
    "mandato": "Qual foi o mandato de {n}?",
    "campeao": "Quem foi o campeão em {n}?",
    "vice": "Quem foi o vice-campeão em {n}?",
    "sede": "Onde aconteceu {n}?",
    "altura": "Qual é a altura de {n}?",
    "comprimento": "Qual é o comprimento de {n}?",
    "profundidade": "Qual é a profundidade de {n}?",
    "distancia_sol": "Qual é a distância de {n} até o Sol?",
    "luas": "Quantas luas tem {n}?",
    "simbolo": "Qual é o símbolo químico de {n}?",
    "numero_atomico": "Qual é o número atômico de {n}?",
    "nacionalidade": "Qual é a nacionalidade de {n}?",
    "cargo": "Qual cargo ocupou {n}?",
    "genero": "Qual é o gênero de {n}?",
    "descricao": "O que é {n}?",
    "sinopse": "Sobre o que é {n}?",
}

# Só as relações "de cartilha" entram na recuperação estatística: isso mantém
# o índice rápido (alguns milhares de documentos) sem perder cobertura.
DOC_RELATIONS = ("capital", "moeda", "continente", "idioma", "local", "autor",
                 "diretor", "campeao", "campeão", "sede", "descricao", "descrição",
                 "data", "ano", "altura", "comprimento", "profundidade",
                 "nascimento", "morte", "nacionalidade", "simbolo", "luas",
                 "moeda", "cargo", "numero", "regiao", "populacao")


def facts_to_documents(store: "FactStore") -> List:
    """Converte fatos em documentos de memória (pergunta → resposta)."""
    from .kb import Document

    docs = []
    for pos, entity in enumerate(store.entities):
        for attr, value in entity.attrs.items():
            chave = "descricao" if attr in ("descricao", "descrição") else attr
            if attr not in DOC_RELATIONS and chave not in DOC_RELATIONS:
                continue
            if chave == "descricao":
                pergunta = f"O que é {entity.name}?"
                resposta = f"{entity.name} ({entity.tipo}): {value}"
            else:
                modelo = _PERGUNTAS.get(chave)
                if not modelo:
                    continue
                pergunta = modelo.format(n=entity.name)
                resposta = f"{attr.replace('_', ' ').capitalize()} de {entity.name}: {value}"
            docs.append(Document(
                id=f"f{pos}-{chave}", topic=entity.tipo, question=pergunta,
                answer=resposta, keywords=[_norm(entity.name)] + entity.aliases[:2],
                source="facts"))
    return docs
