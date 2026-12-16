"""Camada de dados do Cadari Vizzo, no formato da base comum dos programas
internos da Cadari (docs/base_de_dados.md).

- `contrato`: arquivos do Vizzo, onde ficam, formato e limites de campos.
- `banco_json`: leitura e gravação segura dos arquivos JSON na rede.
- `obras`: leitura do cadastro de obras (RELAÇÃO DE PROJETOS), entrada comum
  a vários programas.
- `migracao`: cópia do banco antigo para a base comum e atualização do
  ambiente de Testes a partir da Produção.
"""
