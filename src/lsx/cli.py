from __future__ import annotations

import argparse
import sys

from lsx import __version__
from lsx.core import (
    DiretorioNaoEncontradoError,
    formatar_longo,
    formatar_simples,
    listar_arquivos,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='lsx',
        description='Lista arquivos e diretórios',
        epilog='Exemplo: lsx src/ -la',
        formatter_class=argparse.RawDescriptionHelpFormatter, # Preserva a formatação do texto de ajuda (description e epilog).
    )

    parser.add_argument(
        '--version',
        action='version',
        version=f'%(prog)s {__version__}', # %(prog)s é uma variável especial do argparse. Ela é substituída automaticamente pelo nome do programa definido no argumento prog do ArgumentParser (ou pelo nome do script, se prog não for especificado).
    )

    # nargs='?' → aceita zero ou um valor
    # sem argumento: usa default='.'  (diretório atual)
    # com argumento: usa o caminho informado
    parser.add_argument(
        'path',
        nargs='?',
        default='.',
        metavar='CAMINHO',
        help='Diretório a listar (padrão: diretório atual)',
    )

    parser.add_argument(
        '-a', '--all',
        action='store_true',
        dest='mostrar_ocultos',
        help='Inclui arquivos e diretórios ocultos (começam com .)',
    )

    parser.add_argument(
        '-l',
        action='store_true',
        dest='formato_longo',
        help='Formato longo: permissões, tamanho, data e nome',
    )

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        entradas = listar_arquivos(args.path, mostrar_ocultos=args.mostrar_ocultos)
    except DiretorioNaoEncontradoError as e:
        print(f'Erro: {e}', file=sys.stderr)
        sys.exit(1)

    if not entradas:
        return

    if args.formato_longo:
        print(formatar_longo(entradas))
    else:
        print(formatar_simples(entradas))


if __name__ == '__main__':
    main()
