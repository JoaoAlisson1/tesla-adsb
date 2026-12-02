from core.mac import calcular_mac, verificar_mac


def test_calculo_e_verificacao_mac():
    chave_secreta = b"chave_temporaria_k1"
    dados_voo = b"LAT:-29.7123|LON:-53.7181|ALT:3000"

    mac_gerado = calcular_mac(dados_voo, chave_secreta)
    assert len(mac_gerado) == 8

    # Mensagem íntegra deve ser aceita
    assert verificar_mac(dados_voo, chave_secreta, mac_gerado) is True

    # Mensagem adulterada (spoofing) deve ser rejeitada
    dados_alterados = b"LAT:-29.7123|LON:-53.7181|ALT:9000"
    assert verificar_mac(dados_alterados, chave_secreta, mac_gerado) is False

    # Chave incorreta também deve falhar
    assert verificar_mac(dados_voo, b"chave_errada_k2", mac_gerado) is False