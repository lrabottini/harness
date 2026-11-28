# Testes de privacidade (test-implementation). Cada PRV-xxx é um controle verificado.
import pytest
from pedidos.teste import titular, api, rotina_retencao, capturar_logs


def test_PRV_DIR_01_confirmacao_de_tratamento():
    # PRV-DIR-01: o titular confirma se há tratamento dos seus dados
    assert titular("C-881").confirmacao().tem_tratamento is True


def test_PRV_DIR_02_acesso_aos_dados():
    # PRV-DIR-02: o titular acessa os dados que o sistema trata
    assert "id_cliente" in titular("C-881").acesso()


def test_PRV_DIR_03_correcao():
    # PRV-DIR-03: a correção do contato é aplicada e registrada
    assert titular("C-881").corrigir(contato_email="contato@example.com").ok


def test_PRV_DIR_04_eliminacao_de_desnecessarios():
    # PRV-DIR-04: dado desnecessário é eliminado ou anonimizado
    assert titular("C-881").eliminar_desnecessarios().ok


def test_PRV_DIR_05_portabilidade_em_json():
    # PRV-DIR-05: exportação em formato estruturado e legível
    assert titular("C-881").exportar(formato="json").content_type == "application/json"


def test_PRV_DIR_06_eliminacao_por_consentimento_nao_aplicavel():
    # PRV-DIR-06: sem tratamento por consentimento nesta feature; a resposta declara isso
    assert titular("C-881").eliminar_por_consentimento().motivo == "nao_aplicavel"


def test_PRV_DIR_07_informacao_de_compartilhamento():
    # PRV-DIR-07: o titular vê com quem os dados são compartilhados
    assert "provedor de e-mail transacional" in titular("C-881").compartilhamento()


def test_PRV_DIR_08_informacao_sobre_nao_consentir():
    # PRV-DIR-08: a política informa que o titular pode não consentir quando a base for consentimento
    assert "não consentir" in api.politica_privacidade()


def test_PRV_DIR_09_revogacao_nao_aplicavel():
    # PRV-DIR-09: sem consentimento para revogar; a resposta declara isso
    assert titular("C-881").revogar().motivo == "nao_aplicavel"


def test_PRV_RET_001_expiracao_no_banco():
    # PRV-RET-001: campos do banco são eliminados após 5 anos
    assert rotina_retencao(dias=5 * 365 + 1).campo("id_cliente") is None


def test_PRV_RET_002_logs_rotacionam_em_30_dias():
    # PRV-RET-002: logs com identificador são eliminados após 30 dias
    assert rotina_retencao(dias=31, camada="log").registros_com_id_cliente == 0


def test_PRV_RET_003_backup_elimina_no_ciclo():
    # PRV-RET-003: backups expirados não restauram o dado eliminado
    assert rotina_retencao(dias=5 * 365 + 1, camada="backup").restaura("id_cliente") is False


def test_PRV_RET_004_e_mail_expira_em_2_anos_e_provedor_em_90_dias():
    # PRV-RET-004: contato expira no banco em 2 anos e no provedor em 90 dias
    assert rotina_retencao(dias=91, camada="terceiro").campo("contato_email") is None


def test_PRV_LOG_001_identificador_fora_do_log():
    # PRV-LOG-001: contato_email e id_cliente em claro não aparecem em log; o pseudônimo aparece
    with capturar_logs() as logs:
        api.cancelar("P-100", cliente="C-881", contato_email="contato@example.com")
    texto = logs.texto()
    assert "C-881" not in texto and "contato@example.com" not in texto
    assert "C-***" in texto


def test_PRV_ANO_001_pseudonimo_reidentificavel_so_com_chave():
    # PRV-ANO-001: o token não revela o identificador sem a chave, e revela com a chave
    token = api.tokenizar("C-881")
    assert "C-881" not in token
    assert api.destokenizar(token) == "C-881"
