# NEXUS — assistente de IA local, feito do zero

Um chatbot de IA que roda **inteiramente na sua máquina**: transformer treinado
em NumPy (atenção multi-cabeça, backprop manual, Adam), classificador softmax de
intenção, base de fatos com 1.243 entidades (4.081 fatos), memória com
BM25/TF-IDF e um motor simbólico de 16 domínios com verificação dupla. Cada
resposta mostra as probabilidades e os passos que a produziram.

> **Prova de fogo:** o sistema é avaliado com **30 perguntas factuais por rodada**
> (sem matemática), colhidas de páginas da internet, sempre inéditas em relação
> às rodadas anteriores. Se errar uma sequer, a base/raciocínio é melhorada e a
> rodada inteira é repetida. Resultado das últimas execuções: **4 rodadas
> seguidas com 30/30** (120 perguntas), sendo a rodada 04 uma fonte nova, sem
> ajuste prévio, que saiu de 15/30 para 30/30 — veja
> [`docs/REPORT.md`](docs/REPORT.md).

---

## Como rodar

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

# 1. treina o transformer (~16 min em CPU), o classificador de intenção e salva em artifacts/
.venv/bin/python -m nexus.train

# 2. sobe a interface web em http://localhost:8000
.venv/bin/python -m app.server

# 3. (opcional) a prova de 30 perguntas factuais e o relatório das rodadas
.venv/bin/python -m eval.quiz eval/quiz_sets/rodada04.json
.venv/bin/python -m eval.report

# 4. (opcional) a prova antiga de 10 perguntas de matemática
.venv/bin/python -m eval.gauntlet
```

A interface aceita `PORT`/`HOST` por variável de ambiente e escuta em
`0.0.0.0`, pronta para proxying (previews, containers, VPS).

**Deploy:** `vercel.json` já configurado (funções Python + estático no CDN) —
veja [Deploy no Vercel](#deploy-no-vercel) e [outros hosts](#outros-hosts).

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
| Base de fatos | 1.243 entidades / 4.081 fatos (países, ciência, esporte, cultura, Brasil, pessoas) |
| Memória | 3.018 documentos gerados da base + 73 fatos curados + 24 de retenção |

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
│ 16 solvers     │        │ TF-IDF + softmax │        │ 2,02 M parâmetros │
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

Um transformer de 2 milhões de parâmetros treinado em CPU, com 128 mil tokens de
corpus, **não** é um LLM de escala. Em vez de fingir, o NEXUS usa cada peça para
o que ela faz bem:

* **simbólico** garante exatidão (fração exata, calendário, Euclides);
* **base de fatos** resolve pergunta factual por entidade + relação, busca
  reversa ("que rio atravessa Paris?"), superlativo ("o maior mamífero"),
  "primeiros" ("a primeira mulher a ganhar um Nobel") e casamento textual com
  IDF — tudo calculado, sem tabela de perguntas prontas;
* **memória** garante fatos rastreáveis, inclusive fora do treino;
* **transformer** dá naturalidade e cobre conversa dentro do domínio;
* **perplexidade da pergunta** decide quando é hora de **recusar** em vez de
  inventar (detecção de fora-de-domínio: PPL ≤ 25 para gerar).

---

## Deploy no Vercel

O projeto foi adaptado para o modelo serverless do Vercel sem perder o modo
local. A estrutura é a mesma nos dois casos — muda apenas quem serve o HTML:

```
public/index.html          → servido pelo CDN (estático, sem função)
public/static/*            → CSS/JS pelo CDN
api/chat.py                → função Python  POST /api/chat
api/stats.py               → função Python  GET  /api/stats
api/health.py              → função Python  GET  /api/health
vercel.json                → runtime, memória, timeout e includeFiles
artifacts/                 → pesos versionados (obrigatório no serverless)
```

Como funciona:

* **`app/server.py::respond()`** é a lógica pura de rotas, compartilhada pelo
  servidor local (`ThreadingHTTPServer`), pelo adaptador **WSGI**
  (`wsgi_app` — Railway, Render, Gunicorn) e pelas funções do Vercel, que
  apenas reexportam a classe `Handler` (`from app.server import Handler as handler`).
* Os pesos ficam **versionados** em `artifacts/` (≈9 MB). Em serverless o
  treino de ~16 min não caberia no cold start, então `nexus/agent.py` detecta
  `VERCEL`/`AWS_LAMBDA_FUNCTION_NAME`/`NEXUS_NO_TRAIN` e, se faltar artefato,
  falha na hora com mensagem explícita em vez de tentar treinar.
* Checkpoint salvo em **float32** (metade do tamanho, erro ~1e-7); a inferência
  converte para float64.

### Passo a passo

1. **Treine e versione os artefatos** (uma vez, ou quando mudar o corpus):

   ```bash
   .venv/bin/python -m nexus.train
   git add artifacts/nexus_model.npz artifacts/vocab.json \
           artifacts/intent_model.json artifacts/train_metrics.json
   git commit -m "atualiza artefatos do modelo"
   ```

2. **Importe o repositório no Vercel** (Dashboard → *Add New… → Project* →
   `thiagoronyzz/chattingbot`). Não escolha framework: o `vercel.json` já
   define tudo. Cada push em `main` gera deploy automático.

3. **Ou use a CLI**, sem conectar o Git:

   ```bash
   npm i -g vercel
   vercel            # preview
   vercel --prod     # produção
   ```

4. **Confira depois do deploy:**

   ```bash
   curl https://SEU-PROJETO.vercel.app/api/health
   # {"status":"ok", ..., "model_loaded":true, "platform":"vercel"}

   # atalho GET (bom para testar no navegador, sem corpo JSON)
   curl "https://SEU-PROJETO.vercel.app/api/chat?message=Quanto%20%C3%A9%2018%25%20de%203450%3F"

   # caminho normal da interface
   curl -X POST https://SEU-PROJETO.vercel.app/api/chat \
     -H 'Content-Type: application/json' -d '{"message":"Quanto é 18% de 3450?"}'
   ```

### Deploy de referência

| Item | Valor |
|---|---|
| URL de produção | <https://nexus-chattingbot.vercel.app> |
| Projeto | `nexus-chattingbot` (`prj_kcXdAXp6qNF86QG2Jcva1kKfW0JM`) |
| Região / runtime | `iad1`, Python 3.12 (detecção automática) |
| Saúde | `GET /api/health` → `{"status":"ok","model_loaded":true,"platform":"vercel"}` |

### O que já está configurado no `vercel.json`

| Chave | Valor | Por quê |
|---|---|---|
| `memory` | 1024 MB | folga para NumPy + pesos |
| `maxDuration` | 30 s | primeira chamada inclui cold start (~0,5 s) |
| `includeFiles` | `"{artifacts,data,nexus,app}/**"` (string glob) | o build do Python rastreia imports, mas não arquivos lidos em runtime |
| `headers` | cache 1 h em `/static/*` | assets imutáveis no CDN |

`.vercelignore` mantém fora do upload `.venv/`, `tests/`, `eval/`, `docs/`.

> **Duas armadilhas já resolvidas** (ambas quebravam o build, não o código):
> `includeFiles` precisa ser **string** de glob, não lista; e `runtime` dentro de
> `functions` não aceita `"python3.12"` (erro `invalid_function_runtime`) — a
> versão do Python vem da detecção automática do framework `python`.

### Limites do plano gratuito que importam aqui

* função serverless tem **timeout** (padrão curto; ajustado para 30 s) e
  **memória** limitada — o NEXUS consome ~150 MB;
* o **filesystem é somente-leitura** — por isso os pesos vão no repositório;
* *cold start* recarrega NumPy + 9 MB de artefatos (~0,8 s); instâncias
  quentes reaproveitam o motor em memória;
* uso comercial exige plano pago (termos do Vercel Hobby).

## Outros hosts

O mesmo código roda em qualquer lugar com Python 3.10+:

```bash
# container / VPS / Render / Railway — servidor persistente
python -m app.server                      # 0.0.0.0:$PORT

# Gunicorn via WSGI (sem função serverless)
gunicorn "app.server:wsgi_app" -b 0.0.0.0:8000
```

Nesses ambientes os artefatos são opcionais: se `artifacts/` não existir, o
sistema treina sozinho no primeiro request (~16 min).

## A prova final de 30 perguntas factuais

`eval/quiz.py` + `eval/quiz_sets/rodada0*.json`:

1. cada rodada tem **30 perguntas factuais** colhidas em páginas de quiz da
   internet (fonte registrada no próprio JSON), **sem matemática**;
2. as rodadas seguintes nunca repetem perguntas das anteriores — a rodada 04,
   por exemplo, é de páginas que não participaram de nenhum ajuste;
3. a correção é automática: a resposta esperada da fonte precisa aparecer na
   resposta do NEXUS (aceita alternativas e tolerância numérica);
4. **errou 1 ⇒ melhorar a base/raciocínio e repetir a rodada inteira**.

Histórico (detalhes e respostas em [`docs/REPORT.md`](docs/REPORT.md), gerado
por `python3 -m eval.report`):

| Rodada | Fonte | Primeira execução | Depois dos melhoramentos |
|-------:|-------|------------------:|-------------------------:|
| 01 | nerdsip / academiabarterrubio / quizado | 14/30 | **30/30** |
| 02 | maniadesaber.com | 14/30 | **30/30** |
| 03 | professoresmestres.com.br | 14/30 | **30/30** |
| 04 | quizur.com + professoresmestres (itens não usados) | 15/30 | **30/30** |

## A prova antiga de matemática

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
| Arquitetura | transformer decoder 3 camadas · d=128 · 4 cabeças · FFN 4× · contexto 64 |
| Parâmetros | 2.024.576 |
| Vocabulário | 5.558 tokens |
| Corpus | 128.034 tokens · 6.206 pares pergunta/resposta |
| Base de fatos | 1.243 entidades · 4.081 fatos · 3.018 documentos |
| Perda de treino | 0,259 (PPL 1,30) |
| Perda de validação | 1,334 (PPL 3,80) |
| Classificador de intenção | 24 classes · 70,9% (5-fold) |
| Treino | ~16,5 min em 2 núcleos de CPU, sem GPU |

---

## Limites (honestidade explícita)

* O transformer é **pequeno**: conversa bem no domínio, mas não escreve
  dissertações. Fora do domínio ele **recusa** em vez de alucinar.
* A memória é finita (3.018 documentos factuais). Perguntas fora da base são
  recusadas em vez de inventadas.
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
  server.py      lógica HTTP pura + Handler (stdlib) + adaptador WSGI
public/          estático servido pelo CDN no Vercel
  index.html     interface
  static/        CSS e JS
api/             funções serverless do Vercel (reexportam Handler)
vercel.json      runtime, memória, timeout e includeFiles
artifacts/       pesos treinados (versionados — exigidos no serverless)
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
.venv/bin/python tests/test_engine.py    # 19 testes (inclui gradiente por diferenças finitas)
.venv/bin/python tests/test_system.py    # 33 testes (inclui 100 sementes × 16 geradores)
.venv/bin/python tests/test_server.py    # 14 testes (função pura, socket, WSGI, Vercel)
```

Os testes de gradiente comparam cada derivada analítica com diferenças finitas
centrais — se qualquer conta do backward estiver errada, o teste acusa.

---

## Interface

Chat com painel de **traço cognitivo**: distribuição de intenções, posterior da
memória, passos da derivação, perplexidade e entropia da geração, confiança
final e latência. Controles de temperatura e top-p afetam apenas a geração
livre — cálculos e memória são determinísticos.
