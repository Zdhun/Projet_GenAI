"""Évaluation des niveaux sur le jeu de test figé (eval/cases.jsonl).

    python eval/eval.py run --levels 0 1 2 3 --trials 1   # interroge les niveaux, ajoute les essais à results.csv
    python eval/eval.py report                            # recalcule tous les chiffres depuis results.csv
    python eval/eval.py report --run 20261130-1700        # … pour une campagne donnée (par défaut : la dernière)

`run` ajoute une ligne par essai (niveau × cas × essai) à eval/results.csv, avec la date, la graine,
le modèle et le commit git : chaque chiffre du rapport est recalculable par `report`, sans rappeler le LLM.
Le coût se calcule depuis les tokens enregistrés et les prix par million de tokens, en dollars :
dans .env (LLM_PRICE_INPUT_PER_MTOK, LLM_PRICE_OUTPUT_PER_MTOK) ou en option de `report`
(--price-in, --price-out). Les prix peuvent donc être ajoutés après la campagne, sans la relancer.
"""

from __future__ import annotations

import argparse
import csv
import os
import statistics
import subprocess
import sys
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from assistant.config import REPO_ROOT, LLMSettings, RetrievalSettings
from assistant.evaluation import load_cases, score_case

EVAL_DIR = Path(__file__).resolve().parent
CASES_FILE = EVAL_DIR / "cases.jsonl"
RESULTS_FILE = EVAL_DIR / "results.csv"
REPORT_FILE = EVAL_DIR / "resultats.md"

COLUMNS = [
    "run_id", "date", "git_commit", "level", "case_id", "type", "comportement_attendu", "trial",
    "seed", "provider", "model", "retrieval_mode", "k",
    "correct", "abstained", "clarification",
    "recall", "n_sources", "n_sources_found",
    "citations", "invalid_citations", "citations_valid", "citations_on_expected_doc", "faithful",
    "prompt_tokens", "completion_tokens", "latency_ms", "retrieval_ms", "cost_usd",
    "error", "question", "answer",
]
TYPES = [("document", "réponse dans les documents"), ("multi_etapes", "multi-étapes"),
         ("sans_reponse", "sans réponse"), ("ambigu", "ambigus")]
# Chaque niveau est comparé à celui dont il dérive : le niveau 3 étend le niveau 1 (même recherche,
# même prompt, plus une recherche corrective après une abstention), pas le niveau 2.
BASE_LEVEL = {1: 0, 2: 1, 3: 1}
LEVEL_NAMES = {
    0: "Niveau 0 · LLM seul",
    1: "Niveau 1 · RAG",
    2: "Niveau 2 · Agent outillé",
    3: "Niveau 3 · RAG correctif",
}


# --------------------------------------------------------------------------- run

def _git_commit() -> str:
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO_ROOT,
                             capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain"], cwd=REPO_ROOT,
                               capture_output=True, text=True).stdout.strip()
        return sha + ("+modifs" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return "inconnu"


def _price(name: str) -> float | None:
    value = os.getenv(name, "").strip()
    return float(value) if value else None


def _fmt_bool(value) -> str:
    return "" if value is None else str(int(bool(value)))


def _fmt_float(value) -> str:
    return "" if value is None else f"{value:.4f}"


def cmd_run(args: argparse.Namespace) -> None:
    from assistant.levels import Level0, Level1, Level2, Level3
    from assistant.llm import OpenAICompatibleLLM
    from assistant.rag.retriever import Retriever

    cases = load_cases(CASES_FILE)
    if args.cases:
        wanted = set(args.cases)
        cases = [c for c in cases if c["id"] in wanted]
    settings = LLMSettings.from_env()
    llm = OpenAICompatibleLLM(settings)
    retriever = Retriever.from_corpus() if any(level >= 1 for level in args.levels) else None
    passage_texts = {c.id: c.text for c in retriever.chunks} if retriever else {}

    systems = {}
    for level in sorted(set(args.levels)):
        if level == 0:
            systems[0] = Level0(llm)
        elif level == 1:
            systems[1] = Level1(llm, retriever, k=args.k, mode=args.mode)
        elif level == 2:
            systems[2] = Level2(llm, retriever)
        elif level == 3:
            systems[3] = Level3(llm, retriever, k=args.k, mode=args.mode)
        else:
            raise ValueError(f"Niveau non supporté : {level}")

    price_in, price_out = _price("LLM_PRICE_INPUT_PER_MTOK"), _price("LLM_PRICE_OUTPUT_PER_MTOK")
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
    commit = _git_commit()
    new_file = not RESULTS_FILE.exists()
    total = len(args.levels) * len(cases) * args.trials
    done = 0
    started = time.perf_counter()

    with RESULTS_FILE.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        if new_file:
            writer.writeheader()
        for level in args.levels:
            system = systems[level]
            for case in cases:
                for trial in range(1, args.trials + 1):
                    row = {
                        "run_id": run_id, "date": datetime.now().isoformat(timespec="seconds"),
                        "git_commit": commit, "level": level, "case_id": case["id"],
                        "type": case["type"], "comportement_attendu": case["comportement_attendu"],
                        "trial": trial, "seed": settings.seed if settings.seed is not None else "",
                        "provider": settings.provider, "model": settings.model,
                        "retrieval_mode": args.mode if level >= 1 else "",
                        "k": args.k if level >= 1 else "", "question": case["question"],
                    }
                    try:
                        answer = system.answer(case["question"]).to_dict()
                        score = score_case(case, answer, passage_texts)
                        cost = None
                        if price_in is not None and price_out is not None:
                            cost = (answer["prompt_tokens"] * price_in
                                    + answer["completion_tokens"] * price_out) / 1_000_000
                        row.update({
                            "model": answer["model"] or settings.model,
                            "correct": _fmt_bool(score.correct),
                            "abstained": _fmt_bool(answer["abstained"]),
                            "clarification": _fmt_bool(answer["clarification"]),
                            "recall": _fmt_float(score.recall),
                            "n_sources": score.n_sources, "n_sources_found": score.n_sources_found,
                            "citations": "|".join(answer["citations"]),
                            "invalid_citations": "|".join(map(str, answer["invalid_citations"])),
                            "citations_valid": _fmt_bool(score.citations_valid),
                            "citations_on_expected_doc": _fmt_float(score.citations_on_expected_doc),
                            "faithful": _fmt_bool(score.faithful),
                            "prompt_tokens": answer["prompt_tokens"],
                            "completion_tokens": answer["completion_tokens"],
                            "latency_ms": f"{answer['latency_ms']:.0f}",
                            "retrieval_ms": f"{answer['retrieval_ms']:.0f}",
                            "cost_usd": _fmt_float(cost),
                            "answer": answer["text"],
                        })
                    except Exception as err:  # un échec d'appel est noté, pas fatal
                        row.update({"correct": "0", "error": f"{type(err).__name__}: {err}"})
                    writer.writerow(row)
                    fh.flush()
                    done += 1
                    mark = "ok" if row.get("correct") == "1" else ("ERREUR" if row.get("error") else "faux")
                    print(f"[{done}/{total}] niveau {level} {case['id']} essai {trial} : {mark}", flush=True)

    print(f"\nCampagne {run_id} : {done} essais en {time.perf_counter() - started:.0f} s -> {RESULTS_FILE}")
    print(f"Rapport : python eval/eval.py report --run {run_id}")


# ------------------------------------------------------------------------ report

def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def _pct(value: float | None) -> str:
    return "—" if value is None else f"{value * 100:.0f} %"


def _ratio(rows: list[dict], key: str = "correct") -> str:
    vals = [r[key] == "1" for r in rows if r[key] != ""]
    if not vals:
        return "—"
    return f"{sum(vals)}/{len(vals)} ({sum(vals) / len(vals) * 100:.0f} %)"


def _case_success(rows: list[dict]) -> dict[str, bool]:
    """Réussite d'un cas = réussi à tous ses essais (pass^k ; avec 1 essai, simple réussite)."""
    by_case: dict[str, list[bool]] = defaultdict(list)
    for r in rows:
        by_case[r["case_id"]].append(r["correct"] == "1")
    return {case: all(v) for case, v in by_case.items()}


def _cost(r: dict, prices: tuple[float, float] | None) -> float | None:
    if prices is not None and r["prompt_tokens"] != "":
        return (int(r["prompt_tokens"]) * prices[0] + int(r["completion_tokens"] or 0) * prices[1]) / 1_000_000
    return float(r["cost_usd"]) if r["cost_usd"] else None


def build_report(rows: list[dict], run_id: str, prices: tuple[float, float] | None = None) -> str:
    levels = sorted({int(r["level"]) for r in rows})
    by_level = {lvl: [r for r in rows if int(r["level"]) == lvl] for lvl in levels}
    trials = max(int(r["trial"]) for r in rows)
    first = rows[0]
    mode = next((r["retrieval_mode"] for r in rows if r["retrieval_mode"]), "—")
    lines = [
        f"# Résultats de la campagne {run_id}",
        "",
        f"Modèle : `{first['model']}` ({first['provider']}) · commit `{first['git_commit']}` · "
        f"{trials} essai(s) par cas · recherche du niveau 1 : {mode}, "
        f"k = {next((r['k'] for r in rows if r['k']), '—')}",
        "",
        "Exactitude notée automatiquement (éléments clés, abstention, demande de précision) : voir eval/README.md.",
        "",
    ]

    header = "| Mesure | " + " | ".join(LEVEL_NAMES.get(l, f"Niveau {l}") for l in levels) + " |"
    lines += [header, "|---" * (len(levels) + 1) + "|"]

    def row(label: str, fn) -> None:
        lines.append(f"| {label} | " + " | ".join(fn(by_level[l]) for l in levels) + " |")

    row("**Exactitude, tous cas**", lambda rs: _ratio(rs))
    for t, label in TYPES:
        row(f"— {label}", lambda rs, t=t: _ratio([r for r in rs if r["type"] == t]))
    row("Fausses abstentions (cas à réponse)",
        lambda rs: _ratio([r for r in rs if r["comportement_attendu"] == "repondre" and not r["error"]], "abstained"))
    row("Recall@k des passages", lambda rs: _pct(_mean([float(r["recall"]) for r in rs if r["recall"]])))
    row("Citations valides (cas répondus)", lambda rs: _ratio(rs, "citations_valid"))
    row("Citations sur une fiche attendue",
        lambda rs: _pct(_mean([float(r["citations_on_expected_doc"]) for r in rs if r["citations_on_expected_doc"]])))
    row("Fidélité aux passages cités (cas documents)", lambda rs: _ratio(rs, "faithful"))
    if trials > 1:
        row(f"pass^{trials} (réussi aux {trials} essais)",
            lambda rs: (lambda s: f"{sum(s.values())}/{len(s)}")(_case_success(rs)))
    row("Tokens par demande (entrée + sortie)", lambda rs: (
        f"{statistics.mean(int(r['prompt_tokens'] or 0) for r in rs):.0f} + "
        f"{statistics.mean(int(r['completion_tokens'] or 0) for r in rs):.0f}"))
    row("Latence moyenne / médiane", lambda rs: (
            (lambda v: f"{statistics.mean(v) / 1000:.1f} s / {statistics.median(v) / 1000:.1f} s")(
                [float(r["latency_ms"]) for r in rs if r["latency_ms"]]
            )
            if any(r["latency_ms"] for r in rs)
            else "—"
        ))
    def cost(rs: list[dict]) -> str:
        values = [c for c in (_cost(r, prices) for r in rs) if c is not None]
        if not values:
            return "non renseigné"
        return f"{sum(values):.4f} $ ({sum(values) / len(values) * 1000:.3f} $ / 1 000 demandes)"

    row("Coût total" if trials == 1 else f"Coût total ({trials} essais)", cost)
    row("Appels en erreur", lambda rs: str(sum(1 for r in rs if r["error"])))

    if prices is not None:
        lines += ["", f"Prix utilisés pour le coût : {prices[0]} $ (entrée) et {prices[1]} $ (sortie) "
                      "par million de tokens."]
    if trials > 1:
        lines += ["", f"Exactitude et autres taux : sur tous les essais. pass^{trials} et comparaisons cas "
                      f"par cas : un cas compte comme réussi s'il l'est à ses {trials} essais."]

    # Comparaison cas par cas : chaque niveau contre celui dont il dérive
    pairs = [(BASE_LEVEL[b], b) for b in levels if BASE_LEVEL.get(b) in levels]
    for a, b in pairs:
        sa, sb = _case_success(by_level[a]), _case_success(by_level[b])
        common = sorted(set(sa) & set(sb))
        better = [c for c in common if not sa[c] and sb[c]]
        worse = [c for c in common if sa[c] and not sb[c]]
        same = len(common) - len(better) - len(worse)
        lines += [
            "",
            f"## Cas par cas : niveau {a} → niveau {b}"
            + (" (le niveau 3 étend le niveau 1)" if (a, b) == (1, 3) else ""),
            "",
            f"- améliorés : {len(better)} ({', '.join(better) or '—'})",
            f"- dégradés : {len(worse)} ({', '.join(worse) or '—'})",
            f"- inchangés : {same}",
        ]

    # Échecs, pour l'analyse d'erreurs (5 commentées par niveau dans le rapport)
    for lvl in levels:
        failed = [r for r in by_level[lvl] if r["correct"] != "1"]
        lines += ["", f"## Échecs — {LEVEL_NAMES.get(lvl, f'Niveau {lvl}')} ({len(failed)})", ""]
        for r in failed:
            got = (r["error"] or r["answer"]).replace("\n", " ")
            extra = f" · rappel {float(r['recall']) * 100:.0f} %" if r["recall"] else ""
            lines.append(
                f"- **{r['case_id']}** (essai {r['trial']}, attendu : {r['comportement_attendu']}{extra}) — "
                f"{r['question']}\n  → {got[:300]}{'…' if len(got) > 300 else ''}"
            )
    return "\n".join(lines) + "\n"


def cmd_report(args: argparse.Namespace) -> None:
    if not RESULTS_FILE.exists():
        sys.exit("Aucun résultat : lance d'abord `python eval/eval.py run`.")
    with RESULTS_FILE.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    run_ids = sorted({r["run_id"] for r in rows})
    run_id = args.run or run_ids[-1]
    rows = [r for r in rows if r["run_id"] == run_id]
    if not rows:
        sys.exit(f"Campagne inconnue : {run_id}. Disponibles : {', '.join(run_ids)}")
    price_in = args.price_in if args.price_in is not None else _price("LLM_PRICE_INPUT_PER_MTOK")
    price_out = args.price_out if args.price_out is not None else _price("LLM_PRICE_OUTPUT_PER_MTOK")
    prices = (price_in, price_out) if price_in is not None and price_out is not None else None
    report = build_report(rows, run_id, prices)
    REPORT_FILE.write_text(report, encoding="utf-8")
    print(report)
    print(f"(écrit dans {REPORT_FILE})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("run", help="interroger les niveaux et enregistrer les essais")
    p.add_argument("--levels", type=int, nargs="+", default=[0, 1], choices=[0, 1, 2, 3])
    p.add_argument("--trials", type=int, default=1, help="essais par cas (3 pour pass^3)")
    p.add_argument("--cases", nargs="*", help="identifiants de cas (par défaut : les 40)")
    p.add_argument("--mode", choices=["bm25", "dense", "hybrid"], default="hybrid")
    p.add_argument("-k", type=int, default=RetrievalSettings().top_k)
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("report", help="recalculer les chiffres depuis results.csv")
    p.add_argument("--run", help="identifiant de campagne (par défaut : la dernière)")
    p.add_argument("--price-in", type=float, help="prix des tokens d'entrée, $ par million")
    p.add_argument("--price-out", type=float, help="prix des tokens de sortie, $ par million")
    p.set_defaults(func=cmd_report)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()