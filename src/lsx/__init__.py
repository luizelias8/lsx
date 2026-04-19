from importlib.metadata import version, PackageNotFoundError

from lsx.core import listar_arquivos, formatar_longo

try:
    __version__ = version('lsx') # É uma convenção do Python usar dois underlines antes e depois (dunder) em nomes especiais, como version, init, name, etc.
except PackageNotFoundError:
    __version__ = 'unknown'

__all__ = ['listar_arquivos', 'formatar_longo']
