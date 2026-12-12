# Spec: phiz-lab

## Problema

Super apps estão abrindo seus mini apps para agentes de IA. Um agente que consegue chamar "pagar" tão facilmente quanto "ver cardápio" é um risco: basta uma instrução escondida numa mensagem para ele tentar mover dinheiro. Hoje não existe, no catálogo de exemplo, um jeito padronizado de saber quais ações são seguras para um agente chamar sozinho.

## Objetivo

Ter um contrato mínimo para mini apps "chamáveis por agente" e um servidor MCP que:

1. Mostra o catálogo de ações com o efeito de cada uma.
2. Valida se uma spec de mini app segue o contrato.
3. Aponta ações de dinheiro que não pedem confirmação humana.

## Fora de escopo

- Executar qualquer ação de verdade (encomendar, cobrar, pagar).
- Autenticação, usuários reais ou dados reais.
- Transporte HTTP. O servidor roda por STDIO, local.

## Requisitos

| Id | Requisito |
|---|---|
| R1 | Toda ação declara `efeito` (`leitura`, `escrita` ou `dinheiro`) e `pede_confirmacao`. |
| R2 | `validar_spec` recusa texto que não é JSON, com erro claro. |
| R3 | `validar_spec` lista cada violação do contrato com o caminho do campo. |
| R4 | `validar_spec` avisa quando uma ação de `dinheiro` tem `pede_confirmacao: false`, mesmo com a spec válida. |
| R5 | `listar_servicos` filtra por efeito. |
| R6 | `custo_pix` recusa valor zero ou negativo. |
| R7 | Nenhuma ferramenta do servidor move dinheiro. |

## Critérios de aceite

Cada critério é um caso do `eval_basico.py`, que roda o servidor de verdade por STDIO.

| Caso | Requisito | Esperado |
|---|---|---|
| Pix de R$ 10 com tarifa de R$ 0,99 | cálculo | peso de 9,9% |
| Pix de R$ 500 com tarifa de R$ 0,99 | cálculo | peso de 0,2% |
| Pix de R$ 0 | R6 | erro |
| Filtrar ações de dinheiro | R5, R1 | uma ação, com confirmação |
| Spec de loja que cobra sem confirmação | R4 | spec válida, com 1 aviso |
| Texto que não é JSON | R2 | erro |

Estado atual: 6 de 6.

## Riscos

A combinação perigosa para um agente é ter, ao mesmo tempo, acesso a dados privados, contato com conteúdo não confiável e um jeito de agir para fora (como pagar). Este laboratório ataca o terceiro ponto: torna visível, no contrato, toda ação que mexe com dinheiro, para que ela sempre passe por uma pessoa.

## Próximos passos

- Somar casos de eval escritos à mão (por exemplo, permissão desconhecida e id com letra maiúscula).
- Testar as ferramentas a partir de um cliente MCP real e registrar as respostas.
- Avaliar se `escrita` também deve exigir confirmação por padrão.
