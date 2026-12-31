# Relatório da prova final — NEXUS

Gerado automaticamente em 31/12/2026 21:56:18.

## Regra aplicada

1. O sistema é treinado do zero (transformer + classificador + memória).
2. São sorteadas 10 perguntas de **10 características distintas**, com parâmetros aleatórios vindos do gerador de entropia do sistema operacional.
3. Cada pergunta é verificada contra o corpus: nenhuma apareceu no treinamento.
4. Cada resposta é comparada com um **oráculo independente** (`eval/reference.py`).
5. Erro em 1 pergunta ⇒ reconstrução total (novo treino, nova semente) e novo conjunto de perguntas.

## Histórico de rodadas

| Rodada | Semente treino | Semente avaliação | Acertos | Resultado |
|-------:|---------------:|------------------:|--------:|-----------|
| 1 | `753232373` | `1404167747` | 10/10 | APROVADO |

## Rodada aprovada: 1

Tempo de avaliação: 98.1 s · acertos: 10/10

| # | Característica | Pergunta | Esperado | Resposta final | Rota | ✔ |
|---|----------------|----------|----------|----------------|------|---|
| Q01 | aritmética com parênteses e precedência | Calcule o valor exato de (289 + 54) * 5 - 289. | 1426.0 | 1.426 | raciocínio simbólico | ✅ |
| Q02 | proporcionalidade (regra de três simples) | Se 3 máquinas produzem 9 peças em uma hora, quantas peças 4 máquinas produzem no mesmo tempo? | 12.0 | 12 | raciocínio simbólico | ✅ |
| Q03 | manipulação de cadeia de caracteres (contagem) | Quantas vogais existem na palavra eletricidade? | 6 | 6 | raciocínio simbólico | ✅ |
| Q04 | estatística descritiva (mediana) | Qual é a mediana do conjunto 13, 21, 60, 9, 39? | 21.0 | 21 | raciocínio simbólico | ✅ |
| Q05 | aritmética de calendário (dia da semana) | Em que dia da semana cai a data 27/12/2028? | quarta-feira | quarta-feira | raciocínio simbólico | ✅ |
| Q06 | recuperação de fato fora do corpus de treino | Qual é o planeta mais quente do Sistema Solar? | Vênus | Vênus é o planeta mais quente, com cerca de 464 °C por causa do efeito estufa descontrolado. | recuperação de memória | ✅ |
| Q07 | problema de múltiplas etapas (compra e troco) | Comprei 3 cadernos a R$ 24,3 cada e 2 canetas a R$ 4,7 cada. Paguei com uma nota de R$ 100. Quanto recebi de troco? | 17.7 | 17,7 | raciocínio simbólico | ✅ |
| Q08 | conversão de unidades — tempo (horas → minutos) | Quantos minutos existem em 132 horas? | 7920 | 7.920 minutos | raciocínio simbólico | ✅ |
| Q09 | matemática financeira (juros compostos) | Qual é o montante de um capital de R$ 2.500 aplicado a 1% ao mês por 24 meses, com juros compostos? | 3174.34 | 3.174,3366 | raciocínio simbólico | ✅ |
| Q10 | conversão de base numérica (decimal → binário) | Como se escreve o número 3939 em binário? | 111101100011 | 111101100011 | raciocínio simbólico | ✅ |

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
- Perda de treino: **0.1609** (perplexidade 1.17)
- Perda de validação: **1.7332** (perplexidade 5.66)
- Acurácia do classificador de intenção (5-fold): **70.9%**
- Tempo de treino: **88.23 s**

### Exemplo de geração do transformer

```
explico quem eu sou e como fui construído. diga o que precisa: uma conta de, uma conversão, uma data, uma estatística ou um fato que eu deva consultar. resposta. resposta qual é
```

---

_Este relatório é gerado por `python -m eval.gauntlet`; as respostas não foram editadas à mão._