"""Fluxo máximo em uma rede dirigida. Requer Python 3.9 ou posterior."""
import argparse
import csv
from collections import deque
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Aresta:
    destino: str
    saldo: int
    inversa: int


def ler_csv(arquivo):
    rotas = []
    with Path(arquivo).open(encoding="utf-8-sig", newline="") as entrada:
        linhas = csv.DictReader(entrada)
        if linhas.fieldnames != ["origem", "destino", "capacidade"]:
            raise ValueError("Use as colunas origem,destino,capacidade.")
        for linha in linhas:
            origem = (linha["origem"] or "").strip()
            destino = (linha["destino"] or "").strip()
            try:
                capacidade = int(linha["capacidade"] or "")
            except ValueError:
                raise ValueError(f"Linha {linhas.line_num}: capacidade inteira esperada.") from None
            if None in linha or not origem or not destino or origem == destino or capacidade < 0:
                raise ValueError(f"Linha {linhas.line_num}: trecho inválido.")
            rotas.append((origem, destino, capacidade))
    if not rotas:
        raise ValueError("O arquivo não contém rotas.")
    return rotas


def buscar(rede, origem, destino):
    """Cada predecessor guarda a cidade e o índice da aresta que a BFS usou."""
    pais = {origem: None}
    fila = deque([origem])
    while fila:
        atual = fila.popleft()
        for indice, aresta in enumerate(rede[atual]):
            vizinho = aresta.destino
            if aresta.saldo > 0 and vizinho not in pais:
                pais[vizinho] = (atual, indice)
                if vizinho == destino:
                    return pais
                fila.append(vizinho)
    return pais


def fluxo_maximo(rotas, origem, destino, registrar=None):
    rede = {}
    originais = []
    for inicio, fim, capacidade in rotas:
        ida = rede.setdefault(inicio, [])
        volta = rede.setdefault(fim, [])
        original = Aresta(fim, capacidade, len(volta))
        volta.append(Aresta(inicio, 0, len(ida)))
        ida.append(original)
        originais.append(original)
    if origem not in rede or destino not in rede or origem == destino:
        raise ValueError("Escolha duas cidades distintas presentes no CSV: " + ", ".join(rede))
    total = 0
    while True:
        pais = buscar(rede, origem, destino)
        if destino not in pais:
            break
        caminho = []
        atual = destino
        while atual != origem:
            anterior, indice = pais[atual]
            caminho.append(rede[anterior][indice])
            atual = anterior
        aumento = min(a.saldo for a in caminho)
        for aresta in caminho:
            aresta.saldo -= aumento
            rede[aresta.destino][aresta.inversa].saldo += aumento
        total += aumento
        if registrar:
            registrar([origem] + [a.destino for a in reversed(caminho)], aumento, total)

    fluxos = [(u, v, c, c - a.saldo) for (u, v, c), a in zip(rotas, originais)]
    corte = [(u, v, c) for u, v, c in rotas if u in pais and v not in pais]
    return total, fluxos, set(pais), set(rede) - set(pais), corte


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", help="CSV contendo origem,destino,capacidade")
    parser.add_argument("--origem", required=True)
    parser.add_argument("--destino", required=True)
    parser.add_argument("--passos", action="store_true", help="Mostra os caminhos aumentantes")
    args = parser.parse_args()

    def mostrar(caminho, aumento, total):
        print(f"  {' -> '.join(caminho)}   +{aumento}   acumulado {total}")

    try:
        rotas = ler_csv(args.arquivo)
        print(f"{args.origem} -> {args.destino} | {len(rotas)} conexões")
        total, fluxos, lado_s, lado_t, corte = fluxo_maximo(
            rotas, args.origem, args.destino, mostrar if args.passos else None)
    except (OSError, ValueError, csv.Error) as erro:
        parser.exit(2, f"Erro: {erro}\n")
    print(f"\nFluxo máximo: {total} t/dia\nFluxo / capacidade por trecho")
    for u, v, c, f in fluxos:
        print(f"  {u} -> {v}: {f}/{c}")
    print("\nLado da origem: " + ", ".join(sorted(lado_s)))
    print("Lado do destino: " + ", ".join(sorted(lado_t)))
    print("Conexões do corte mínimo:")
    for u, v, c in corte:
        print(f"  {u} -> {v}: {c}")
    print(f"Capacidade do corte: {sum(c for _, _, c in corte)} t/dia")


if __name__ == "__main__":
    main()
