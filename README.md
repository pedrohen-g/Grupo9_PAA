# Quanto cabe na rota Anápolis–Cuiabá?

**Grupo 9 · MidWest Logistics · Projeto e Análise de Algoritmos**  
Pedro Henrique Gomes Silva, Felipe Augusto, Carlos Eduardo Barroso e José Calixto.

Este programa em Python implementa Edmonds-Karp, calcula quantas toneladas por dia podem chegar ao destino e identifica as ligações que limitam esse volume. Na rede do enunciado, o máximo é **280 t/dia**.

**Vídeo no YouTube:** inserir o endereço definitivo depois da publicação.

## Executar

Extraia o ZIP. Na pasta que contém `fluxo.py`, abra o terminal. Requer Python 3.9 ou posterior. O programa usa somente a biblioteca padrão.

```bash
python fluxo.py dados/pequena.csv --origem Anapolis --destino Cuiaba --passos
python fluxo.py dados/rede_fluxo.csv --origem Anapolis --destino Cuiaba --passos
python fluxo.py dados/media.csv --origem Anapolis --destino Cuiaba --passos
python -m unittest -v
```

No Windows, se a instalação oferecer o comando `py`, ele também pode ser usado. No Linux/macOS, o comando pode ser `python3`. Use os nomes com a grafia do CSV. Exemplo com outra origem e um destino com espaço:

```bash
python fluxo.py dados/rede_fluxo.csv --origem Goiania --destino "Campo Grande"
```

A opção `--passos` imprime cada caminho aumentante, o aumento e o total acumulado. A tabela final mostra fluxo/capacidade para cada linha do arquivo. A saída também contém os dois lados do corte e as ligações que saem do lado da origem em direção ao lado do destino.

## Modelagem

A entrada é um grafo dirigido. As cidades são vértices e os trechos são arestas com capacidades inteiras não negativas em t/dia. A origem e o destino devem ser distintos. O objetivo é maximizar o fluxo líquido que sai da origem e chega ao destino. Em cada ligação, o fluxo fica entre zero e a capacidade. Em cada cidade intermediária, a soma das entradas iguala a soma das saídas. As cargas podem ser divididas entre caminhos. Ligações paralelas e ligações em sentido oposto têm registros independentes.

O CSV externo usa UTF-8, vírgula e o cabeçalho abaixo. Estas duas linhas exemplificam a sintaxe:

```csv
origem,destino,capacidade
Anapolis,Goiania,120
Goiania,Cuiaba,70
```

## Algoritmo

A rede residual descreve os ajustes que ainda são possíveis. Uma aresta direta permite usar a capacidade restante. Sua parceira inversa permite cancelar parte da alocação naquela ligação. A busca em largura (BFS) usa uma fila para escolher um caminho com o menor número de arestas entre os que admitem aumento.

```text
Para cada ligação (u, v, c):
    criar uma aresta com saldo c e sua parceira inversa com saldo zero
total ← 0
Repetir:
    executar BFS a partir da origem, pelas arestas com saldo positivo
    se o destino ficou fora dos visitados: encerrar a repetição
    reconstruir o caminho pelos predecessores
    aumento ← menor saldo das arestas do caminho
    para cada aresta do caminho:
        diminuir seu saldo em aumento
        aumentar o saldo da sua parceira em aumento
    total ← total + aumento
S ← todos os visitados na última BFS
T ← todas as outras cidades
corte ← ligações originais de S para T
devolver total, fluxos por ligação, S, T e corte
```

**Por que funciona.** Aumentar pelo menor saldo mantém cada ligação dentro de sua capacidade. Cada vértice interno do caminho recebe e repassa a mesma variação. Quando o destino se torna inalcançável, toda ligação original de S para T está saturada e toda ligação de T para S tem fluxo zero. Caso contrário, existiria uma aresta residual saindo de S. O fluxo líquido que atravessa o corte é, portanto, igual à soma das capacidades do corte. Qualquer fluxo viável é limitado por essa soma. A igualdade prova que o fluxo obtido é máximo e que o corte é mínimo.

**Complexidade.** Com V cidades e E conexões, usamos uma lista de adjacência com duas arestas residuais por ligação. A BFS custa O(V + E). A regra de menor número de arestas limita os aumentos a O(VE): as distâncias residuais a partir da origem não diminuem, e uma aresta que volta a ser crítica precisa reaparecer em uma camada mais distante. O limite clássico total é O(VE²). A construção e a extração do corte custam O(V + E). A memória de trabalho é O(V + E), inclusive com a opção de imprimir os passos, pois os caminhos são emitidos um por vez. O tamanho dos arquivos de saída depende do número de passos exibidos.

## Resultados reproduzíveis

| Entrada | Ligações | Máximo | Interpretação |
|---|---:|---:|---|
| `dados/pequena.csv` | 5 | 10 t/dia | As duas entradas de Cuiabá somam 6 + 4. |
| `dados/rede_fluxo.csv` | 10 | 280 t/dia | As quatro entradas de Cuiabá somam 70 + 80 + 90 + 40. |
| `dados/media.csv` | 26 | 355 t/dia | As quatro saídas de Anápolis somam 120 + 100 + 80 + 55. |

A rede de 10 conexões reproduz o dataset sugerido do Grupo 9. As redes pequena e ampliada são exemplos sintéticos. As saídas completas dos três comandos estão em `resultados/`. Na rede de referência, os cinco aumentos são 70, 80, 80, 10 e 40. Campo Grande recebe 80 de Anápolis e 50 de Goiânia, despacha 90 para Cuiabá e 40 para Dourados. Assim, as entradas e saídas somam 130 t/dia.

**Testes automáticos.** A suíte confere a capacidade das ligações, o balanço por cidade, os valores de origem e destino e a igualdade entre fluxo e corte. Um verificador independente enumera todos os cortes possíveis nos casos de teste. O teste da aresta inversa força uma realocação. Há também cobertura de ligações paralelas e opostas, destino inalcançável e seleção inválida. Enumerar cortes cresce exponencialmente e serve somente como verificação em instâncias limitadas.

**Limitações.** As capacidades permanecem fixas durante o dia. O modelo opera com uma origem, um destino e uma mercadoria agregada. Não modela custos, horários, veículos indivisíveis nem prioridades de entrega. A implementação aceita capacidades inteiras; para representar frações, escolha uma unidade inteira menor para todo o arquivo e interprete a saída nessa unidade.

## Referências

- Trabalho Integrador N2 – Projeto e Análise de Algoritmos. Estudo de caso MidWest Logistics S/A, Grupo 9, pp. 19–20. Entregáveis e regras, pp. 20–24.
- CP-Algorithms. *Maximum flow – Ford-Fulkerson and Edmonds-Karp*. Fundamentos do algoritmo, rede residual, corte mínimo e complexidade. https://cp-algorithms.com/graph/edmonds_karp.html
