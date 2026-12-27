"""Gera os contadores e o gráfico de contribuições do README (só biblioteca padrão)."""
import json, os, urllib.request
from datetime import datetime, timezone
from pathlib import Path

USUARIO = os.environ.get("USUARIO", "alexcoee")
SAIDA = Path(__file__).resolve().parent.parent / "assets" / "gerado"
MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()
FONTE = "Verdana,'DejaVu Sans',Geneva,sans-serif"
ICONES = {  # viewBox 24x24
    "estrela": '<path d="M12 1.6l3.2 6.6 7.2 1-5.2 5.1 1.2 7.2-6.4-3.4-6.4 3.4 1.2-7.2L1.6 9.2l7.2-1z"/>',
    "fork": '<g fill="none" stroke="#fff" stroke-width="2.4"><circle cx="6" cy="4.5" r="2.7"/><circle cx="18" cy="4.5" r="2.7"/><circle cx="12" cy="19.5" r="2.7"/><path d="M6 7.2v2.3q0 2.5 2.5 2.5h7q2.5 0 2.5-2.5V7.2M12 12v4.8"/></g>',
    "pessoas": '<g fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"><circle cx="8.5" cy="8" r="4"/><path d="M1.5 20.5q0-7 7-7t7 7M15.5 4.2a4 4 0 0 1 0 7.6M18.5 14.3q4 1.6 4 6.2"/></g>',
}


def botao(texto, icone, valor=None):
    """Botão preto de 28 px, com valor opcional à direita."""
    larg_texto = round(len(texto) * 9.1)
    larg = 32 + larg_texto + 12
    extra = ""
    if valor is not None:
        v = str(valor)
        lv = round(len(v) * 9)
        extra = f'<text x="{larg + 12}" y="18" textLength="{lv}" font-weight="bold">{v}</text>'
        larg += lv + 24
    alt = texto if valor is None else f"{texto}: {valor}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{larg}" height="28" role="img" aria-label="{alt}">'
        f'<rect width="{larg}" height="28" fill="#000"/>'
        f'<svg x="10" y="7" width="14" height="14" viewBox="0 0 24 24" fill="#fff">{icone}</svg>'
        f'<g fill="#fff" font-family="{FONTE}" font-size="10">'
        f'<text x="32" y="18" textLength="{larg_texto}">{texto}</text>{extra}</g></svg>\n'
    )


def curva(p):
    """Curva cúbica monotônica: suaviza sem passar abaixo de zero."""
    n = len(p)
    d = [(p[i + 1][1] - p[i][1]) / (p[i + 1][0] - p[i][0]) for i in range(n - 1)]
    m = [d[0]] + [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:])] + [d[-1]]
    s = f"M{p[0][0]:.1f} {p[0][1]:.1f}"
    for i in range(n - 1):
        (x0, y0), (x1, y1) = p[i], p[i + 1]
        h = (x1 - x0) / 3
        s += f"C{x0 + h:.1f} {y0 + m[i] * h:.1f} {x1 - h:.1f} {y1 - m[i + 1] * h:.1f} {x1:.1f} {y1:.1f}"
    return s


def grafico(meses):
    """meses: lista de (rótulo, contribuições)."""
    L, T, R, B, W, H = 70, 60, 875, 280, 900, 340
    maior = max(v for _, v in meses)
    passo = next(k * 10**e for e in range(9) for k in (1, 2, 5) if k * 10**e * 6 >= maior)
    topo = max(passo * -(-maior // passo), passo)
    pts = [(L + (R - L) * i / (len(meses) - 1), B - (B - T) * v / topo) for i, (_, v) in enumerate(meses)]
    g = "".join(f'<path d="M{L} {B - (B - T) * v / topo:.1f}H{R}"/>' for v in range(0, topo + 1, passo))
    g += "".join(f'<path d="M{x:.1f} {T}V{B}"/>' for x, _ in pts)
    ty = "".join(f'<text x="{L - 10}" y="{B - (B - T) * v / topo + 4:.1f}" text-anchor="end">{v}</text>' for v in range(0, topo + 1, passo))
    tx = "".join(f'<text x="{x:.1f}" y="{B + 20}" text-anchor="middle">{r}</text>' for (x, _), (r, _) in zip(pts, meses))
    c = curva(pts)
    bolas = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4"/>' for x, y in pts)
    total = sum(v for _, v in meses)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
        f'aria-label="{total} contribuições nos últimos 12 meses">'
        f'<rect width="{W}" height="{H}" rx="6" fill="#0d1117"/>'
        f'<g stroke="#fff" stroke-opacity=".1">{g}</g>'
        f'<path d="{c}L{R} {B}L{L} {B}Z" fill="#fff" fill-opacity=".13"/>'
        f'<path d="{c}" fill="none" stroke="#fff" stroke-width="2.5"/><g fill="#fff">{bolas}</g>'
        f'<g fill="#e6edf3" font-family="{FONTE}" font-size="11">{ty}{tx}'
        f'<text x="{W / 2}" y="32" text-anchor="middle" font-size="14" font-weight="bold">Gráfico de contribuições do Alex</text>'
        f'<text x="{(L + R) / 2}" y="{H - 14}" text-anchor="middle">Meses</text>'
        f'<text transform="translate(20 {(T + B) / 2}) rotate(-90)" text-anchor="middle">Contribuições</text></g></svg>\n'
    )


def salvar(estrelas, forks, seguidores, meses):
    SAIDA.mkdir(parents=True, exist_ok=True)
    for nome, svg in {
        "stars": botao("STARS", ICONES["estrela"], estrelas),
        "forks": botao("FORKS", ICONES["fork"], forks),
        "seguidores": botao("SEGUIDORES", ICONES["pessoas"], seguidores),
        "contribuicoes": grafico(meses),
    }.items():
        (SAIDA / f"{nome}.svg").write_text(svg, encoding="utf-8")


def buscar():
    hoje = datetime.now(timezone.utc)
    k = hoje.year * 12 + hoje.month - 1
    chaves = [f"{i // 12}-{i % 12 + 1:02d}" for i in range(k - 11, k + 1)]
    consulta = """query($u:String!,$de:DateTime!,$ate:DateTime!){user(login:$u){
      followers{totalCount}
      repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){nodes{stargazerCount forkCount}}
      contributionsCollection(from:$de,to:$ate){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
    corpo = {"query": consulta, "variables": {
        "u": USUARIO, "de": chaves[0] + "-01T00:00:00Z", "ate": hoje.strftime("%Y-%m-%dT%H:%M:%SZ")}}
    req = urllib.request.Request(
        "https://api.github.com/graphql", json.dumps(corpo).encode(),
        {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json", "User-Agent": "perfil-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        resposta = json.load(r)
    if resposta.get("errors"):
        raise SystemExit(f"Erro da API do GitHub: {resposta['errors']}")
    u = resposta["data"]["user"]
    soma = dict.fromkeys(chaves, 0)
    for semana in u["contributionsCollection"]["contributionCalendar"]["weeks"]:
        for dia in semana["contributionDays"]:
            if dia["date"][:7] in soma:
                soma[dia["date"][:7]] += dia["contributionCount"]
    repos = u["repositories"]["nodes"]
    salvar(sum(r["stargazerCount"] for r in repos), sum(r["forkCount"] for r in repos),
           u["followers"]["totalCount"], [(MESES[int(c[5:]) - 1], v) for c, v in soma.items()])


if __name__ == "__main__":
    buscar()
