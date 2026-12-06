from __future__ import annotations

from datetime import date


def format_deadlines(rows, today: date | None = None) -> list[str]:
    today = today or date.today()
    lines = []
    for r in rows:
        delta = (date.fromisoformat(r["due"]) - today).days
        when = "EN RETARD" if delta < 0 else "aujourd'hui" if delta == 0 else f"dans {delta} j"
        lines.append(f"- [{r['id']}] **{r['due']}** ({when}) — {r['description']}  \n  _{r['subject']}_")
    return lines


def build_digest(emails, deadlines, today: date | None = None) -> str:
    today = today or date.today()
    out = [f"# Digest mails — {today.isoformat()}", ""]
    out.append("## ⏰ Échéances")
    out += format_deadlines(deadlines, today) or ["_Rien d'urgent._"]
    out.append("")
    todo = [e for e in emails if e["action_required"] and not e["handled"]]
    out.append("## ✅ À traiter")
    out += [f"- (P{e['priority']}) **{e['subject']}** — {e['summary']}" for e in todo] or ["_Rien à faire._"]
    out.append("")
    out.append("## 📬 Tous les mails par catégorie")
    by_cat: dict[str, list] = {}
    for e in emails:
        by_cat.setdefault(e["category"], []).append(e)
    for cat in sorted(by_cat):
        out.append(f"### {cat} ({len(by_cat[cat])})")
        out += [f"- (P{e['priority']}) **{e['subject']}** — {e['summary']}" for e in by_cat[cat]]
        out.append("")
    return "\n".join(out)
