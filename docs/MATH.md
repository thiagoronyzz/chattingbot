# A matemática do NEXUS

Todo cálculo deste documento é executado em NumPy, no seu computador, sem
serviço externo. As derivadas foram escritas à mão e verificadas por
diferenças finitas em `tests/test_engine.py`.

---

## 1. Tokenização e entropia da linguagem

O texto é normalizado (NFC, minúsculas), cortado por uma expressão regular que
separa palavras, números e pontuação, e mapeado para ids de um vocabulário
fechado de $V$ símbolos. Tokens especiais: `<pad>`, `<unk>`, `<bos>`, `<eos>`,
`<user>`, `<bot>`.

Para uma sequência $x_{1:T}$ e o modelo $p_\theta$, a perda é a entropia
cruzada média (em nats):

$$
\mathcal{L}(\theta) = -\frac{1}{N}\sum_{t=1}^{N} \log p_\theta\!\left(x_{t+1}\mid x_{\le t}\right)
$$

e a perplexidade é

$$
\mathrm{PPL} = \exp(\mathcal{L}).
$$

PPL é "quantas escolhas igualmente prováveis o modelo está considerando por
token". O NEXUS treina até $\mathcal{L}\approx0{,}17$ (PPL≈1,2) no corpus e
$\mathcal{L}\approx1{,}3$ (PPL≈3,7) na validação.

---

## 2. Softmax e log-softmax

$$
\mathrm{softmax}(z)_i = \frac{e^{z_i - m}}{\sum_j e^{z_j - m}}, \qquad m=\max_j z_j
$$

A subtração de $m$ é estabilidade numérica: o resultado é idêntico
matematicamente e evita *overflow*.

Log-softmax usado na perda:

$$
\log\mathrm{softmax}(z)_i = z_i - m - \log\sum_j e^{z_j - m}.
$$

Jacobiano do softmax, necessário no backward:

$$
\frac{\partial p_i}{\partial z_j} = p_i(\delta_{ij} - p_j)
\quad\Longrightarrow\quad
\frac{\partial \mathcal{L}}{\partial z} = p \odot \left(\frac{\partial \mathcal{L}}{\partial p} - \langle \frac{\partial \mathcal{L}}{\partial p}, p\rangle\right)
$$

Para a entropia cruzada com alvo *one-hot* $y$, isso colapsa em
$\partial\mathcal{L}/\partial z = p - y$ — exatamente o que `model.loss_and_grads` usa.

---

## 3. LayerNorm

Com média e variância por posição:

$$
\mu = \frac1d\sum_i x_i,\qquad
\sigma^2 = \frac1d\sum_i (x_i-\mu)^2,\qquad
\hat{x}_i = \frac{x_i-\mu}{\sqrt{\sigma^2+\epsilon}},\qquad
y_i = \gamma_i \hat{x}_i + \beta_i .
$$

Backward (com $\hat{x}$ guardado no cache):

$$
\frac{\partial \mathcal{L}}{\partial \gamma_i} = \sum_n \frac{\partial \mathcal{L}}{\partial y_{n,i}}\,\hat{x}_{n,i},
\qquad
\frac{\partial \mathcal{L}}{\partial \beta_i} = \sum_n \frac{\partial \mathcal{L}}{\partial y_{n,i}},
$$

$$
\frac{\partial \mathcal{L}}{\partial x_i} =
\frac{1}{\sigma\sqrt{\cdot}}\cdot\frac{1}{d}\left(
d\,\frac{\partial \mathcal{L}}{\partial \hat{x}_i}
- \sum_j \frac{\partial \mathcal{L}}{\partial \hat{x}_j}
- \hat{x}_i \sum_j \frac{\partial \mathcal{L}}{\partial \hat{x}_j}\hat{x}_j
\right),
\qquad
\frac{\partial \mathcal{L}}{\partial \hat{x}_i} = \frac{\partial \mathcal{L}}{\partial y_i}\gamma_i .
$$

---

## 4. Atenção multi-cabeça causal

Para cada cabeça $h$ com dimensão $d_h = d/H$:

$$
Q = XW_q,\quad K = XW_k,\quad V = XW_v,
$$

$$
S = \frac{QK^\top}{\sqrt{d_h}} + M,\qquad
M_{ij} = \begin{cases}0 & j\le i\\ -\infty & j>i\end{cases}
$$

$$
A = \mathrm{softmax}(S), \qquad
\mathrm{head} = AV, \qquad
\mathrm{MHA}(X) = \mathrm{Concat}(\mathrm{head}_1,\dots,\mathrm{head}_H)W_o .
$$

O fator $1/\sqrt{d_h}$ mantém a variância dos scores em ≈1 (sem ele, o softmax
satura e o gradiente desaparece). A máscara $M$ garante causalidade: os logits
da posição $t$ não podem depender de $t'>t$ — há um teste dedicado
(`test_causality`).

Backward (com $A$, $Q$, $K$, $V$ em cache):

$$
\frac{\partial \mathcal{L}}{\partial V} = A^\top \frac{\partial \mathcal{L}}{\partial \mathrm{head}},
\qquad
\frac{\partial \mathcal{L}}{\partial A} = \frac{\partial \mathcal{L}}{\partial \mathrm{head}} V^\top,
$$

$$
\frac{\partial \mathcal{L}}{\partial S} = \frac{1}{\sqrt{d_h}}\,A \odot \left(\frac{\partial \mathcal{L}}{\partial A} - \left\langle \frac{\partial \mathcal{L}}{\partial A}, A\right\rangle_{\text{linha}}\right),
$$

$$
\frac{\partial \mathcal{L}}{\partial Q} = \frac{\partial \mathcal{L}}{\partial S}K,
\qquad
\frac{\partial \mathcal{L}}{\partial K} = \left(\frac{\partial \mathcal{L}}{\partial S}\right)^\top Q .
$$

---

## 5. Feed-forward com GELU

$$
\mathrm{FFN}(x) = \mathrm{GELU}(xW_1+b_1)W_2+b_2,
$$

$$
\mathrm{GELU}(x) \approx \tfrac12 x\left(1+\tanh\!\left(\sqrt{\tfrac{2}{\pi}}\,(x+0{,}044715x^3)\right)\right),
$$

$$
\frac{d\,\mathrm{GELU}}{dx} =
\tfrac12(1+t) + \tfrac12 x (1-t^2)\sqrt{\tfrac{2}{\pi}}\,(1+3\cdot0{,}044715\,x^2),
\quad t=\tanh(\cdot).
$$

---

## 6. Bloco residual

$$
h = x + \mathrm{MHA}(\mathrm{LN}_1(x)), \qquad
y = h + \mathrm{FFN}(\mathrm{LN}_2(h)).
$$

No backward, cada conexão residual soma o gradiente nos dois caminhos:

$$
\frac{\partial \mathcal{L}}{\partial x} =
\frac{\partial \mathcal{L}}{\partial y} + \mathrm{LN}_1'\!\left(\frac{\partial \mathcal{L}}{\partial \mathrm{MHA}}\right).
$$

---

## 7. Otimização

**AdamW** (Loshchilov & Hutter, 2019), com correção de viés e *weight decay*
desacoplado (aplicado só a matrizes):

$$
m_t = \beta_1 m_{t-1} + (1-\beta_1) g_t,\qquad
v_t = \beta_2 v_{t-1} + (1-\beta_2) g_t^2,
$$

$$
\hat m_t = \frac{m_t}{1-\beta_1^t},\qquad
\hat v_t = \frac{v_t}{1-\beta_2^t},\qquad
\theta_t = \theta_{t-1} - \eta_t\left(\lambda\theta_{t-1} + \frac{\hat m_t}{\sqrt{\hat v_t}+\epsilon}\right).
$$

**Agenda do learning rate** (warmup linear + decaimento cosseno):

$$
\eta_t = \begin{cases}
\eta_{\max}\dfrac{t+1}{T_w} & t < T_w\\[6pt]
\eta_{\min} + (\eta_{\max}-\eta_{\min})\cdot\dfrac12\left(1+\cos\left(\pi\dfrac{t-T_w}{T-T_w}\right)\right) & t \ge T_w
\end{cases}
$$

**Clipping global de norma**:

$$
\text{se } \|g\|_2 > c \quad\Rightarrow\quad g \leftarrow g\cdot\frac{c}{\|g\|_2}.
$$

---

## 8. Decodificação (inferência)

Sendo $z$ os logits do último passo:

- **temperatura**: $p \propto \exp(z/T)$ — $T<1$ afia, $T>1$ achata;
- **top-k**: mantém os $k$ maiores e renormaliza;
- **top-p (núcleo)**: menor conjunto $\mathcal{S}$ com $\sum_{i\in\mathcal{S}} p_i \ge p$, renormaliza;
- **penalidade de repetição**: $z_i \leftarrow z_i/\rho$ se $z_i>0$ (senão $z_i\rho$) para tokens já usados;
- **amostragem categórica**: $u\sim\mathcal{U}(0,1)$, escolhe o menor $i$ com $\mathrm{CDF}_i \ge u$;
- **beam search**: mantém as $b$ hipóteses de maior $\sum\log p$ normalizado por comprimento.

O traço exibido na interface reporta, por passo, entropia $H(p)=-\sum p\log p$,
log-probabilidade do token escolhido e perplexidade média
$\exp(-\frac1n\sum \log p)$.

---

## 9. Classificador de intenção (regressão softmax)

Vetor TF-IDF normalizado $x\in\mathbb{R}^F$ (unigramas, bigramas, 4-gramas de
caractere, indicadores). Modelo:

$$
z = W^\top x + b,\qquad p_k = \mathrm{softmax}(z)_k,
$$

$$
\mathcal{L} = -\frac1N\sum_i \log p_{y_i} + \frac{\lambda}{2}\|W\|_F^2,
\qquad
\nabla_W\mathcal{L} = \frac1N X^\top (P - Y) + \lambda W .
$$

Treinado com Adam, $\lambda=3\cdot10^{-4}$, 500 passos. Acurácia estimada por
validação cruzada 5-fold: **≈71%** top-1 em 24 classes (linha de base aleatória:
4%). A entropia $H(p)$ é exibida em cada resposta como medida de dúvida do
roteador.

---

## 10. Recuperação de memória

Para uma consulta $q$ com termos $\mathcal{T}(q)$ e documento $d$:

**BM25**:

$$
\mathrm{BM25}(q,d) = \sum_{t\in q} \mathrm{IDF}(t)\cdot
\frac{f_{t,d}\,(k_1+1)}{f_{t,d} + k_1\left(1-b+b\,\frac{|d|}{\mathrm{avgdl}}\right)},
\qquad
\mathrm{IDF}(t)=\log\!\left(1+\frac{N-\mathrm{df}_t+0{,}5}{\mathrm{df}_t+0{,}5}\right).
$$

**Cosseno TF-IDF**:

$$
\cos(q,d) = \frac{\sum_t \mathrm{tf}_{t,q}\,\mathrm{idf}_t^2\,\mathrm{tf}_{t,d}}{\|q\|_{\mathrm{idf}}\,\|d\|_{\mathrm{idf}}}.
$$

**Coberturas**: fração dos termos da consulta presentes no documento
($\mathrm{cov}$) e na *pergunta* do documento ($\mathrm{qcov}$ — evita que um
texto longo roube a consulta só por repetir uma palavra).

**Posterior** (é a "atenção" do sistema sobre a memória):

$$
P(d\mid q) = \mathrm{softmax}_d\!\big(1{,}0\,\mathrm{BM25} + 2{,}0\cos + 1{,}4\,\mathrm{cov} + 2{,}5\,\mathrm{qcov}\big).
$$

---

## 11. Confiança e recusa calibrada

A rota escolhida define a confiança reportada:

| Rota | Confiança |
|------|-----------|
| raciocínio simbólico verificado | $0{,}93$–$0{,}98 \times$ (1 se verificado, 0,75 se não) |
| recuperação de memória | $0{,}55 + 0{,}4\,P(d_{\text{top}}\mid q)$ |
| diálogo social | $\min(0,95,\; p_{\text{intenção}}+0{,}3)$ |
| geração do transformer | $0{,}35 + 0{,}35\,e^{-\mathrm{PPL}_q/40}$ |
| recusa | $0{,}15$ |

O transformer só pode responder livremente se a **perplexidade da própria
pergunta** sob o modelo for $\le 25$ nats-tokens; acima disso o sistema recusa
em vez de alucinar. Essa é uma forma barata e honesta de *detecção de
fora-de-domínio*.

---

## 12. Verificação dupla dos cálculos

Cada solver simbólico produz um valor por um caminho principal e o confere por
um segundo caminho independente dentro do próprio motor:

| Domínio | Caminho 1 | Caminho 2 |
|---------|-----------|-----------|
| aritmética | `Fraction` exata | ponto flutuante |
| porcentagem | $b(1-p/100)$ | $b - bp/100$ |
| datas | `datetime` | contagem de dias |
| MDC/MMC | Euclides | divisibilidade do resultado |
| fatorial/fibonacci | iteração | verificação de propriedade |
| juros | $C(1+i)^n$ | $M/(1+i)^n = C$ |
| geometria | $\sqrt{a^2+b^2}$ | $h^2-a^2-b^2 \approx 0$ |

E a avaliação final (`eval/`) refaz tudo com um **oráculo totalmente
independente** (`eval/reference.py`): parser recursivo próprio, aritmética
civil de dias própria, `Decimal` para dinheiro. Nenhum código é compartilhado
com o motor avaliado.
