"""phiz-lab: MCP mínimo de estudo. Três ferramentas, nenhuma move dinheiro."""
import json

from jsonschema import Draft202012Validator
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

# Contrato de um mini app "chamável por agente": cada ação declara o efeito
# (leitura, escrita ou dinheiro) e se exige confirmação humana.
SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["id", "nome", "beneficio", "acoes"],
    "additionalProperties": False,
    "properties": {
        "id": {"type": "string", "pattern": "^[a-z0-9-]{3,40}$"},
        "nome": {"type": "string", "minLength": 2},
        "beneficio": {"type": "string", "minLength": 10},
        "abre_na_web": {"type": "boolean"},
        "permissoes": {"type": "array", "items": {"enum": ["contatos", "localizacao", "camera", "pix"]}},
        "acoes": {
            "type": "array", "minItems": 1,
            "items": {
                "type": "object", "additionalProperties": False,
                "required": ["nome", "descricao", "efeito", "pede_confirmacao", "entrada"],
                "properties": {
                    "nome": {"type": "string", "pattern": "^[a-z_]{3,40}$"},
                    "descricao": {"type": "string", "minLength": 10},
                    "efeito": {"enum": ["leitura", "escrita", "dinheiro"]},
                    "pede_confirmacao": {"type": "boolean"},
                    "entrada": {"type": "object"},
                },
            },
        },
    },
}

CATALOGO = [{
    "id": "balcao-da-padaria", "nome": "Balcão da Padaria",
    "beneficio": "Veja o cardápio do dia e encomende pelo chat.",
    "abre_na_web": True, "permissoes": ["pix"],
    "acoes": [
        {"nome": "ver_cardapio", "descricao": "Lista os itens do dia com preço.",
         "efeito": "leitura", "pede_confirmacao": False, "entrada": {"type": "object"}},
        {"nome": "fazer_encomenda", "descricao": "Registra uma encomenda sem cobrar.",
         "efeito": "escrita", "pede_confirmacao": True,
         "entrada": {"type": "object", "required": ["item", "quantidade"]}},
        {"nome": "pagar_com_pix", "descricao": "Gera a cobrança Pix da encomenda.",
         "efeito": "dinheiro", "pede_confirmacao": True,
         "entrada": {"type": "object", "required": ["encomenda_id"]}},
    ],
}]

mcp = MCPServer("phiz-lab")


@mcp.tool()
def custo_pix(valor_reais: float, tarifa_fixa_reais: float = 0.99) -> dict:
    """Mostra quanto uma tarifa fixa pesa, em %, sobre um Pix de determinado valor."""
    if valor_reais <= 0:
        raise ToolError("valor_reais precisa ser maior que zero.")
    peso = tarifa_fixa_reais / valor_reais * 100
    return {"valor_reais": valor_reais, "tarifa_fixa_reais": tarifa_fixa_reais,
            "peso_percentual": round(peso, 2)}


@mcp.tool()
def listar_servicos(efeito: str = "") -> list[dict]:
    """Lista as ações dos serviços do catálogo. Filtre por efeito: leitura, escrita ou dinheiro."""
    return [{"servico": s["id"], "acao": a["nome"], "efeito": a["efeito"],
             "pede_confirmacao": a["pede_confirmacao"], "descricao": a["descricao"]}
            for s in CATALOGO for a in s["acoes"] if not efeito or a["efeito"] == efeito]


@mcp.tool()
def validar_spec(spec_json: str) -> dict:
    """Valida a spec de um mini app (texto JSON) e avisa o que impede um agente de chamá-la com segurança."""
    try:
        spec = json.loads(spec_json)
    except json.JSONDecodeError as e:
        raise ToolError(f"JSON inválido: {e}")
    erros = [f"{'/'.join(map(str, e.path)) or '(raiz)'}: {e.message}"
             for e in Draft202012Validator(SCHEMA).iter_errors(spec)]
    avisos = [f"ação '{a.get('nome')}' mexe com dinheiro e não pede confirmação humana."
              for a in (spec.get("acoes", []) if isinstance(spec, dict) else [])
              if isinstance(a, dict) and a.get("efeito") == "dinheiro" and not a.get("pede_confirmacao")]
    return {"valida": not erros, "erros": erros, "avisos": avisos}


@mcp.resource("phiz-lab://schema")
def schema() -> str:
    """O JSON Schema de uma spec de mini app chamável por agente."""
    return json.dumps(SCHEMA, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    mcp.run()
