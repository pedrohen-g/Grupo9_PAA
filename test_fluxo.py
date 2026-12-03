import unittest
from collections import Counter
from itertools import combinations
from pathlib import Path
from fluxo import fluxo_maximo, ler_csv

DADOS = Path(__file__).parent / "dados"


class TesteFluxo(unittest.TestCase):
    def conferir(self, rotas, origem, destino, esperado=None):
        valor, fluxos, lado_s, lado_t, corte = fluxo_maximo(rotas, origem, destino)
        saldo = Counter()
        for u, v, capacidade, fluxo in fluxos:
            self.assertTrue(0 <= fluxo <= capacidade)
            saldo[u] -= fluxo
            saldo[v] += fluxo
        self.assertEqual(saldo[origem], -valor)
        self.assertEqual(saldo[destino], valor)
        self.assertTrue(all(saldo[v] == 0 for v in saldo if v not in (origem, destino)))
        self.assertIn(origem, lado_s)
        self.assertIn(destino, lado_t)
        self.assertEqual(sum(c for _, _, c in corte), valor)
        # Oráculo independente: enumerar cortes é viável apenas nos testes pequenos.
        internos = sorted((lado_s | lado_t) - {origem, destino})
        menor = float("inf")
        for tamanho in range(len(internos) + 1):
            for grupo in combinations(internos, tamanho):
                lado = {origem, *grupo}
                menor = min(menor, sum(c for u, v, c in rotas if u in lado and v not in lado))
        self.assertEqual(valor, menor)
        if esperado is not None:
            self.assertEqual(valor, esperado)

    def test_pequena(self):
        self.conferir(ler_csv(DADOS / "pequena.csv"), "Anapolis", "Cuiaba", 10)

    def test_enunciado(self):
        self.conferir(ler_csv(DADOS / "rede_fluxo.csv"), "Anapolis", "Cuiaba", 280)

    def test_media(self):
        self.conferir(ler_csv(DADOS / "media.csv"), "Anapolis", "Cuiaba")

    def test_inversa_necessaria(self):
        rotas = [(u,v,1) for u,v in [("s","a"),("s","b"),("a","x"),("a","y"),
                 ("b","x"),("x","t"),("y","t")]]
        self.conferir(rotas, "s", "t", 2)

    def test_paralelas_e_opostas(self):
        self.conferir([("s","a",3),("s","a",5),("a","s",2),("a","t",7)], "s", "t", 7)

    def test_sem_caminho(self):
        self.conferir([("a","b",3),("b","c",0)], "a", "c", 0)

    def test_origem_igual_ao_destino(self):
        with self.assertRaises(ValueError):
            fluxo_maximo([("a","b",2)], "a", "a")


if __name__ == "__main__":
    unittest.main()
