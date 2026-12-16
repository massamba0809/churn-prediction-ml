import { Fragment, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router";
import { AnimatePresence, motion } from "motion/react";
import clsx from "clsx";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  ArrowDownWideNarrow,
  ArrowUpDown,
  BellRing,
  ChevronLeft,
  ChevronRight,
  CircleCheck,
  CircleDollarSign,
  CircleX,
  Crosshair,
  Download,
  Grid2x2,
  ListOrdered,
  Search,
  SlidersHorizontal,
  Target,
  TrendingDown,
  Wand2,
  ChartArea,
  ChartColumnStacked,
} from "lucide-react";
import { Page } from "../components/Shell";
import { AnimatedNumber, Card, CardHeader, FieldLabel, Kpi, RiskBadge, Skeleton, Slider } from "../components/ui";
import { SpotPortfolio } from "../illustrations";
import { api, type Portfolio, type PortfolioCustomer } from "../lib/api";
import { download, fmt, label, riskKey, toCsv } from "../lib/format";
import { useDebounced, useSettings } from "../lib/settings";

const PAGE_SIZE = 10;
type SortKey = "score" | "monthly" | "tenure";

const tooltipStyle = { borderRadius: 12, border: "1px solid #e2e8f0", fontSize: 12, boxShadow: "0 8px 24px -8px rgb(15 23 42 / 0.15)" };
const int = (v: number) => fmt.int(v);
const dec3 = (v: number) => fmt.dec(v, 3);

export function PortfolioPage() {
  const { model, threshold, setThreshold, ratio, setRatio } = useSettings();
  const [pf, setPf] = useState<Portfolio | null>(null);
  const t = useDebounced(threshold, 180);
  const r = useDebounced(ratio, 180);

  useEffect(() => {
    const ctrl = new AbortController();
    api.portfolio(model, t, r, ctrl.signal).then(setPf).catch(() => {});
    return () => ctrl.abort();
  }, [model, t, r]);

  return (
    <Page>
      {/* Règle de décision */}
      <Card className="overflow-hidden">
        <div className="grid items-center gap-6 bg-gradient-to-r from-brand-50/80 via-white to-white p-6 lg:grid-cols-[180px_1fr_1fr]">
          <SpotPortfolio className="hidden w-full lg:block" />
          <div>
            <FieldLabel
              hint={
                pf && (
                  <button
                    onClick={() => setThreshold(pf.optimal_threshold)}
                    className="inline-flex items-center gap-1 font-medium text-emerald-600 hover:text-emerald-700"
                  >
                    <Wand2 className="size-3" /> seuil optimal : {fmt.dec(pf.optimal_threshold)}
                  </button>
                )
              }
            >
              <span className="inline-flex items-center gap-1.5">
                <SlidersHorizontal className="size-4 text-brand-500" /> Seuil d'alerte : <b className="text-slate-900">{fmt.dec(threshold)}</b>
              </span>
            </FieldLabel>
            <Slider
              value={threshold}
              min={0.05}
              max={0.95}
              step={0.01}
              onChange={setThreshold}
              marker={pf ? { value: pf.optimal_threshold, label: "Seuil optimal" } : undefined}
            />
            <p className="mt-1 text-xs text-slate-500">Plus bas : on contacte plus de monde et on rate moins de départs.</p>
          </div>
          <div>
            <FieldLabel hint="hypothèse de la partie 5 : 5">
              <span className="inline-flex items-center gap-1.5">
                <CircleDollarSign className="size-4 text-brand-500" /> Un départ coûte <b className="text-slate-900">{fmt.dec(ratio, 1)} ×</b> un contact
              </span>
            </FieldLabel>
            <Slider value={ratio} min={1} max={20} step={0.5} onChange={setRatio} accent="#0ea5e9" />
            <p className="mt-1 text-xs text-slate-500">À fixer avec la direction commerciale (valeur client, coût d'une offre).</p>
          </div>
        </div>
      </Card>

      {/* Indicateurs */}
      <div className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
        <Kpi delay={0.03} icon={BellRing} label="Clients à contacter" value={pf ? <AnimatedNumber value={pf.contacted} format={int} /> : "–"} sub={pf && `${fmt.pct(pf.contacted / pf.n)} du portefeuille`} />
        <Kpi
          delay={0.06}
          icon={Crosshair}
          tone="emerald"
          label="Départs détectés"
          value={pf ? <AnimatedNumber value={pf.confusion.vp} format={int} /> : "–"}
          sub={pf && `sur ${fmt.int(pf.n_churn)} · rappel ${fmt.pct(pf.recall)}`}
        />
        <Kpi delay={0.09} icon={CircleX} tone="amber" label="Fausses alertes" value={pf ? <AnimatedNumber value={pf.confusion.fp} format={int} /> : "–"} sub={pf && `précision ${fmt.pct(pf.precision)}`} />
        <Kpi delay={0.12} icon={Target} tone="sky" label="Score F1" value={pf ? <AnimatedNumber value={pf.f1} format={dec3} /> : "–"} sub="Équilibre rappel / précision" />
        <Kpi
          delay={0.15}
          icon={TrendingDown}
          tone="rose"
          label="Coût moyen par client"
          value={pf ? <AnimatedNumber value={pf.cost} format={dec3} /> : "–"}
          sub={pf && <span className="font-medium text-emerald-600">−{fmt.pct(1 - pf.cost / pf.cost_nothing)} vs ne rien faire</span>}
        />
      </div>

      {/* Graphiques */}
      <div className="mt-6 grid gap-6 xl:grid-cols-[1.2fr_1fr]">
        <Card delay={0.1}>
          <CardHeader icon={ChartArea} title="Coût moyen selon le seuil" subtitle="En unités de « contact inutile » par client" />
          <div className="h-72 px-3 pt-4 pb-3">
            {pf ? (
              <ResponsiveContainer>
                <AreaChart data={pf.cost_curve} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
                  <defs>
                    <linearGradient id="cost-fill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0" stopColor="#6366f1" stopOpacity={0.35} />
                      <stop offset="1" stopColor="#6366f1" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#eef2f7" vertical={false} />
                  <XAxis dataKey="threshold" type="number" domain={[0.05, 0.95]} tickCount={10} tick={{ fontSize: 11, fill: "#94a3b8" }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fontSize: 11, fill: "#94a3b8" }} axisLine={false} tickLine={false} width={44} />
                  <Tooltip contentStyle={tooltipStyle} formatter={(v) => [fmt.dec(Number(v), 3), "coût moyen"]} labelFormatter={(l) => `seuil ${fmt.dec(Number(l))}`} />
                  <Area type="monotone" dataKey="cost" stroke="#4f46e5" strokeWidth={2.5} fill="url(#cost-fill)" animationDuration={700} />
                  <ReferenceLine x={pf.optimal_threshold} stroke="#10b981" strokeDasharray="4 4" label={{ value: "optimal", position: "insideBottomLeft", fill: "#059669", fontSize: 11 }} />
                  <ReferenceLine x={threshold} stroke="#0f172a" strokeWidth={1.5} label={{ value: "actuel", position: "insideTopLeft", fill: "#0f172a", fontSize: 11 }} />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <Skeleton className="size-full" />
            )}
          </div>
        </Card>

        <Card delay={0.15}>
          <CardHeader icon={ChartColumnStacked} title="Distribution des scores" subtitle="Clients restés et partis, par tranche d'indice" />
          <div className="h-72 px-3 pt-4 pb-3">
            {pf ? (
              <ResponsiveContainer>
                <BarChart data={pf.histogram.map((h) => ({ ...h, mid: Math.round(((h.from + h.to) / 2) * 100) }))} margin={{ top: 10, right: 12, left: 0, bottom: 0 }} barCategoryGap={2}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#eef2f7" vertical={false} />
                  <XAxis dataKey="mid" tick={{ fontSize: 11, fill: "#94a3b8" }} axisLine={false} tickLine={false} interval={3} />
                  <YAxis tick={{ fontSize: 11, fill: "#94a3b8" }} axisLine={false} tickLine={false} width={36} />
                  <Tooltip contentStyle={tooltipStyle} labelFormatter={(l) => `indice ≈ ${l}`} formatter={(v, n) => [fmt.int(Number(v)), n === "stay" ? "restés" : "partis"]} />
                  <Bar dataKey="stay" stackId="a" fill="#c7d2fe" radius={[0, 0, 0, 0]} animationDuration={700} />
                  <Bar dataKey="churn" stackId="a" fill="#f43f5e" radius={[4, 4, 0, 0]} animationDuration={700} />
                  <ReferenceLine x={Math.round(Math.floor(threshold * 20) * 5 + 2.5)} stroke="#0f172a" strokeDasharray="4 3" />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <Skeleton className="size-full" />
            )}
          </div>
          <div className="flex gap-4 px-6 pb-5 text-xs text-slate-500">
            <span className="flex items-center gap-1.5">
              <span className="size-2.5 rounded-sm bg-brand-200" /> Restés
            </span>
            <span className="flex items-center gap-1.5">
              <span className="size-2.5 rounded-sm bg-rose-500" /> Partis
            </span>
            <span className="ml-auto">Pointillés : seuil actuel</span>
          </div>
        </Card>
      </div>

      <div className="mt-6 grid items-start gap-6 xl:grid-cols-[340px_1fr]">
        {pf ? <ConfusionCard pf={pf} /> : <Skeleton className="h-80" />}
        {pf ? <PriorityTable customers={pf.customers} threshold={threshold} /> : <Skeleton className="h-[560px]" />}
      </div>
    </Page>
  );
}

function ConfusionCard({ pf }: { pf: Portfolio }) {
  const c = pf.confusion;
  const cells = [
    { v: c.vn, title: "Restés, non contactés", hint: "Bonne décision", cls: "bg-emerald-50 text-emerald-800 ring-emerald-100", icon: CircleCheck },
    { v: c.fp, title: "Restés, contactés", hint: "Fausse alerte", cls: "bg-amber-50 text-amber-800 ring-amber-100", icon: CircleX },
    { v: c.fn, title: "Partis, non contactés", hint: "Départ manqué", cls: "bg-rose-50 text-rose-800 ring-rose-100", icon: CircleX },
    { v: c.vp, title: "Partis, contactés", hint: "Départ détecté", cls: "bg-brand-50 text-brand-800 ring-brand-100", icon: CircleCheck },
  ];
  return (
    <Card delay={0.1}>
      <CardHeader icon={Grid2x2} title="Matrice de confusion" subtitle="Décisions du modèle face à la réalité" />
      <div className="p-6 pt-5">
        <div className="grid grid-cols-[22px_1fr_1fr] gap-2">
          <span />
          <span className="text-center text-[11px] font-semibold uppercase tracking-wider text-slate-400">Non contacté</span>
          <span className="text-center text-[11px] font-semibold uppercase tracking-wider text-slate-400">Contacté</span>
          {cells.map((x, i) => (
            <Fragment key={x.title}>
              {i % 2 === 0 && (
                <span className="flex items-center justify-center text-[11px] font-semibold uppercase tracking-wider text-slate-400 [writing-mode:vertical-rl] rotate-180">
                  {i === 0 ? "Restés" : "Partis"}
                </span>
              )}
            <motion.div layout className={clsx("rounded-xl p-3.5 ring-1", x.cls)}>
              <div className="flex items-center justify-between">
                <span className="text-2xl font-semibold tabular-nums">
                  <AnimatedNumber value={x.v} format={int} />
                </span>
                <x.icon className="size-4 opacity-60" />
              </div>
              <div className="mt-1 text-xs font-semibold">{x.hint}</div>
              <div className="text-[11px] opacity-70">{x.title}</div>
            </motion.div>
            </Fragment>
          ))}
        </div>
      </div>
    </Card>
  );
}

function PriorityTable({ customers, threshold }: { customers: PortfolioCustomer[]; threshold: number }) {
  const navigate = useNavigate();
  const [q, setQ] = useState("");
  const [contract, setContract] = useState<string>("all");
  const [sort, setSort] = useState<{ key: SortKey; desc: boolean }>({ key: "score", desc: true });
  const [page, setPage] = useState(0);

  const rows = useMemo(() => {
    const filtered = customers.filter((c) => (contract === "all" || c.contract === contract) && c.id.toLowerCase().includes(q.trim().toLowerCase()));
    return [...filtered].sort((a, b) => (sort.desc ? b[sort.key] - a[sort.key] : a[sort.key] - b[sort.key]));
  }, [customers, q, contract, sort]);

  useEffect(() => setPage(0), [q, contract, sort, customers.length]);
  const pages = Math.max(1, Math.ceil(rows.length / PAGE_SIZE));
  const view = rows.slice(page * PAGE_SIZE, page * PAGE_SIZE + PAGE_SIZE);

  const exportCsv = () =>
    download(
      "clients_a_contacter.csv",
      toCsv(
        rows.map((c, i) => ({
          rang: i + 1,
          client: c.id,
          score: fmt.dec(c.score, 3),
          niveau: riskKey(c.score, threshold),
          anciennete_mois: c.tenure,
          contrat: label(c.contract),
          internet: label(c.internet),
          paiement: label(c.payment),
          mensualite: fmt.dec(c.monthly, 2),
          realite: c.churned ? "parti" : "resté",
        })),
      ),
    );

  const SortBtn = ({ k, children }: { k: SortKey; children: React.ReactNode }) => (
    <button
      onClick={() => setSort((s) => ({ key: k, desc: s.key === k ? !s.desc : true }))}
      className={clsx("inline-flex items-center gap-1 hover:text-slate-700", sort.key === k && "text-brand-600")}
    >
      {children}
      {sort.key === k ? <ArrowDownWideNarrow className={clsx("size-3.5 transition-transform", !sort.desc && "rotate-180")} /> : <ArrowUpDown className="size-3.5 opacity-50" />}
    </button>
  );

  return (
    <Card delay={0.15} className="overflow-hidden">
      <CardHeader
        icon={ListOrdered}
        title="Clients à contacter en priorité"
        subtitle={`${fmt.int(rows.length)} clients au-dessus du seuil · cliquez une ligne pour l'analyser`}
        action={
          <button
            onClick={exportCsv}
            className="inline-flex shrink-0 items-center gap-2 rounded-xl bg-ink-900 px-3.5 py-2 text-sm font-medium text-white shadow-sm transition hover:bg-ink-700"
          >
            <Download className="size-4" /> <span className="hidden sm:inline">Exporter CSV</span>
          </button>
        }
      />
      <div className="flex flex-wrap items-center gap-3 px-6 pt-5">
        <div className="relative">
          <Search className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-slate-400" />
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Rechercher un ID"
            className="w-48 rounded-xl border border-slate-200 bg-white py-2 pr-3 pl-9 text-sm outline-none transition focus:border-brand-300 focus:ring-4 focus:ring-brand-100"
          />
        </div>
        <div className="flex flex-wrap gap-1.5">
          {[
            ["all", "Tous les contrats"],
            ["Month-to-month", "Sans engagement"],
            ["One year", "1 an"],
            ["Two year", "2 ans"],
          ].map(([v, l]) => (
            <button
              key={v}
              onClick={() => setContract(v)}
              className={clsx(
                "rounded-full px-3 py-1.5 text-xs font-medium ring-1 transition",
                contract === v ? "bg-brand-600 text-white ring-brand-600" : "bg-white text-slate-600 ring-slate-200 hover:ring-slate-300",
              )}
            >
              {l}
            </button>
          ))}
        </div>
      </div>
      <div className="mt-4 overflow-x-auto scrollbar-thin">
        <table className="w-full min-w-[760px] text-sm">
          <thead>
            <tr className="border-y border-slate-100 bg-slate-50/60 text-left text-xs font-medium text-slate-500">
              <th className="py-2.5 pr-2 pl-6">#</th>
              <th className="px-2 py-2.5">Client</th>
              <th className="px-2 py-2.5">
                <SortBtn k="score">Indice</SortBtn>
              </th>
              <th className="px-2 py-2.5">Niveau</th>
              <th className="px-2 py-2.5">
                <SortBtn k="tenure">Ancienneté</SortBtn>
              </th>
              <th className="px-2 py-2.5">Contrat · Internet</th>
              <th className="px-2 py-2.5">
                <SortBtn k="monthly">Mensualité</SortBtn>
              </th>
              <th className="py-2.5 pr-6 pl-2 text-right">Réalité</th>
            </tr>
          </thead>
          <AnimatePresence mode="popLayout" initial={false}>
            <motion.tbody key={`${page}-${sort.key}-${sort.desc}-${contract}`} initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.18 }}>
              {view.map((c, i) => (
                <tr
                  key={c.id}
                  onClick={() => navigate(`/client?index=${c.index}`)}
                  className="group cursor-pointer border-b border-slate-100 transition-colors last:border-0 hover:bg-brand-50/50"
                >
                  <td className="py-3 pr-2 pl-6 text-xs tabular-nums text-slate-400">{page * PAGE_SIZE + i + 1}</td>
                  <td className="px-2 py-3 font-mono text-[13px] font-medium text-slate-800 group-hover:text-brand-700">{c.id}</td>
                  <td className="px-2 py-3">
                    <div className="flex items-center gap-2">
                      <div className="h-1.5 w-20 overflow-hidden rounded-full bg-slate-100">
                        <motion.div
                          className="h-full rounded-full bg-gradient-to-r from-amber-400 via-orange-500 to-rose-500"
                          initial={{ width: 0 }}
                          animate={{ width: `${c.score * 100}%` }}
                          transition={{ duration: 0.6, delay: i * 0.02 }}
                        />
                      </div>
                      <span className="w-6 text-[13px] font-semibold tabular-nums text-slate-900">{Math.round(c.score * 100)}</span>
                    </div>
                  </td>
                  <td className="px-2 py-3">
                    <RiskBadge risk={riskKey(c.score, threshold)} size="sm" />
                  </td>
                  <td className="px-2 py-3 tabular-nums text-slate-600">{c.tenure} mois</td>
                  <td className="px-2 py-3 text-slate-600">
                    {label(c.contract)} · {label(c.internet)}
                  </td>
                  <td className="px-2 py-3 tabular-nums text-slate-600">{fmt.money(c.monthly, 2)}</td>
                  <td className="py-3 pr-6 pl-2 text-right">
                    <span className={clsx("inline-flex items-center gap-1 text-xs font-medium", c.churned ? "text-rose-600" : "text-slate-400")}>
                      {c.churned ? "parti" : "resté"}
                      <ChevronRight className="size-3.5 opacity-0 transition-all group-hover:translate-x-0.5 group-hover:opacity-100" />
                    </span>
                  </td>
                </tr>
              ))}
            </motion.tbody>
          </AnimatePresence>
        </table>
        {!view.length && <p className="px-6 py-10 text-center text-sm text-slate-500">Aucun client ne correspond.</p>}
      </div>
      <div className="flex items-center justify-between border-t border-slate-100 px-6 py-3 text-xs text-slate-500">
        <span>
          Page {page + 1} sur {pages}
        </span>
        <div className="flex gap-1.5">
          <button disabled={page === 0} onClick={() => setPage((p) => p - 1)} className="grid size-8 place-items-center rounded-lg ring-1 ring-slate-200 transition hover:bg-slate-50 disabled:opacity-40" aria-label="Page précédente">
            <ChevronLeft className="size-4" />
          </button>
          <button disabled={page >= pages - 1} onClick={() => setPage((p) => p + 1)} className="grid size-8 place-items-center rounded-lg ring-1 ring-slate-200 transition hover:bg-slate-50 disabled:opacity-40" aria-label="Page suivante">
            <ChevronRight className="size-4" />
          </button>
        </div>
      </div>
    </Card>
  );
}
