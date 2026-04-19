from importlib.metadata import version, PackageNotFoundError

from lsx.core import listar_arquivos, formatar_longo

try:
    __version__ = version('lsx')
except PackageNotFoundError:
    __version__ = 'unknown'

__all__ = ['listar_arquivos', 'formatar_longo']
