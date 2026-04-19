import pytest
from pathlib import Path

from lsx.core import (
    DiretorioNaoEncontradoError,
    _permissoes,
    _tamanho_legivel,
    formatar_longo,
    formatar_simples,
    listar_arquivos,
)


# ---------------------------------------------------------------------------
# _permissoes
# ---------------------------------------------------------------------------

def test_permissoes_diretorio():
    assert _permissoes(0o755, True) == 'drwxr-xr-x'

def test_permissoes_arquivo_leitura_escrita():
    assert _permissoes(0o644, False) == '-rw-r--r--'

def test_permissoes_arquivo_executavel():
    assert _permissoes(0o755, False) == '-rwxr-xr-x'

def test_permissoes_somente_leitura():
    assert _permissoes(0o444, False) == '-r--r--r--'


# ---------------------------------------------------------------------------
# _tamanho_legivel
# ---------------------------------------------------------------------------

def test_tamanho_bytes():
    assert _tamanho_legivel(500) == '500 B'

def test_tamanho_kilobytes():
    assert _tamanho_legivel(1024) == '1.0 KB'

def test_tamanho_megabytes():
    assert _tamanho_legivel(1024 * 1024) == '1.0 MB'

def test_tamanho_zero():
    assert _tamanho_legivel(0) == '0 B'


# ---------------------------------------------------------------------------
# listar_arquivos
# ---------------------------------------------------------------------------

def test_lista_arquivos_basico(diretorio_simples):
    entradas = listar_arquivos(diretorio_simples)
    nomes = [e.nome for e in entradas]
    assert 'arquivo.txt' in nomes
    assert 'outro.py' in nomes
    assert 'subdir' in nomes

def test_diretorios_aparecem_primeiro(diretorio_simples):
    entradas = listar_arquivos(diretorio_simples)
    assert entradas[0].is_dir is True

def test_ocultos_nao_aparecem_por_padrao(diretorio_com_ocultos):
    entradas = listar_arquivos(diretorio_com_ocultos)
    nomes = [e.nome for e in entradas]
    assert '.oculto' not in nomes
    assert 'visivel.txt' in nomes

def test_ocultos_aparecem_com_flag(diretorio_com_ocultos):
    entradas = listar_arquivos(diretorio_com_ocultos, mostrar_ocultos=True)
    nomes = [e.nome for e in entradas]
    assert '.oculto' in nomes

def test_caminho_inexistente_levanta_erro():
    with pytest.raises(DiretorioNaoEncontradoError):
        listar_arquivos('/caminho/que/nao/existe')

def test_arquivo_em_vez_de_diretorio_levanta_erro(tmp_path):
    arquivo = tmp_path / 'arquivo.txt'
    arquivo.write_text('conteúdo')
    with pytest.raises(DiretorioNaoEncontradoError):
        listar_arquivos(arquivo)

def test_ordenacao_por_nome(tmp_path):
    (tmp_path / 'banana.txt').write_text('')
    (tmp_path / 'abacate.txt').write_text('')
    (tmp_path / 'caju.txt').write_text('')
    entradas = listar_arquivos(tmp_path)
    nomes = [e.nome for e in entradas]
    assert nomes == sorted(nomes, key=str.lower)

def test_entrada_tem_campos_corretos(diretorio_simples):
    entradas = listar_arquivos(diretorio_simples)
    arquivo = next(e for e in entradas if e.nome == 'outro.py')
    assert arquivo.tamanho == 100
    assert arquivo.is_dir is False
    assert arquivo.permissoes.startswith('-')


# ---------------------------------------------------------------------------
# formatar_simples
# ---------------------------------------------------------------------------

def test_formatar_simples_adiciona_barra_em_dirs(diretorio_simples):
    entradas = listar_arquivos(diretorio_simples)
    saida = formatar_simples(entradas)
    assert 'subdir/' in saida

def test_formatar_simples_nao_adiciona_barra_em_arquivos(diretorio_simples):
    entradas = listar_arquivos(diretorio_simples)
    saida = formatar_simples(entradas)
    assert 'arquivo.txt/' not in saida

def test_formatar_simples_vazio():
    assert formatar_simples([]) == ''


# ---------------------------------------------------------------------------
# formatar_longo
# ---------------------------------------------------------------------------

def test_formatar_longo_contem_permissoes(diretorio_simples):
    entradas = listar_arquivos(diretorio_simples)
    saida = formatar_longo(entradas)
    assert 'drwx' in saida or 'drw' in saida

def test_formatar_longo_contem_data(diretorio_simples):
    entradas = listar_arquivos(diretorio_simples)
    saida = formatar_longo(entradas)
    # data no formato YYYY-MM-DD
    import re
    assert re.search(r'\d{4}-\d{2}-\d{2}', saida)

def test_formatar_longo_vazio():
    assert formatar_longo([]) == ''
