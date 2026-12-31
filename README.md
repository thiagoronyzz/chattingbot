# NEXUS — assistente de IA local, feito do zero

Um chatbot de IA que roda **inteiramente na sua máquina**: transformer treinado
em NumPy (atenção multi-cabeça, backprop manual, Adam), classificador softmax de
intenção, memória com BM25/TF-IDF e um motor simbólico de 16 domínios com
verificação dupla. Cada resposta mostra as probabilidades que a produziram.

> **Prova de fogo:** o sistema é avaliado com **10 perguntas inéditas de 10
> características diferentes**, sorteadas na hora, e comparadas com um oráculo
> independente. Se errar uma sequer, tudo é reconstruído e as perguntas trocadas.
> Resultado da última execução: **10/10 na primeira rodada** — veja
> [`docs/REPORT.md`](docs/REPORT.md).

---

## Como rodar

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

# 1. treina o transformer (~90 s em CPU), o classificador de intenção e salva em artifacts/
.venv/bin/python -m nexus.train

# 2. sobe a interface web em http://localhost:8000
.venv/bin/python -m app.server

# 3. (opcional) a prova final com 10 perguntas inéditas
.venv/bin/python -m eval.gauntlet
```

A interface aceita `PORT`/`HOST` por variável de ambiente e escuta em
`0.0.0.0`, pronta para proxying (previews, containers, VPS).

---

## O que ele faz

| Domínio | Exemplos |
|---|---|
| Aritmética exata | `(45 - 12) * 3 + 18 / 6`, `2 elevado a 10`, `raiz quadrada de 144` |
| Porcentagem | `15% de 240`, `desconto de 18,5% em R$ 3.240`, variação percentual |
| Unidades | km↔milhas, kg↔libras, L↔mL, °C↔°F, h↔min, m↔cm, bytes |
| Datas | diferença de dias, dia da semana, data + N dias |
| Estatística | média, mediana, moda, variância, desvio padrão, amplitude |
| Números | primalidade, MDC, MMC, fatorial, Fibonacci, fatoração, divisores |
| Sequências | progressão aritmética, geométrica e recursiva |
| Financeiro | juros simples e compostos |
| Combinatória | combinações, arranjos, permutações, probabilidade de dados |
| Bases | decimal → binário/hexadecimal/octal (e volta) |
| Geometria | área do círculo, Pitágoras, volume de cubo e esfera |
| Tempo | aritmética modular de relógio |
| Proporção | regra de três |
| Problemas | compras com vários itens e troco |
| Texto | reverter, contar letras/vogais/palavras, palíndromo, caixa |
| Memória | 73 fatos curados + 24 fatos de retenção **nunca vistos no treino** |

**Exemplo real de resposta**

```
P: Qual é a probabilidade de sair soma 6 no lançamento de dois dados?

**Resolução**
1. Casos favoráveis (dois dados, 36 resultados): 5
2. P = 5/36 = 0,1389 ≈ 13,89%

**Resposta:** 0,1389
_Conferido por método independente · contagem em espaço amostral finito_
```

---

## Arquitetura

```
                    ┌──────────────────────────────┐
   pergunta  ─────► │ classificador softmax        │  P(intenção | q)
                    │ TF-IDF + 4-gramas → 24 classes│  + entropia
                    └──────────────┬───────────────┘
                                   │
        ┌──────────────────────────┼───────────────────────────┐
        ▼                          ▼                           ▼
┌───────────────┐        ┌──────────────────┐        ┌──────────────────┐
│ motor simbólico│        │ memória BM25 +   │        │ transformer       │
│ 16 solvers     │        │ TF-IDF + softmax │        │ 469k parâmetros   │
│ + verificação  │        │ P(doc | q)       │        │ amostragem top-p  │
└───────┬───────┘        └────────┬─────────┘        └────────┬─────────┘
        │                         │                            │
        └────────► resposta + traço de probabilidades ◄─────────┘
                    (rota, passos, P(d|q), perplexidade,
                     entropia, confiança calibrada)
```

O roteamento é **defensivo**: o motor simbólico é sempre consultado, então um
erro do classificador de intenção não impede uma conta de ser resolvida.

### Por que híbrido?

Um transformer de 469 mil parâmetros treinado em CPU, com 14 mil tokens de
corpus, **não** é um LLM de escala. Em vez de fingir, o NEXUS usa cada peça para
o que ela faz bem:

* **simbólico** garante exatidão (fração exata, calendário, Euclides);
* **memória** garante fatos rastreáveis, inclusive fora do treino;
* **transformer** dá naturalidade e cobre conversa dentro do domínio;
* **perplexidade da pergunta** decide quando é hora de **recusar** em vez de
  inventar (detecção de fora-de-domínio: PPL ≤ 25 para gerar).

---

## A prova final (regra pedida, aplicada ao pé da letra)

`eval/gauntlet.py`:

1. treina o sistema do zero;
2. sorteia **10 perguntas de 10 características distintas** usando
   `os.urandom` (parâmetros aleatórios: números, datas, listas, fatos);
3. confere que nenhuma pergunta (nem trecho de 8 palavras) está no corpus;
4. compara cada resposta final com `eval/reference.py` — um oráculo
   **independente** (parser recursivo próprio, dias civis de Hinnant,
   `Decimal` para dinheiro), que não importa nada de `nexus/`;
5. **errou 1 ⇒ reconstrói tudo** (nova semente, novo treino) e **troca as 10
   perguntas**; repete até acertar as 10.

Execução registrada em [`docs/REPORT.md`](docs/REPORT.md): **10/10 na rodada 1**.

---

## Ficha do modelo treinado

| Item | Valor |
|---|---|
| Arquitetura | transformer decoder 2 camadas · d=96 · 4 cabeças · FFN 4× · contexto 64 |
| Parâmetros | 469.248 |
| Vocabulário | 1.250 tokens |
| Corpus | 13.839 tokens · 508 pares pergunta/resposta |
| Perda de treino | 0,157 (PPL 1,17) |
| Perda de validação | 1,84 (PPL 6,29) |
| Classificador de intenção | 24 classes · 70,9% (5-fold) |
| Treino | ~85 s em 2 núcleos de CPU, sem GPU |

---

## Limites (honestidade explícita)

* O transformer é **pequeno**: conversa bem no domínio, mas não escreve
  dissertações. Fora do domínio ele **recusa** em vez de alucinar.
* A memória é finita (97 documentos). Perguntas factuais fora dela não são
  respondidas.
* Não há acesso à internet nem a APIs de terceiros: nada sai da máquina.
* A acurácia de 70,9% do roteador é medida em validação cruzada sobre ~190
  exemplos curtos — o número é honesto, não inflado.

---

## Estrutura

```
nexus/
  tokenizer.py   tokenização e normalização de português
  layers.py      softmax, LayerNorm, GELU e derivadas analíticas
  model.py       transformer com forward/backward manuais
  optim.py       AdamW, clipping, agenda cosseno
  sampling.py    temperatura, top-k, top-p, beam search, entropia
  intent.py      regressão softmax de intenção (treinada)
  kb.py          BM25 + TF-IDF + posterior softmax
  reasoning.py   16 solvers simbólicos com verificação dupla
  persona.py     personalidade e formato de resposta
  corpus.py      montagem do corpus (held-out excluído)
  train.py       laço de treino + persistência
  agent.py       orquestração e traço cognitivo
app/
  server.py      HTTP da biblioteca padrão, 0.0.0.0
  static/        interface (HTML/CSS/JS puros)
eval/
  reference.py   oráculos independentes
  questions.py   gerador de perguntas inéditas (16 características)
  grader.py      corretor que lê apenas o texto final
  gauntlet.py    ciclo "errou 1 → reconstrói tudo"
docs/
  MATH.md        todas as fórmulas (atenção, backprop, Adam, BM25, softmax)
  REPORT.md      resultado da prova final
tests/
  test_engine.py gradientes numéricos, causalidade, amostragem
  test_system.py 33 testes de raciocínio, memória, agente e corretor
```

## Testes

```bash
.venv/bin/python tests/test_engine.py    # 18 testes (inclui gradiente por diferenças finitas)
.venv/bin/python tests/test_system.py    # 33 testes (inclui 100 sementes × 16 geradores)
```

Os testes de gradiente comparam cada derivada analítica com diferenças finitas
centrais — se qualquer conta do backward estiver errada, o teste acusa.

---

## Interface

Chat com painel de **traço cognitivo**: distribuição de intenções, posterior da
memória, passos da derivação, perplexidade e entropia da geração, confiança
final e latência. Controles de temperatura e top-p afetam apenas a geração
livre — cálculos e memória são determinísticos.
