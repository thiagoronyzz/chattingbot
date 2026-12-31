# Relatório da prova final — NEXUS

Gerado automaticamente em 31/12/2026 21:49:23.

## Regra aplicada

1. O sistema é treinado do zero (transformer + classificador + memória).
2. São sorteadas 10 perguntas de **10 características distintas**, com parâmetros aleatórios vindos do gerador de entropia do sistema operacional.
3. Cada pergunta é verificada contra o corpus: nenhuma apareceu no treinamento.
4. Cada resposta é comparada com um **oráculo independente** (`eval/reference.py`).
5. Erro em 1 pergunta ⇒ reconstrução total (novo treino, nova semente) e novo conjunto de perguntas.

## Histórico de rodadas

| Rodada | Semente treino | Semente avaliação | Acertos | Resultado |
|-------:|---------------:|------------------:|--------:|-----------|
| 1 | `2087137580` | `1494753209` | 10/10 | APROVADO |

## Rodada aprovada: 1

Tempo de avaliação: 94.5 s · acertos: 10/10

| # | Característica | Pergunta | Esperado | Resposta final | Rota | ✔ |
|---|----------------|----------|----------|----------------|------|---|
| Q01 | proporcionalidade (regra de três simples) | Se 9 máquinas produzem 63 peças em uma hora, quantas peças 8 máquinas produzem no mesmo tempo? | 56.0 | 56 | raciocínio simbólico | ✅ |
| Q02 | recuperação de fato fora do corpus de treino | Qual é a capital da Islândia? | Reykjavík | A capital da Islândia é Reykjavík, a cidade mais ao norte do mundo entre as capitais de países soberanos. | recuperação de memória | ✅ |
| Q03 | geometria plana (área do círculo) | Qual é a área de um círculo de raio 6? | 113.09733552923255 | 113,0973 | raciocínio simbólico | ✅ |
| Q04 | estatística descritiva (mediana) | Qual é a mediana do conjunto 46, 30, 51, 3, 7, 37, 55? | 37.0 | 37 | raciocínio simbólico | ✅ |
| Q05 | reconhecimento de padrão em sequência (progressão aritmética) | Qual é o próximo termo da sequência 7, 13, 19, 25, 31? | 37 | 37 | raciocínio simbólico | ✅ |
| Q06 | conversão de base numérica (decimal → hexadecimal) | Como se escreve o número 695 em hexadecimal? | 2b7 | 2b7 | raciocínio simbólico | ✅ |
| Q07 | conversão de unidades — comprimento (metros → centímetros) | Converta 18 metros em centímetros. | 1800 | 1.800 centimetros | raciocínio simbólico | ✅ |
| Q08 | porcentagem aplicada a desconto comercial | Uma loja oferece 27,5% de desconto em um produto de R$ 3.510. Qual é o preço final? | 2544.75 | 2.544,75 | raciocínio simbólico | ✅ |
| Q09 | aritmética com parênteses e precedência | Calcule o valor exato de (159 + 71) * 12 - 159. | 2601.0 | 2.601 | raciocínio simbólico | ✅ |
| Q10 | teoria dos números (fatorial) | Quanto vale o fatorial de 10? | 3628800 | 3.628.800 | raciocínio simbólico | ✅ |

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
- Perda de treino: **0.1509** (perplexidade 1.16)
- Perda de validação: **1.9974** (perplexidade 7.37)
- Acurácia do classificador de intenção (5-fold): **70.9%**
- Tempo de treino: **85.96 s**

### Exemplo de geração do transformer

```
eu sou e como fui construído. posso calcular? a qualquer coisa. manda a pergunta.458 (1899) a pergunta. manda o pergunta. manda a pergunta. exemplos: dois horas de
```

---

_Este relatório é gerado por `python -m eval.gauntlet`; as respostas não foram editadas à mão._