# Configuração

## Pasta de dados

O Vizzo lê e grava o banco na pasta de dados. A ordem de escolha é:

1. variável de ambiente `CADARI_VIZZO_PASTA_DADOS`, se existir;
2. senão, `Z:\Desenvolvimento\Projetos\Vizzo\banco`.

Para abrir com uma cópia dos dados (teste), no terminal:

```bat
set CADARI_VIZZO_PASTA_DADOS=C:\temp\vizzo_teste
scripts\executar.bat
```

## config.json

Arquivo opcional na pasta de dados. Cada chave troca um endereço sem precisar gerar nova versão do programa. Chave ausente ou vazia usa o padrão de `src/cadari_vizzo/config.py`. Modelo: `config.example.json` na raiz do repositório.

| Chave | Para que serve | Padrão |
|---|---|---|
| `arquivo_obras` | Cadastro de obras (coluna B, a partir de B7) | `Z:\Publico\RELAÇÃO DE PROJETOS.xlsm` |
| `pasta_projetos` | Pasta de cada obra: `<pasta_projetos>\<Nº Cadari>` | `Z:\Projetos\Ativos` |
| `pasta_selos` | Imagens dos selos de aprovação | `Z:\Biblioteca\Padronização\Cadari\SELOS` |
| `executavel_chamados` | Formulário de chamados aberto em "Ajuda e suporte" | `Z:\Biblioteca\Padronização\Cadari\Executaveis\Abertura de Chamados.exe` |
| `email_admin_inicial` | E-mail da conta de administrador criada no primeiro uso | `ti@cadariengenharia.com.br` |
| `usuario_admin_inicial` | Login dessa conta | `Bruno` |

O `config.json` real nunca vai para o GitHub (está no `.gitignore`).

## Outras variáveis

| Variável | Para que serve |
|---|---|
| `CADARI_VIZZO_PREFS` | Troca o arquivo de preferências locais (usada pelos testes) |

## Arquivos locais de cada pessoa

`%APPDATA%\CadariVizzo`: `preferencias.json` (tema, último usuário, dicionário pessoal) e `sessao.json` (login salvo, sem senha).
