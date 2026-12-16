# [14]. Vizzo x Checklist dentro do Vizzo

## Pedido
Checklist dentro do Vizzo para orientar e registrar os itens conferidos durante a verificação. A janela parte da base de checklists já desenvolvida em HTML, e os dados devem servir para análise.

## Falta saber
- Onde está a base dos checklists em HTML (pasta na rede ou repositório) e se há um checklist por disciplina/tipo de documento.

## Proposta
1. Modelo do checklist como dado versionado: `data/checklists/<disciplina>.json` (itens, seções, obrigatoriedade), convertido da base HTML.
2. Respostas no banco: `db_checklists.json` na pasta de dados, por obra/disciplina/documento/revisão, com quem conferiu e quando. Gravação por `banco_json` (backup e troca atômica).
3. Núcleo `checklist.py`: carregar modelo, registrar resposta, % concluído, pendências. Item marcado como "não conforme" pode gerar uma issue ligada.
4. Interface: painel lateral no visualizador (aba ao lado de Descrição/Comentários) ou janela HTML. Se a decisão 0002 (front web) for aceita, este é um bom primeiro candidato a tela em HTML, reaproveitando a base que já existe.
5. Dashboard: % de itens conferidos por obra/disciplina.

## Como testar
Núcleo: modelo de exemplo em `tests/`, respostas em pasta temporária, cálculo de % e pendências.
