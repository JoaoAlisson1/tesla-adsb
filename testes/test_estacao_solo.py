import time
from core.mensagem import MensagemADSB
from entidades.aeronave import Aeronave
from entidades.estacao_solo import EstacaoSolo


def test_fluxo_recepcao_e_autenticacao_retroativa():
    t_zero = time.time()
    atraso_d = 2
    t_int = 0.1

    aviao = Aeronave(icao="E48C12", n_intervalos=5, atraso_divulgacao=atraso_d)
    estacao = EstacaoSolo(
        chave_raiz=aviao.chave_raiz,
        duracao_intervalo=t_int,
        atraso_divulgacao=atraso_d,
        max_drift_d_t=0.02,
        t_zero=t_zero
    )

    msg = MensagemADSB(
        icao="E48C12",
        latitude=-29.7123,
        longitude=-53.7181,
        altitude=3000.0,
        velocidade=250.0,
        timestamp=t_zero
    )

    # Intervalo 1 e 2: pacotes entram no buffer aguardando a chave K_1
    pkt1 = aviao.transmitir(msg)
    res1 = estacao.receber(pkt1, tempo_recepcao=t_zero + 0.105)
    assert res1.startswith("RECEBIDO")

    pkt2 = aviao.transmitir(msg)
    res2 = estacao.receber(pkt2, tempo_recepcao=t_zero + 0.205)
    assert res2.startswith("RECEBIDO")
    assert len(estacao.autenticados) == 0

    # Intervalo 3: revela K_1 e autentica retroativamente o pacote do intervalo 1
    pkt3 = aviao.transmitir(msg)
    res3 = estacao.receber(pkt3, tempo_recepcao=t_zero + 0.305)
    assert "AUTENTICADO" in res3
    assert len(estacao.autenticados) == 1
    assert estacao.autenticados[0]["intervalo"] == 1