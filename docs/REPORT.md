# Relatório da prova final — NEXUS

Gerado automaticamente em 31/12/2026 21:18:33.

## Regra aplicada

1. O sistema é treinado do zero (transformer + classificador + memória).
2. São sorteadas 10 perguntas de **10 características distintas**, com parâmetros aleatórios vindos do gerador de entropia do sistema operacional.
3. Cada pergunta é verificada contra o corpus: nenhuma apareceu no treinamento.
4. Cada resposta é comparada com um **oráculo independente** (`eval/reference.py`).
5. Erro em 1 pergunta ⇒ reconstrução total (novo treino, nova semente) e novo conjunto de perguntas.

## Histórico de rodadas

| Rodada | Semente treino | Semente avaliação | Acertos | Resultado |
|-------:|---------------:|------------------:|--------:|-----------|
| 1 | `1224290908` | `1237978984` | 10/10 | APROVADO |

## Rodada aprovada: 1

Tempo de avaliação: 94.0 s · acertos: 10/10

| # | Característica | Pergunta | Esperado | Resposta final | Rota | ✔ |
|---|----------------|----------|----------|----------------|------|---|
| Q01 | probabilidade discreta (dois dados) | Qual é a probabilidade de sair soma 6 no lançamento de dois dados? | 0.1388888888888889 | 0,1389 | raciocínio simbólico | ✅ |
| Q02 | recuperação de fato fora do corpus de treino | Qual é o planeta mais quente do Sistema Solar? | Vênus | Vênus é o planeta mais quente, com cerca de 464 °C por causa do efeito estufa descontrolado. | recuperação de memória | ✅ |
| Q03 | conversão de base numérica (decimal → hexadecimal) | Como se escreve o número 178 em hexadecimal? | b2 | b2 | raciocínio simbólico | ✅ |
| Q04 | problema de múltiplas etapas (compra e troco) | Comprei 2 cadernos a R$ 19,7 cada e 5 canetas a R$ 16,8 cada. Paguei com uma nota de R$ 200. Quanto recebi de troco? | 76.6 | 76,6 | raciocínio simbólico | ✅ |
| Q05 | aritmética de calendário (dia da semana) | Em que dia da semana cai a data 20/04/2032? | terça-feira | terça-feira | raciocínio simbólico | ✅ |
| Q06 | conversão de unidades — temperatura (°C → °F) | Converta 18 graus Celsius em Fahrenheit. | 64.4 | 64,4 °F | raciocínio simbólico | ✅ |
| Q07 | matemática financeira (juros compostos) | Qual é o montante de um capital de R$ 5.500 aplicado a 1,5% ao mês por 24 meses, com juros compostos? | 7862.27 | 7.862,2655 | raciocínio simbólico | ✅ |
| Q08 | estatística descritiva (média) | Qual é a média do conjunto 4, 73, 40, 50, 50? | 43.4 | 43,4 | raciocínio simbólico | ✅ |
| Q09 | reconhecimento de padrão em sequência (progressão aritmética) | Qual é o próximo termo da sequência 15, 18, 21, 24, 27? | 30 | 30 | raciocínio simbólico | ✅ |
| Q10 | geometria plana (teorema de Pitágoras) | Qual é a hipotenusa de um triângulo retângulo com catetos 7 e 24? | 25.0 | 25 | raciocínio simbólico | ✅ |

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
- Perda de treino: **0.1569** (perplexidade 1.17)
- Perda de validação: **1.8389** (perplexidade 6.29)
- Acurácia do classificador de intenção (5-fold): **70.9%**
- Tempo de treino: **85.4 s**

### Exemplo de geração do transformer

```
explico quem eu sou e como fui construído. resposta: 30 com uma solução exata e confere o resultado por um segundo caminho; (3) o índice bm 25 / tf - idf busca fatos na
```

---

_Este relatório é gerado por `python -m eval.gauntlet`; as respostas não foram editadas à mão._