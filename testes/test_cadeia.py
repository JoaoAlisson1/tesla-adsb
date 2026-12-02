import os
from core.cadeia import gerar_cadeia, verificar_chave


def test_geracao_e_validacao_cadeia_hash():
    N = 5
    cadeia = gerar_cadeia(N)

    # Deve conter N chaves de intervalo + 1 chave raiz K0
    assert len(cadeia) == N + 1
    assert len(cadeia[0]) == 32

    k0 = cadeia[0]
    k1 = cadeia[1]
    k3 = cadeia[3]

    # Validação direta (K1 -> K0) e por múltiplos saltos (K3 -> K0)
    assert verificar_chave(k1, 1, k0, 0) is True
    assert verificar_chave(k3, 3, k0, 0) is True

    # Validação contra chave falsa (spoofing)
    chave_falsa = os.urandom(32)
    assert verificar_chave(chave_falsa, 1, k0, 0) is False