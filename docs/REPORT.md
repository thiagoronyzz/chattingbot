# Relatório da prova final — NEXUS

Gerado automaticamente em 31/12/2026 21:27:59.

## Regra aplicada

1. O sistema é treinado do zero (transformer + classificador + memória).
2. São sorteadas 10 perguntas de **10 características distintas**, com parâmetros aleatórios vindos do gerador de entropia do sistema operacional.
3. Cada pergunta é verificada contra o corpus: nenhuma apareceu no treinamento.
4. Cada resposta é comparada com um **oráculo independente** (`eval/reference.py`).
5. Erro em 1 pergunta ⇒ reconstrução total (novo treino, nova semente) e novo conjunto de perguntas.

## Histórico de rodadas

| Rodada | Semente treino | Semente avaliação | Acertos | Resultado |
|-------:|---------------:|------------------:|--------:|-----------|
| 1 | `941352486` | `1685157622` | 10/10 | APROVADO |

## Rodada aprovada: 1

Tempo de avaliação: 94.3 s · acertos: 10/10

| # | Característica | Pergunta | Esperado | Resposta final | Rota | ✔ |
|---|----------------|----------|----------|----------------|------|---|
| Q01 | problema de múltiplas etapas (compra e troco) | Comprei 3 cadernos a R$ 21,7 cada e 2 canetas a R$ 6,8 cada. Paguei com uma nota de R$ 100. Quanto recebi de troco? | 21.3 | 21,3 | raciocínio simbólico | ✅ |
| Q02 | recuperação de fato fora do corpus de treino | Qual é a capital da Mongólia? | Ulan Bator | A capital da Mongólia é Ulan Bator (Ulaanbaatar). | recuperação de memória | ✅ |
| Q03 | proporcionalidade (regra de três simples) | Se 5 máquinas produzem 40 peças em uma hora, quantas peças 11 máquinas produzem no mesmo tempo? | 88.0 | 88 | raciocínio simbólico | ✅ |
| Q04 | manipulação de cadeia de caracteres (reversão) | Inverta a ordem das letras da palavra abacaxi. | ixacaba | ixacaba | raciocínio simbólico | ✅ |
| Q05 | porcentagem aplicada a desconto comercial | Uma loja oferece 15% de desconto em um produto de R$ 3.110. Qual é o preço final? | 2643.5 | 2.643,5 | raciocínio simbólico | ✅ |
| Q06 | teoria dos números (fatorial) | Quanto vale o fatorial de 6? | 720 | 720 | raciocínio simbólico | ✅ |
| Q07 | aritmética com parênteses e precedência | Calcule o valor exato de (47 + 58) * 10 - 47. | 1003.0 | 1.003 | raciocínio simbólico | ✅ |
| Q08 | estatística descritiva (mediana) | Qual é a mediana do conjunto 47, 74, 30, 25, 76, 15? | 38.5 | 38,5 | raciocínio simbólico | ✅ |
| Q09 | matemática financeira (juros compostos) | Qual é o montante de um capital de R$ 6.000 aplicado a 0,6% ao mês por 9 meses, com juros compostos? | 6331.89 | 6.331,8858 | raciocínio simbólico | ✅ |
| Q10 | conversão de unidades — comprimento (metros → centímetros) | Converta 18 metros em centímetros. | 1800 | 1.800 centimetros | raciocínio simbólico | ✅ |

## Verificação anti-vazamento (pergunta ∉ treino)

- **Q01**: pergunta no corpus = `False`, trecho de 8 palavras no corpus = `False`
- **Q02**: pergunta no corpus = `False`, trecho de 8 palavras no corpus = `False`
- **Q03**: pergunta no corpus = `False`, trecho de 8 palavras no corpus = `False`
- **Q04**: pergunta no corpus = `False`, trecho de 8 palavras no corpus = `False`
- **Q05**: pergunta no corpus = `False`, trecho de 8 palavras no corpus = `False`
- **Q06**: pergunta no corpus = `False`, trecho de 8 palavras no corpus = `False`
- **Q07**: pergunta no corpus = `False`, trecho de 8 palavras no corpus = `False`
- **Q08**: pergunta no corpus = `False`, trecho de 8 palavras no corpus = `False`
- **Q09**: pergunta no corpus = `False`, trecho de 8 palavras no corpus = `False`
- **Q10**: pergunta no corpus = `False`, trecho de 8 palavras no corpus = `False`

## Ficha técnica do modelo treinado

- Parâmetros: **469,248**
- Vocabulário: **1250** tokens
- Corpus: **13,839** tokens em 508 pares pergunta/resposta
- Perda de treino: **0.1576** (perplexidade 1.17)
- Perda de validação: **1.6759** (perplexidade 5.34)
- Acurácia do classificador de intenção (5-fold): **70.9%**
- Tempo de treino: **84.37 s**

### Exemplo de geração do transformer

```
explico quem eu sou e como fui construído. posso calcular são um círculo de um sistema de um campo? cada time de futebol entra em campo com 11 jogadores, incluindo o goleiro. resposta:
```

---

_Este relatório é gerado por `python -m eval.gauntlet`; as respostas não foram editadas à mão._