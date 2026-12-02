import time
from core.mensagem import MensagemADSB
from entidades.aeronave import Aeronave
from entidades.estacao_solo import EstacaoSolo


def test_bloqueio_pacote_atrasado_spoofing():
    t_zero = time.time()
    atraso_d = 2

    aeronave = Aeronave(icao="TEST01", n_intervalos=5, atraso_divulgacao=atraso_d)
    estacao = EstacaoSolo(
        chave_raiz=aeronave.chave_raiz,
        duracao_intervalo=0.1,
        atraso_divulgacao=atraso_d,
        max_drift_d_t=0.01,
        t_zero=t_zero
    )

    msg = MensagemADSB("TEST01", -23.5, -46.6, 1000.0, 250.0, time.time())
    pacote = aeronave.transmitir(msg)

    tempo_muito_atrasado = t_zero + ((1 + atraso_d) * 0.1) + 0.5

    resultado = estacao.receber(pacote, tempo_recepcao=tempo_muito_atrasado)

    assert "REJEITADO" in resultado
    assert len(estacao.rejeitados) == 1
    assert estacao.rejeitados[0]["motivo"] == "Inseguro - Chegou muito tarde"

def test_resistencia_clock_drift_dentro_da_margem():
    """Prova que o TESLA autentica normalmente quando latência + clock drift < D_t."""
    t_zero = time.time()
    atraso_d = 2
    t_int = 0.1

    aeronave = Aeronave(icao="TEST02", n_intervalos=6, atraso_divulgacao=atraso_d)
    estacao = EstacaoSolo(
        chave_raiz=aeronave.chave_raiz,
        duracao_intervalo=t_int,
        atraso_divulgacao=atraso_d,
        max_drift_d_t=0.020,
    )

    msg1 = MensagemADSB("TEST02", -29.68, -53.80, 10000.0, 450.0, t_zero + 0.100)
    pkt1 = aeronave.transmitir(msg1)
    res1 = estacao.receber(pkt1, tempo_recepcao=t_zero + 0.260)
    assert res1.startswith("RECEBIDO")

    msg2 = MensagemADSB("TEST02", -29.68, -53.80, 10010.0, 450.0, t_zero + 0.200)
    pkt2 = aeronave.transmitir(msg2)
    estacao.receber(pkt2, tempo_recepcao=t_zero + 0.265)

    msg3 = MensagemADSB("TEST02", -29.69, -53.81, 10050.0, 452.0, t_zero + 0.300)
    pkt3 = aeronave.transmitir(msg3)
    res3 = estacao.receber(pkt3, tempo_recepcao=t_zero + 0.305)

    assert "AUTENTICADO" in res3
    assert len(estacao.autenticados) >= 1


def test_rejeicao_por_clock_drift_excessivo():
    """Prova que falhas graves de sincronização (> D_t) disparam REJEITADO_TEMPO."""
    t_zero = time.time()
    atraso_d = 2
    t_int = 0.1

    aeronave = Aeronave(icao="TEST03", n_intervalos=5, atraso_divulgacao=atraso_d)
    estacao = EstacaoSolo(
        chave_raiz=aeronave.chave_raiz,
        duracao_intervalo=t_int,
        atraso_divulgacao=atraso_d,
        max_drift_d_t=0.020,
        t_zero=t_zero,
        clock_offset=0.030,
        clock_drift_rate=0.010
    )

    msg1 = MensagemADSB("TEST03", -29.68, -53.80, 10000.0, 450.0, t_zero + 0.100)
    pkt1 = aeronave.transmitir(msg1)

    res = estacao.receber(pkt1, tempo_recepcao=t_zero + 0.255)

    assert "REJEITADO" in res
    assert estacao.historico_eventos[-1]["status_tesla"] == "REJEITADO_TEMPO"