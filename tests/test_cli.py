import pytest
from lsx.cli import build_parser, main


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

def test_parser_caminho_padrao():
    args = build_parser().parse_args([])
    assert args.path == '.'

def test_parser_caminho_customizado():
    args = build_parser().parse_args(['/tmp'])
    assert args.path == '/tmp'

def test_parser_flag_all():
    args = build_parser().parse_args(['-a'])
    assert args.mostrar_ocultos is True

def test_parser_flag_all_longa():
    args = build_parser().parse_args(['--all'])
    assert args.mostrar_ocultos is True

def test_parser_flag_longo():
    args = build_parser().parse_args(['-l'])
    assert args.formato_longo is True

def test_parser_flags_combinadas():
    args = build_parser().parse_args(['-la'])
    assert args.formato_longo is True
    assert args.mostrar_ocultos is True

def test_parser_caminho_e_flags():
    args = build_parser().parse_args(['/tmp', '-la'])
    assert args.path == '/tmp'
    assert args.formato_longo is True
    assert args.mostrar_ocultos is True


# ---------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------

def test_main_lista_arquivos(diretorio_simples, capsys):
    main([str(diretorio_simples)])
    saida = capsys.readouterr().out
    assert 'arquivo.txt' in saida
    assert 'subdir/' in saida

def test_main_sem_ocultos_por_padrao(diretorio_com_ocultos, capsys):
    main([str(diretorio_com_ocultos)])
    saida = capsys.readouterr().out
    assert '.oculto' not in saida

def test_main_com_flag_all_mostra_ocultos(diretorio_com_ocultos, capsys):
    main([str(diretorio_com_ocultos), '-a'])
    saida = capsys.readouterr().out
    assert '.oculto' in saida

def test_main_formato_longo(diretorio_simples, capsys):
    main([str(diretorio_simples), '-l'])
    saida = capsys.readouterr().out
    # formato longo deve conter permissões e data
    assert 'rw' in saida
    import re
    assert re.search(r'\d{4}-\d{2}-\d{2}', saida)

def test_main_caminho_inexistente_sai_com_erro(capsys):
    with pytest.raises(SystemExit) as exc:
        main(['/caminho/inexistente'])
    assert exc.value.code == 1
    assert 'Erro' in capsys.readouterr().err

def test_main_diretorio_vazio_nao_imprime_nada(tmp_path, capsys):
    main([str(tmp_path)])
    assert capsys.readouterr().out == ''

def test_main_diretorio_atual_padrao(capsys):
    # executa sem argumentos — não deve lançar exceção
    main([])
    # só verifica que não crashou; não valida o conteúdo
    capsys.readouterr()
