"""Mini eval com avaliador em código: roda o servidor de verdade e confere 6 casos."""
import asyncio, json, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SPEC_RUIM = {"id": "loja-x", "nome": "Loja X", "beneficio": "Pague a conta sem sair do chat.",
             "acoes": [{"nome": "pagar", "descricao": "Cobra um Pix do cliente.", "efeito": "dinheiro",
                        "pede_confirmacao": False, "entrada": {"type": "object"}}]}

async def chamar(s, nome, args):
    r = await s.call_tool(nome, args)
    if r.structured_content:
        return r.is_error, r.structured_content
    texto = r.content[0].text if r.content else ""
    try:
        return r.is_error, json.loads(texto)
    except json.JSONDecodeError:
        return r.is_error, {"texto": texto}

async def main():
    params = StdioServerParameters(command=sys.executable, args=["server.py"])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            casos = []
            err, out = await chamar(s, "custo_pix", {"valor_reais": 10})
            casos.append(("Pix de R$ 10 pesa 9,9%", not err and out["peso_percentual"] == 9.9))
            err, out = await chamar(s, "custo_pix", {"valor_reais": 500})
            casos.append(("Pix de R$ 500 pesa 0,2%", not err and out["peso_percentual"] == 0.2))
            err, _ = await chamar(s, "custo_pix", {"valor_reais": 0})
            casos.append(("valor zero vira erro", err))
            err, out = await chamar(s, "listar_servicos", {"efeito": "dinheiro"})
            casos.append(("só ação de dinheiro, com confirmação",
                          not err and len(out["result"]) == 1 and out["result"][0]["pede_confirmacao"] is True))
            err, out = await chamar(s, "validar_spec", {"spec_json": json.dumps(SPEC_RUIM)})
            casos.append(("avisa dinheiro sem confirmação", not err and out["valida"] and len(out["avisos"]) == 1))
            err, out = await chamar(s, "validar_spec", {"spec_json": "{nao e json"})
            casos.append(("JSON quebrado vira erro", err))
    for nome, ok in casos:
        print("PASSOU" if ok else "FALHOU", "-", nome)
    print(f"{sum(ok for _, ok in casos)}/{len(casos)}")
    sys.exit(0 if all(ok for _, ok in casos) else 1)

asyncio.run(main())
