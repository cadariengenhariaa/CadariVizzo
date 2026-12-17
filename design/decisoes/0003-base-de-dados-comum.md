# 0003. Base de dados comum dos programas internos

**Data:** 2026-12-16 · **Situação:** aceita · **Atividade:** [15] Base de Dados x programas internos

## Contexto
Cada programa interno guardava os dados num lugar e num formato próprios:

| Programa | Entra | Sai | Onde |
|---|---|---|---|
| Cadari Vizzo | config, cadastro de obras, PDF/IFC das obras | issues, usuários, clashes, anotações (JSON) | `Z:\Desenvolvimento\Projetos\Vizzo\banco` (fora de qualquer padrão) |
| CadariChamados | `config.json`, `nomes_equipe.csv` | `chamados.db` (SQLite), anexos, logs; tarefas no FlowUp | `Z:\Desenvolvimento\Dados\Chamados` (`entrada\`, `saida\`), com `Chamados_Testes` |
| Syncro (Revit) | `config.json`, RELAÇÃO DE PROJETOS, planilha de hierarquia BIM | `usuarios.json`, log de uso `.jsonl` | `%AppData%\Cadari\Syncro` (por máquina) |
| Gerador de Lista de Material | CSV exportado do Revit, modelos | planilha XLSX | modelos em `Z:\Biblioteca\...\Gerador Lista Material` |
| Formatador Clash Detective | relatório do Navisworks | planilha XLSX | arquivo escolhido pelo usuário |

Dados que se repetem entre programas: **cadastro de obras** (a `RELAÇÃO DE PROJETOS.xlsm`, lida por Vizzo, Syncro e Gerador), **pessoas e contas** (Vizzo e Syncro têm logins próprios; Chamados tem a lista da equipe) e **disciplinas**.

O Chamados já tinha definido o caminho que serve para todos (decisões 0002 e 0003 dele): pasta por programa em `Z:\Desenvolvimento\Dados`, separada em `entrada\` e `saida\`, com ambiente de Testes.

## Decisão
1. **`Z:\Desenvolvimento\Dados` é a base de dados comum.** Cada programa tem a sua pasta: `Z:\Desenvolvimento\Dados\<Programa>`.
2. **Dentro de cada pasta:** `entrada\` com o que alimenta o programa (configuração, listas mantidas por pessoas) e `saida\` com o que ele produz (banco, anexos, backups, logs). Um `LEIA-ME.txt` na raiz explica o conteúdo.
3. **Dois ambientes:** `<Programa>` (Produção) e `<Programa>_Testes`. O executável usa Produção; o código-fonte usa Testes. Testes é atualizado a partir de Produção, nunca o contrário.
4. **Cada programa publica o seu contrato de dados:** quais arquivos, em que subpasta, formato, versão do esquema e limites de campos. No Vizzo: `src/cadari_vizzo/dados/contrato.py` e `docs/base_de_dados.md`. Outro programa que precise de um dado lê pelo contrato, nunca pelo código das telas.
5. **Regras de gravação** (já usadas no Vizzo, valem para todos que gravam JSON na rede): não criar banco vazio se a pasta estiver inacessível, backup antes de gravar, gravação atômica (`.tmp` + troca), mesclagem quando várias pessoas gravam o mesmo arquivo.
6. **Entidades comuns:** o cadastro de obras continua sendo a `RELAÇÃO DE PROJETOS.xlsm`, lida com as mesmas regras em todos os programas (no Vizzo, `dados/obras.py`). Pessoas/contas e disciplinas ficam numa pasta `Z:\Desenvolvimento\Dados\Comum\entrada\` quando o TI unificar o login (passo seguinte, fora desta atividade).
7. **Vizzo migra** de `Z:\Desenvolvimento\Projetos\Vizzo\banco` para `Z:\Desenvolvimento\Dados\Vizzo` (`saida\` com o banco, `entrada\config.json`), com `Vizzo_Testes` para testes.

## Alternativas consideradas
- **Um banco SQLite único na rede para todos:** consultas melhores, mas SQLite não é seguro com várias pessoas gravando por compartilhamento de rede (o Chamados usa SQLite com um gravador por vez).
- **Servidor de banco (PostgreSQL) com API:** resolve concorrência e login único, mas precisa de servidor e de quem cuide dele. Fica como evolução se o volume ou o número de programas crescer; o contrato por programa facilita essa troca depois.
- **Deixar cada programa como está:** mantém dados espalhados e caminhos fora de padrão.

## Consequências
- Vizzo 2.0.0/2.1.0: a pasta de dados muda. A migração é feita uma vez, por `scripts\migrar_dados.bat`, na hora de distribuir a versão: une os dois bancos que estavam em uso e troca as pastas antigas por um arquivo de bloqueio, para nenhum executável antigo gravar no lugar errado; todos precisam do executável novo.
- Quem roda o Vizzo pelo código cai em Testes (`Vizzo_Testes`), que precisa ser criado com `scripts\atualizar_testes.bat`.
- Descrição ([5]) e comentários das issues limitados a 500 caracteres, os dois pelo contrato (combinado com o PM).
- Syncro, Gerador e Formatador seguem a mesma estrutura quando forem mexidos; não muda nada neles agora.
