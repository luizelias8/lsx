# lsx

Implementação simplificada do comando `ls` do Linux via CLI.

## Requisitos

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

## Instalação

```bash
git clone https://github.com/luizelias8/lsx.git
cd lsx
uv sync
```

## Uso

**Listar o diretório atual:**
```bash
lsx
```

**Listar um diretório específico:**
```bash
lsx src/
```

**Incluir arquivos e diretórios ocultos:**
```bash
lsx -a
```

**Formato longo com permissões, tamanho e data:**
```bash
lsx -l
```

**Combinar flags:**
```bash
lsx -la src/
```

**Ver a versão instalada:**
```bash
lsx --version
```

## Opções

| Opção | Descrição |
|---|---|
| `CAMINHO` | Diretório a listar (padrão: diretório atual) |
| `-a, --all` | Inclui arquivos e diretórios ocultos (começam com `.`) |
| `-l` | Formato longo: permissões, tamanho, data e nome |
| `--version` | Exibe a versão instalada |

## Desenvolvimento

Instalar dependências incluindo as de desenvolvimento:

```bash
uv sync
```

Rodar os testes:

```bash
uv run pytest
```

Rodar os testes com output detalhado:

```bash
uv run pytest -v
```

## Estrutura do projeto

```
lsx/
├── src/
│   └── lsx/
│       ├── __init__.py   # versão do pacote
│       ├── core.py       # lógica de listagem e formatação
│       └── cli.py        # argparse e orquestração
├── tests/
│   ├── conftest.py
│   ├── test_core.py
│   └── test_cli.py
├── pyproject.toml
└── README.md
```