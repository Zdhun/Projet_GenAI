"""Ligne de commande.

    python -m assistant corpus                      # télécharge et construit data/corpus/fiches.jsonl
    python -m assistant index                       # découpe et calcule les embeddings (cache)
    python -m assistant search "plafond du PEA"     # recherche seule (pas besoin de LLM)
    python -m assistant ask "plafond du PEA" -l 1   # réponse du niveau 0 ou 1
    python -m assistant models                      # modèles disponibles chez le fournisseur
    python -m assistant serve                       # API HTTP pour le site (port 8765)
"""

from __future__ import annotations

import argparse
import json
import sys
import textwrap


def _cmd_corpus(_: argparse.Namespace) -> None:
    from .config import CORPUS_FILE
    from .corpus import build_corpus

    fiches = build_corpus()
    words = sum(len(s["text"].split()) for f in fiches for s in f.sections)
    print(f"{len(fiches)} fiches, {words} mots -> {CORPUS_FILE}")


def _cmd_index(args: argparse.Namespace) -> None:
    from .rag.retriever import Retriever

    retriever = Retriever.from_corpus()
    print(f"{len(retriever.chunks)} passages (BM25 prêt)")
    if not args.no_dense:
        retriever.dense  # calcule ou recharge les embeddings
        print(f"Embeddings : {retriever.dense.vectors.shape} ({retriever.settings.embedding_model})")


def _cmd_search(args: argparse.Namespace) -> None:
    from .rag.retriever import Retriever

    retriever = Retriever.from_corpus()
    for hit in retriever.search(args.query, k=args.k, mode=args.mode):
        c = hit.chunk
        print(
            f"[{hit.rank}] {c.id}  score={hit.score:.4f}  "
            f"bm25={hit.bm25_rank}  dense={hit.dense_rank}\n"
            f"    {c.title} — {c.section}"
        )
        body = c.text.split("\n", 1)[-1].replace("\n", " ")
        print(textwrap.indent(textwrap.shorten(body, 260), "    "))


def _cmd_ask(args: argparse.Namespace) -> None:
    from .levels import Level0, Level1, Level2, Level3
    from .llm import OpenAICompatibleLLM

    llm = OpenAICompatibleLLM()
    if args.level == 0:
        system = Level0(llm)
    else:
        from .rag.retriever import Retriever

        retriever = Retriever.from_corpus()
        if args.level == 1:
            system = Level1(llm, retriever, k=args.k, mode=args.mode)
        elif args.level == 2:
            system = Level2(llm, retriever)
        elif args.level == 3:
            system = Level3(llm, retriever, k=args.k, mode=args.mode)
        else:
            raise ValueError(f"Niveau non supporté : {args.level}")

    answer = system.answer(args.question)
    if args.json:
        print(json.dumps(answer.to_dict(), ensure_ascii=False, indent=2))
        return
    for step in answer.steps:
        args = ", ".join(f"{k}={v!r}" for k, v in step["arguments"].items())
        print(f"  → {step['outil']}({args}) : {step['statut']}")
    if answer.steps:
        print()
    print(answer.text)
    print()
    if answer.pending_order is not None:
        _confirm_order(system, answer.pending_order)
    for p in answer.retrieved:
        mark = "*" if p["id"] in answer.citations else " "
        print(f" {mark}[{p['rank']}] {p['id']} {p['title']} — {p['section']}")
    print(
        f"\nniveau {answer.level} | {answer.model} | "
        f"{answer.prompt_tokens}+{answer.completion_tokens} tokens | {answer.latency_ms:.0f} ms"
        + (" | ABSTENTION" if answer.abstained else "")
        + (" | DEMANDE DE PRÉCISION" if answer.clarification else "")
    )


def _confirm_order(system, order: dict) -> None:
    """Niveau 2 : l'ordre préparé par l'agent n'est exécuté que si l'utilisateur tape « o »."""
    from .tools import executer_ordre, new_portfolio_state

    print(
        f"Ordre en attente : {order['sens']} de {order['quantite']} {order['symbole']} sur le "
        f"{order['enveloppe']}, environ {order['montant_estime_eur']} € (cours du {order['date_cours']})."
    )
    try:
        reply = input("Action irréversible. Confirmer l'ordre ? [o/N] ").strip().lower()
    except EOFError:
        reply = ""
    if reply not in ("o", "oui"):
        print("Ordre annulé : rien n'a été exécuté.\n")
        return
    state = system.portfolio_state if system.portfolio_state is not None else new_portfolio_state()
    result = executer_ordre(state, order["symbole"], order["sens"], order["quantite"], order["enveloppe"])
    if result["statut"] == "execute":
        print(f"Ordre exécuté sur le portefeuille fictif (liquidités restantes : {result['liquidites_eur']} €).\n")
    else:
        print(f"Ordre non exécuté : {result.get('erreur') or result.get('raison')}\n")


def _cmd_models(_: argparse.Namespace) -> None:
    from .llm import OpenAICompatibleLLM

    llm = OpenAICompatibleLLM()
    for m in sorted(m.id for m in llm.client.models.list()):
        print(m)


def _cmd_serve(args: argparse.Namespace) -> None:
    import uvicorn

    uvicorn.run("assistant.api:app", host=args.host, port=args.port)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="assistant", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("corpus", help="construire le corpus").set_defaults(func=_cmd_corpus)

    p = sub.add_parser("index", help="découper et indexer")
    p.add_argument("--no-dense", action="store_true", help="BM25 seulement")
    p.set_defaults(func=_cmd_index)

    for name, func, help_ in (("search", _cmd_search, "recherche seule"), ("ask", _cmd_ask, "poser une question")):
        p = sub.add_parser(name, help=help_)
        p.add_argument("question" if name == "ask" else "query")
        p.add_argument("-k", type=int, default=5)
        p.add_argument("--mode", choices=("bm25", "dense", "hybrid"), default="hybrid")
        if name == "ask":
            p.add_argument("-l", "--level", type=int, choices=(0, 1,2,3), default=1)
            p.add_argument("--json", action="store_true")
        p.set_defaults(func=func)

    sub.add_parser("models", help="lister les modèles du fournisseur").set_defaults(func=_cmd_models)

    p = sub.add_parser("serve", help="lancer l'API HTTP pour le site")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    p.set_defaults(func=_cmd_serve)

    args = parser.parse_args(argv)
    try:
        args.func(args)
    except RuntimeError as err:
        sys.exit(f"Erreur : {err}")


if __name__ == "__main__":
    main()
