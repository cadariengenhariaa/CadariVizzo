# 0001. Padrão de repositório

**Data:** 2026-12-16
**Situação:** aceita

## Contexto
O Vizzo cresceu com todos os módulos na raiz, versão só no instalador, endereços da rede fixos no código e telas misturadas com regras de negócio. Isso dificultava achar as coisas e testar sem a rede.

## Decisão
Seguir o padrão de repositórios da Cadari:

- código em `src/cadari_vizzo/`; telas só em `interface/`, que é o único lugar que importa tkinter (verificado por `tests/test_config.py`);
- versão única em `__version__`, mostrada no título da janela e passada ao instalador;
- endereços da rede no `config.json` da pasta de dados, com os valores atuais como padrão em `config.py`;
- pasta de dados trocável por `CADARI_VIZZO_PASTA_DADOS`, usada pelos testes e pela versão de diagnóstico;
- comandos em `scripts/` (`executar`, `testar`, `cobertura`, `gerar_executavel`, `limpar`).

## Exceções ao padrão
- **Python 3.14**, não 3.12: as versões fixadas das bibliotecas (numpy, Pillow, vtk, ifcopenshell) são as testadas em 3.14.
- **pytest**, não unittest: os testes já existentes usam fixtures do pytest. A conversão fica para uma tarefa própria, se o TI exigir.
- **Arquivos grandes** (`interface/ifc_viewer.py`, `interface/pdf_viewer.py`, `interface/componentes.py`, acima de 800 linhas) não foram divididos nesta mudança, que só reorganiza. Se a decisão 0002 (front em HTML) for aceita, eles são substituídos em vez de divididos.

## Consequências
Qualquer pessoa da equipe encontra código, testes e documentação no mesmo lugar dos outros programas internos. Testes rodam sem o drive Z:.
