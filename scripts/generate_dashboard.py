"""Build an offline HTML dashboard from the verified pipeline evidence."""
import argparse
import base64
import html
import json
from pathlib import Path
from generate_report import evidence, REFERENCE, KEYS, LABELS

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

def esc(value):
    return html.escape(str(value), quote=True)

def img(name, alt):
    encoded = base64.b64encode((DOCS / name).read_bytes()).decode("ascii")
    return f'<img src="data:image/png;base64,{encoded}" alt="{esc(alt)}">'

def main(tests_passed=False):
    data, actual = evidence()
    matched = sum(actual[key] == REFERENCE[key] for key in KEYS)
    counts = data["cluster_counts"]
    n = data["points"]
    metrics = "".join(f'<article class="metric"><small>{esc(label)}</small><strong>{esc(actual[key])}{" km" if key=="distance_km" else ""}</strong><span>Referência: {esc(REFERENCE[key])}</span></article>' for key,label in zip(KEYS,LABELS))
    rows = "".join(f'<tr><td>{esc(label)}</td><td>{esc(REFERENCE[key])}</td><td>{esc(actual[key])}</td><td class="{"ok" if actual[key]==REFERENCE[key] else "warn"}">{"OK" if actual[key]==REFERENCE[key] else "Divergente"}</td></tr>' for key,label in zip(KEYS,LABELS))
    bars = "".join(f'<div class="barrow"><span>Cluster {esc(k)}</span><progress max="{n}" value="{v}"></progress><b>{v} ({v/n:.1%})</b></div>' for k,v in counts.items())
    versions = "".join(f'<tr><td>{esc(k)}</td><td>{esc(v)}</td></tr>' for k,v in {"Python":data["python"],**data["versions"]}.items())
    status = "Testes aprovados nesta execução" if tests_passed else "Testes não verificados por este script"
    content = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MLOps Pipeline | Resultados</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f1f5f9;color:#172536;font:15px/1.55 system-ui,sans-serif}}main{{max-width:1140px;margin:auto;padding:32px 20px}}header{{background:#102840;color:white;padding:30px;border-radius:16px}}h1{{margin:6px 0;font-size:clamp(1.6rem,4vw,2.7rem);line-height:1.2}}h2{{font-size:1.3rem;margin:0 0 14px}}p{{margin:8px 0 14px}}.eyebrow{{text-transform:uppercase;letter-spacing:.13em;font-size:12px;color:#b8d6f2}}.tag{{display:inline-block;background:#d1fae5;color:#065f46;border-radius:20px;padding:5px 12px;margin:8px 5px 0 0;font-weight:600}}.tag.neutral{{background:#dbeafe;color:#1e3a8a}}.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:12px;margin:20px 0}}.metric,.panel{{background:white;border:1px solid #dbe4ee;border-radius:12px;padding:20px}}.metric small,.metric span{{display:block;color:#526477}}.metric strong{{font-size:1.8rem;display:block;margin:6px 0}}.metric span{{font-size:12px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:16px;margin-bottom:16px}}.panel{{margin-bottom:16px}}.grid .panel{{margin:0}}img{{display:block;width:100%;height:auto}}.architecture img{{max-width:430px;margin:auto}}table{{width:100%;border-collapse:collapse}}th,td{{padding:8px;text-align:left;border-bottom:1px solid #e2e8f0;overflow-wrap:anywhere}}th{{background:#f1f5f9}}.ok{{color:#047857;font-weight:600}}.warn{{color:#b45309;font-weight:600}}.barrow{{display:grid;grid-template-columns:85px 1fr 105px;gap:10px;align-items:center;margin:12px 0}}progress{{width:100%;height:12px;accent-color:#2563eb}}a{{color:#1554ad}}.links{{display:flex;gap:14px;flex-wrap:wrap}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#f1f5f9;padding:15px;border-radius:8px}}footer{{color:#526477;text-align:center}}@media(max-width:420px){{main{{padding:12px}}.panel,.metric,header{{padding:14px}}.barrow{{grid-template-columns:70px 1fr 75px;font-size:12px}}th,td{{padding:5px;font-size:12px}}}}@media print{{body{{background:white}}.panel,.metric{{break-inside:avoid}}header{{background:white;color:black;border:1px solid #999}}.eyebrow{{color:#333}}}}
</style></head><body><main>
<header><div class="eyebrow">UTFPR · Especialização em Ciência de Dados</div><h1>Modularização de um pipeline de ML</h1><p>Clustering geográfico de regiões de entrega com KMeans.</p><span class="tag">{matched}/5 métricas coincidentes</span><span class="tag neutral">{esc(status)}</span><span class="tag neutral">{n} pontos</span></header>
<section class="metrics" aria-label="Métricas">{metrics}</section>
<div class="grid"><section class="panel"><h2>Clusters e centroides</h2>{img("clusters.png","Dispersão dos pontos, centroides e ponto de teste.")}<p>Coordenadas de teste: {esc(data['test_point'])}. Distância geodésica até o centroide do cluster {actual['cluster']}.</p></section><section class="panel"><h2>Avaliação Silhouette</h2>{img("silhouette.png","Distribuição dos coeficientes silhouette por cluster.")}<p>O coeficiente mede coesão e separação; não equivale a acurácia. A avaliação foi feita no conjunto de treino.</p></section></div>
<div class="grid"><section class="panel"><h2>Distribuição dos pontos</h2>{bars}</section><section class="panel"><h2>Validação com a referência</h2><table><thead><tr><th>Métrica</th><th>Referência</th><th>Obtido</th><th>Estado</th></tr></thead><tbody>{rows}</tbody></table></section></div>
<div class="grid"><section class="panel architecture"><h2>Arquitetura do pipeline</h2>{img("architecture.png","Fluxo de dados, treino, avaliação, predição e JSON.")}</section><section class="panel"><h2>Reprodutibilidade</h2><p>Geração: {esc(data["generated_at"])} (UTC)</p><table><tbody>{versions}</tbody></table><h3>Limitações</h3><p>Dados sintéticos e distância geodésica, não rodoviária. O exercício demonstra modularização e reprodutibilidade.</p></section></div>
<section class="panel"><h2>Arquitetura completa de MLOps</h2>{img("architecture-mlops.png","Fluxo completo: pipeline, evidências, testes, relatórios, dashboard, Docker e CI.")}</section>
<section class="panel"><h2>Resultado JSON</h2><pre>{esc(json.dumps(data["metrics"], indent=2, ensure_ascii=False))}</pre></section>
<section class="panel"><h2>Documentação e evidências</h2><p>Links relativos à estrutura do projeto; para consultar os ficheiros, abra o dashboard dentro de docs/.</p><div class="links"><a href="relatorio.pdf">Relatório PDF</a><a href="relatorio.docx">Relatório Word</a><a href="../notebooks/analysis.ipynb">Notebook</a><a href="../outputs/metrics.json">JSON</a><a href="../outputs/artifacts_manifest.json">Manifesto</a><a href="https://github.com/fvando/mlops-pipeline">GitHub</a></div></section>
<footer>Projeto académico MLOps · Dados sintéticos · Código baseado no template do exercício</footer></main></body></html>"""
    target = DOCS / "dashboard.html"
    target.write_text(content, encoding="utf-8")
    print("Dashboard gerado:", target)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tests-passed", action="store_true")
    main(parser.parse_args().tests_passed)
