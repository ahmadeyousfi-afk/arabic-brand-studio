# Running a hierarchical agent team (without paying for 60 agents)

A real setup had ~60 *roles* (council, independent quality control, 11 departments with supervisors, staff and workers). The lesson that made it affordable: **roles are job cards, not 60 running agents.** The hierarchy defines responsibility and review; execution is one agent per task.

## Shape
```
Owner
├─ Advisory council (4 seats, big decisions only)
├─ Independent quality control (4, reports to the owner, copy to the manager)
└─ Executive manager (the main chat agent)
   ├─ Efficiency lead (tokens and models)
   └─ Departments: each = supervisor + staff + workers
```
Typical departments for a small trading business: accounting · documents/scanning/contracts · inventory · web portal · online store · content · design/video · social · secretary/follow-ups · exhibitions/events · procurement/shipping.

## Operating rules
1. **Size ladder.** Small (a question, one read, one edit) = the manager does it directly. Medium = one agent. Large = one supervisor agent wearing several cards of its department in turn. Never layer agent on agent.
2. **Escalation.** worker → staff → supervisor → quality → manager → owner. Work moves up only on failure or when a decision is needed, and only **one model tier at a time**.
3. **Quality gate is mandatory** for: any final financial figure, publishing, live edits to a site/store, contracts. Everything else gets a 10–20% sample. The reviewer doesn't edit; it accepts, rejects, or accepts with conditions. If the manager overrides a rejection, the override is written to the owner.
4. **Council is summoned rarely**: new event feasibility, spending ceilings, big contracts, structural change. One call answers all four seats; the owner decides.
5. **Overlap boundaries.** One role collects (daily event cash), another records and computes profit. One role reads invoices, another links them to expenses. One role *enters* data after approval; the accountant role is read-only.
6. **Owner's standing rules apply to every card** (no publish/send/pay/delete/live-edit without approval; messaging apps read-only).
7. **Every card states its deliverable and its limit.** An agent reads only its department file and what the card points to.

## Daily roster (what actually ran)
Eight roles were enough day to day: manager (direct, no agent) · accountant (mid model) · web developer (mid, deploy only with approval) · quality reviewer (mid, before any final number or publish) · document reader (the free local reader first) · financial council (top model, big decisions only) · content+design (mid) · secretary (small model: archive and summarise follow-ups). The other ~50 role cards stayed on disk, unloaded.

## Launch template
```
Agent(type=<easy|normal|hard by the card's model>,
prompt="You are <code> <title>. Read only <dept file> and what it links to.
Goal: ... Output goes to: ... Standing rules: no publish/send/pay/delete/live edits without owner approval.
Report as: done / files / needs owner / blocked / next (max 30 lines).")
```

## Cost rules that came with it
No agent for a question or a single number · one saved restore of live data for testing · cap each agent report at 30 lines · test on real data copy first · don't announce a financial figure before its definition is settled.
