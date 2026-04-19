import pytest
from pathlib import Path


@pytest.fixture
def diretorio_simples(tmp_path: Path) -> Path:
    """
    Estrutura:
        tmp_path/
            subdir/
            arquivo.txt   (conteúdo: 'olá')
            outro.py      (conteúdo: 'x' * 100)
    """
    (tmp_path / 'subdir').mkdir()
    (tmp_path / 'arquivo.txt').write_text('olá')
    (tmp_path / 'outro.py').write_text('x' * 100)
    return tmp_path


@pytest.fixture
def diretorio_com_ocultos(tmp_path: Path) -> Path:
    """
    Estrutura:
        tmp_path/
            .oculto
            visivel.txt
    """
    (tmp_path / '.oculto').write_text('sou oculto')
    (tmp_path / 'visivel.txt').write_text('sou visível')
    return tmp_path
