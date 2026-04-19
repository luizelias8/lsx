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


# ---------------------------------------------------------------------------
# novas flags: -f, -s, -r
# ---------------------------------------------------------------------------

def test_parser_filtro_padrao():
    args = build_parser().parse_args([])
    assert args.filtro == 'tudo'

def test_parser_filtro_arquivos():
    args = build_parser().parse_args(['-f', 'arquivos'])
    assert args.filtro == 'arquivos'

def test_parser_filtro_dirs():
    args = build_parser().parse_args(['-f', 'dirs'])
    assert args.filtro == 'dirs'

def test_parser_filtro_invalido():
    with pytest.raises(SystemExit):
        build_parser().parse_args(['-f', 'invalido'])

def test_parser_sort_padrao():
    args = build_parser().parse_args([])
    assert args.ordenar_por == 'nome'

def test_parser_sort_tamanho():
    args = build_parser().parse_args(['-s', 'tamanho'])
    assert args.ordenar_por == 'tamanho'

def test_parser_sort_data():
    args = build_parser().parse_args(['-s', 'data'])
    assert args.ordenar_por == 'data'

def test_parser_sort_invalido():
    with pytest.raises(SystemExit):
        build_parser().parse_args(['-s', 'invalido'])

def test_parser_recursivo():
    args = build_parser().parse_args(['-r'])
    assert args.recursivo is True

def test_main_filtro_apenas_arquivos(diretorio_simples, capsys):
    main([str(diretorio_simples), '-f', 'arquivos'])
    saida = capsys.readouterr().out
    assert 'subdir/' not in saida
    assert 'arquivo.txt' in saida

def test_main_filtro_apenas_dirs(diretorio_simples, capsys):
    main([str(diretorio_simples), '-f', 'dirs'])
    saida = capsys.readouterr().out
    assert 'subdir/' in saida
    assert 'arquivo.txt' not in saida

def test_main_recursivo_lista_subdirs(capsys, tmp_path):
    sub = tmp_path / 'sub'
    sub.mkdir()
    (sub / 'profundo.txt').write_text('x')
    main([str(tmp_path), '-r'])
    saida = capsys.readouterr().out
    assert 'profundo.txt' in saida
