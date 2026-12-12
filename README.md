# phiz-lab

Um servidor MCP pequeno, feito para estudar uma pergunta de produto: **como um mini app dentro de um super app pode ser chamado por um agente de IA sem colocar o dinheiro do usuário em risco?**

A resposta que este laboratório testa é simples: cada ação de um mini app declara o seu **efeito** (leitura, escrita ou dinheiro) e se **pede confirmação humana**. Com isso escrito num contrato, dá para validar automaticamente se um mini app está pronto para ser exposto a agentes.

> Projeto pessoal de estudo. Os dados são fictícios e não há relação com nenhuma empresa.

## O que tem aqui

| Ferramenta | Efeito | O que faz |
|---|---|---|
| `custo_pix` | leitura | Mostra quanto uma tarifa fixa pesa, em %, sobre um Pix de determinado valor. |
| `listar_servicos` | leitura | Lista as ações do catálogo de mini apps, com filtro por efeito. |
| `validar_spec` | leitura | Valida a spec de um mini app contra o contrato e avisa quando uma ação mexe com dinheiro sem pedir confirmação. |

Recurso: `phiz-lab://schema` devolve o JSON Schema do contrato.

Nenhuma ferramenta move dinheiro. O catálogo tem um único mini app de exemplo, o Balcão da Padaria.

## Como rodar

Precisa de Python 3.10 ou mais novo.

```bash
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
python eval_basico.py
```

O eval sobe o servidor de verdade, chama as ferramentas e confere 6 casos. Saída esperada:

```text
PASSOU - Pix de R$ 10 pesa 9,9%
PASSOU - Pix de R$ 500 pesa 0,2%
PASSOU - valor zero vira erro
PASSOU - só ação de dinheiro, com confirmação
PASSOU - avisa dinheiro sem confirmação
PASSOU - JSON quebrado vira erro
6/6
```

## Usar no Claude Desktop

Em Configurações, Desenvolvedor, Editar configuração, adicione o servidor (troque o caminho pelo da sua máquina):

```json
{
  "mcpServers": {
    "phiz-lab": {
      "command": "python",
      "args": ["C:\\caminho\\para\\phiz-lab\\server.py"]
    }
  }
}
```

Feche e abra o app de novo. Perguntas para testar:

- "Quanto pesa uma tarifa de R$ 0,99 num Pix de R$ 25?"
- "Quais ações do catálogo mexem com dinheiro?"
- "Valide esta spec:" e cole o conteúdo de `exemplos/spec_ruim.json`.

## O contrato

Uma spec de mini app tem `id`, `nome`, `beneficio` e uma lista de `acoes`. Cada ação precisa dizer:

- `efeito`: `leitura`, `escrita` ou `dinheiro`
- `pede_confirmacao`: se uma pessoa precisa aprovar antes
- `entrada`: o formato do que a ação recebe

A regra de segurança que o validador aplica: **ação de dinheiro sem confirmação humana gera aviso**, mesmo quando a spec é válida no formato. Veja `exemplos/spec_boa.json` e `exemplos/spec_ruim.json`.

A especificação completa, com requisitos e critérios de aceite, está em [SPEC.md](SPEC.md).

## Como foi feito

Escrito com spec-driven development: primeiro a spec e os critérios de aceite, depois o código, depois o eval que prova cada critério. Construído com ajuda do Claude.

## Licença

MIT
