import time
from core.mensagem import MensagemADSB
from entidades.aeronave import Aeronave


def test_transmissao_aeronave():
    aviao = Aeronave(icao="E48C12", n_intervalos=5, atraso_divulgacao=2)
    assert len(aviao.chave_raiz) == 32

    msg = MensagemADSB(
        icao="E48C12",
        latitude=-29.7123,
        longitude=-53.7181,
        altitude=3000.0,
        velocidade=250.0,
        timestamp=time.time()
    )

    pacote = aviao.transmitir(msg)

    assert pacote.intervalo_i == 1
    assert len(pacote.mac) == 8
    assert pacote.idx_chave_revelada == -1
    assert pacote.chave_revelada == b""
    assert aviao.intervalo_atual == 2