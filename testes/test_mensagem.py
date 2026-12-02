from core.mensagem import MensagemADSB


def test_serializacao_mensagem_adsb():
    msg = MensagemADSB(
        icao="E48C12",
        latitude=-29.7123,
        longitude=-53.7181,
        altitude=3000.0,
        velocidade=250.0,
        timestamp=1700000000.0
    )

    dados_bytes = msg.serializar()

    assert isinstance(dados_bytes, bytes)
    assert len(dados_bytes) > 0

    assert dados_bytes == msg.serializar()

    assert b"E48C12" in dados_bytes
    assert b"-29.7123" in dados_bytes