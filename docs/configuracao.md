# Configuração

## Pasta de dados

O Vizzo lê e grava na pasta de dados da base comum (detalhes em [base_de_dados.md](base_de_dados.md)):

| Ambiente | Pasta | Padrão para |
|---|---|---|
| Produção | `Z:\Desenvolvimento\Dados\Vizzo` | o executável |
| Testes | `Z:\Desenvolvimento\Dados\Vizzo_Testes` | o código-fonte |

Dentro dela, `entrada\config.json` (opcional) e `saida\` com o banco.

Variáveis de ambiente, definidas no terminal antes de abrir:

| Variável | Para que serve |
|---|---|
| `CADARI_VIZZO_AMBIENTE` | `producao` ou `testes`: troca o ambiente |
| `CADARI_VIZZO_PASTA_DADOS` | Usa outra pasta de dados (com `entrada\` e `saida\`), por exemplo uma cópia local |
| `CADARI_VIZZO_PREFS` | Troca o arquivo de preferências locais (usada pelos testes) |

Exemplo, abrindo com uma cópia local:

```bat
set CADARI_VIZZO_PASTA_DADOS=C:\temp\vizzo_teste
scripts\executar.bat
```

## config.json

Arquivo opcional em `entrada\config.json`. Cada chave troca um endereço sem precisar gerar nova versão do programa. Chave ausente ou vazia usa o padrão de `src/cadari_vizzo/config.py`. Modelo: `config.example.json` na raiz do repositório.

| Chave | Para que serve | Padrão |
|---|---|---|
| `arquivo_obras` | Cadastro de obras (coluna B, a partir de B7) | `Z:\Publico\RELAÇÃO DE PROJETOS.xlsm` |
| `pasta_projetos` | Pasta de cada obra: `<pasta_projetos>\<Nº Cadari>` | `Z:\Projetos\Ativos` |
| `pasta_selos` | Imagens dos selos de aprovação | `Z:\Biblioteca\Padronização\Cadari\SELOS` |
| `executavel_chamados` | Formulário de chamados aberto em "Ajuda e suporte" | `Z:\Biblioteca\Padronização\Cadari\Executaveis\Abertura de Chamados.exe` |
| `email_admin_inicial` | E-mail da conta de administrador criada no primeiro uso | `ti@cadariengenharia.com.br` |
| `usuario_admin_inicial` | Login dessa conta | `Bruno` |
| `instalador` | Instalador mostrado quando o Vizzo aberto está desatualizado | `Z:\Biblioteca\Padronização\Cadari\Cadari Vizzo\CadariVizzo_Setup.exe` |
| `versao_minima` | Versões mais antigas não abrem ([16]); gravada por `scripts\exigir_versao.bat` | vazio (sem trava) |

O `config.json` real nunca vai para o GitHub (está no `.gitignore`).

## Arquivos locais de cada pessoa

`%APPDATA%\CadariVizzo`: `preferencias.json` (tema, último usuário, dicionário pessoal) e `sessao.json` (login salvo, sem senha).
