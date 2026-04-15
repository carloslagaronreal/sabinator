# Sabinator

Este proyecto nace de una pregunta simple inspirada en el trabajo de Andrej Karpathy con Shakespeare en su vídeo [Let's build GPT from scratch](https://www.youtube.com/watch?v=kCc8FmEb1nY):  ¿puede un corpus de obras literarias servir para entrenar un GPT char-level?, ¿qué pasa cuando el corpus es la discografía completa de un cantautor? ¿es suficiente material para capturar un estilo tan personal y reconocible como el de Sabina?

Karpathy usa el corpus de Shakespeare (~1.1M caracteres) para demostrar cómo un transformer pequeño entrenado desde cero puede generar texto con una estructura y un vocabulario reconocible. 

Sabina tiene una discografía extensa, pero su obra completa en texto apenas alcanza los **319.307 caracteres**, menos de un tercio del corpus de Shakespeare. 

---

## Dataset

Las letras fueron recopiladas mediante un scraper propio sobre [letras.com](https://www.letras.com/joaquin-sabina/), extrayendo el texto limpio de cada canción y concatenándolo en un único fichero `sabina.txt` con separadores `<|song|>` entre canciones.

**Estadísticas del corpus:**
- Total de canciones: ~300
- Total de caracteres: 319.307
- Vocabulario char-level: 90 caracteres únicos (incluyendo `ñ`, `ç`, `á`, `é`, `í`, `ó`, `ú`, `ü`, `¡`, `¿`, `…`)
- Vocabulario BPE (GPT-2): 50.257 tokens
- Split: 90% entrenamiento / 10% validación

---

## Experimentos

Se realizaron tres experimentos con enfoques progresivamente más sofisticados, usando [nanoGPT](https://github.com/karpathy/nanoGPT) como base.

### Experimento 1 — Char-level GPT

Tokenización a nivel de carácter, con un modelo pequeño y entrenándolo desde cero.

**Configuración:**
```python
n_layer = 4
n_head = 4
n_embd = 128
block_size = 256
max_iters = 10000
dropout = 0.2
# Parámetros totales: 0.80M
```

**Resultados:**
- Val loss final: **1.633** (step 8250, mejor checkpoint)
- El entrenamiento fue estable con un gap entre train y val controlado (~0.33)
- El modelo aprendió estructura de verso, vocabulario y uso de metáforas, sin embargo la mayoría del texto carecía de sentido e introducía palabras inventadas como se verá a continuación.

**Muestra generada:**
```
Nadie nos los lunes de la piel
Pero en el suelo que me evitan la nube diez
Cuando mi instino te la tres cuerdo
<|song|>
Llámabas de la Luna cama
El otro la raya mi que estás cuarenta
Por qué seguir cuando los besos de abrillas
Cuando las noches bailas de las
```

**Observaciones:** el modelo genera palabras inventadas ("instino", "abrillas") pero mantiene ritmo, estructura de estrofa y vocabulario temático reconocible. 

---

### Experimento 2 — Char-level GPT (modelo grande)

Se decidió probar si aumentar la capacidad del modelo, se vería reflejado en la calidad de los resultados, por lo que se definió una configuración más potente.

**Configuración:**
```python
n_layer = 6
n_head = 8
n_embd = 256
block_size = 512
max_iters = 10000
dropout = 0.2
# Parámetros totales: 4.74M
```

**Resultados:**
- Mejor val loss: **1.708** (step 1250)
- El gap entre train y val llegó a 1.50 en el step 3000, claro signo de overfitting, ya que el modelo está prediciendo muy bien los datos de entrenamiento y falla cada vez más en los de validación.

**Muestra generada:**
```
Tenemos pides, tengo otros muertos
Tenemos colgados, por la morena
Llueve sobre mojado en el cementerio
La ciudad donde vivo es un mas
```

**Observaciones:** el modelo memoriza fragmentos reales del corpus en lugar de generalizar el estilo. Por ejemplo, los dos primeros versos de esta estrofa generada provienen de la canción "Más de cien mentiras". "Llueve sobre mojado en el cementerio" es prácticamente una frase real de Sabina recombinada, aunque si que es cierto que podría colar como "cameo" de una frase célebre. Lo que vemos en este caso es que con 319k caracteres, un modelo de 4.74M parámetros tiene demasiada capacidad y simplemente memoriza en lugar de aprender.

**Conclusión:** más parámetros no implica mejor resultado cuando el corpus es pequeño. El ratio datos/parámetros es crítico.

---

### Experimento 3 — BPE tokenization desde cero

Se exploró si usar tokenización BPE (la misma que GPT-2) en lugar de char-level mejoraba los resultados.

**Configuración:**
```python
# Tokenizador: tiktoken GPT-2
# vocab_size: 50.257
n_layer = 4
n_head = 4
n_embd = 128
block_size = 256
# Parámetros totales: 7.23M
```

**Estadísticas del corpus tokenizado:**
- Train: 113.982 tokens (vs 287.376 en char-level)
- Val: 12.554 tokens

**Resultados:**
- Gap entre train y val de 0.98 en apenas 500 steps
- Overfitting prácticamente inmediato.

**Observaciones:** con BPE, el vocabulario es de 50.257 tokens, lo que obliga al modelo a tener una capa de embedding enorme (~6.4M parámetros solo en embeddings). Para 113k tokens de entrenamiento, el modelo tiene capacidad para memorizar el corpus entero varias veces. 

---

## Conclusiones

Los tres experimentos apuntan al mismo problema fundamental: **319.307 caracteres no es suficiente corpus para entrenar un modelo de lenguaje desde cero** que capture el estilo de un artista con resultados cualitativamente convincentes.

Se intentó añadir como dato toda una recopilación de poemas que este mismo autor escribió. Sin embargo, el tono de estos, a ojos del modelo, era muy diferente a las canciones y perjudicaba al entrenamiento.

Los números concretos:

| Experimento | Parámetros | Val Loss | Overfitting |
|---|---|---|---|
| Char-level pequeño | 0.80M | 1.633 | Controlado |
| Char-level grande | 4.74M | 1.708 | Severo |
| BPE desde cero | 7.23M | — | Inmediato |

Ya Karpathy en su vídeo habla de que el corpus de Shakespeare (~1.1M caracteres) es considerado pequeño en el contexto de LLMs. La discografía completa de Sabina representa menos de un tercio de ese corpus, lo que hace que el problema sea aún más difícil para modelos entrenados desde cero.

El mejor resultado (char-level pequeño, val loss 1.633) genera texto con estructura de verso  y vocabulario temático, pero con palabras inventadas y pérdida de coherencia. Es un resultado razonable dado el tamaño del corpus, pero insuficiente para capturar el estilo de un cantante de forma convincente.

---

## Trabajo futuro

El siguiente paso lógico para mejorar los resultados es el **fine-tuning de un modelo preentrenado**, como [PlanTL-GOB-ES/gpt2-base-bne](https://huggingface.co/PlanTL-GOB-ES/gpt2-base-bne). A diferencia de entrenar desde cero, el fine-tuning parte de un modelo que ya conoce la gramática, el vocabulario y la semántica del español. Tan sólo necesitaría aprender el estilo de Sabina sobre esa base. 

Este experimento está pendiente y será la siguiente fase del proyecto.

---

## Estructura del repositorio

```
sabinator/
├── sabina_scraper.py        # Scraper de letras.com
├── sabina.txt               # Corpus completo (letras de Sabina)
├── nanoGPT/
│   ├── data/
│   │   ├── sabina/          # Dataset char-level
│   │   │   ├── input.txt
│   │   │   ├── prepare.py
│   │   │   ├── train.bin
│   │   │   └── val.bin
│   │   └── sabina_bpe/      # Dataset BPE
│   │       ├── input.txt
│   │       ├── prepare.py
│   │       ├── train.bin
│   │       └── val.bin
│   └── config/
│       ├── train_sabina.py          # Config char-level
│       └── train_sabina_bpe.py      # Config BPE
└── results/
    ├── char_small_sample.txt   # Generación experimento 1
    ├── char_large_sample.txt   # Generación experimento 2
    └── bpe_sample.txt          # Generación experimento 3
```

---

## Referencias

- [nanoGPT](https://github.com/karpathy/nanoGPT) — Andrej Karpathy
- [Let's build GPT from scratch](https://www.youtube.com/watch?v=kCc8FmEb1nY) — Andrej Karpathy
- [letras.com](https://www.letras.com/joaquin-sabina/) — Fuente del corpus
