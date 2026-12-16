import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import clsx from "clsx";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import {
  Award,
  ChartColumnBig,
  Expand,
  Images,
  Network,
  ShieldCheck,
  Sigma,
  TreeDeciduous,
  TriangleAlert,
  X,
  Scale,
  Link2Off,
  Thermometer,
} from "lucide-react";
import { Page } from "../components/Shell";
import { Card, CardHeader, Skeleton } from "../components/ui";
import { SpotModel } from "../illustrations";
import type { ModelId } from "../lib/api";
import { fmt } from "../lib/format";
import { useSettings } from "../lib/settings";

const MODEL_STYLE: Record<ModelId, { icon: typeof Sigma; color: string; tone: string; text: string }> = {
  logreg: { icon: Sigma, color: "#4f46e5", tone: "from-brand-500 to-violet-500", text: "Simple, stable et explicable variable par variable." },
  foret: { icon: Network, color: "#0ea5e9", tone: "from-sky-500 to-cyan-400", text: "Agrège des centaines d'arbres : robuste mais peu lisible." },
  arbre: { icon: TreeDeciduous, color: "#10b981", tone: "from-emerald-500 to-teal-400", text: "Règles « si… alors » faciles à lire, un peu moins précises." },
};

const METRICS = [
  { key: "roc_auc", label: "AUC ROC", hint: "capacité à classer" },
  { key: "recall", label: "Rappel", hint: "départs repérés" },
  { key: "precision", label: "Précision", hint: "alertes justes" },
  { key: "f1", label: "F1", hint: "équilibre" },
] as const;

const LIMITS = [
  { icon: Thermometer, title: "Un indice, pas une probabilité", text: "Le score classe bien les clients mais surestime le risque réel (classes rééquilibrées à l'entraînement)." },
  { icon: Link2Off, title: "Des associations, pas des causes", text: "Une variable liée au départ n'en est pas forcément la cause : l'effet d'une action doit être testé." },
  { icon: Scale, title: "Un coût à valider", text: "Le seuil de 0,37 repose sur un départ 5 fois plus coûteux qu'un contact : à confirmer avec le métier." },
];

export function ModelPage() {
  const { meta, model, setModel } = useSettings();
  const [zoom, setZoom] = useState<{ file: string; title: string; caption: string } | null>(null);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setZoom(null);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const perf = meta?.performance ?? [];
  const name = (id: ModelId) => meta?.models.find((m) => m.id === id)?.name ?? id;
  const chartData = METRICS.map((m) => ({
    metric: m.label,
    ...Object.fromEntries(perf.map((p) => [p.model, p[m.key]])),
  }));

  return (
    <Page>
      <Card className="overflow-hidden">
        <div className="grid items-center gap-6 bg-gradient-to-r from-brand-50/80 via-white to-white p-6 lg:grid-cols-[180px_1fr]">
          <SpotModel className="hidden w-full lg:block" />
          <div>
            <h2 className="text-lg font-semibold tracking-tight text-slate-900">Trois modèles comparés, un modèle retenu</h2>
            <p className="mt-1 max-w-3xl text-sm text-slate-500">
              Sur {fmt.int(meta?.dataset.n_test ?? 1409)} clients jamais vus à l'entraînement, les trois modèles obtiennent des résultats
              statistiquement équivalents. La régression logistique est retenue : aussi performante, plus simple, et chaque score s'explique.
            </p>
            <div className="mt-4 flex flex-wrap gap-2 text-xs">
              {["Validation croisée 5 plis", "Optimisation des hyperparamètres", "Seuil choisi par le coût", "Jeu de test isolé"].map((t) => (
                <span key={t} className="inline-flex items-center gap-1.5 rounded-full bg-white px-3 py-1 font-medium text-slate-600 ring-1 ring-slate-200">
                  <ShieldCheck className="size-3.5 text-emerald-500" /> {t}
                </span>
              ))}
            </div>
          </div>
        </div>
      </Card>

      {/* Cartes modèles */}
      <div className="mt-6 grid gap-4 lg:grid-cols-3">
        {perf.length
          ? perf.map((p, i) => {
              const s = MODEL_STYLE[p.model];
              const active = model === p.model;
              const final = meta?.models.find((m) => m.id === p.model)?.final;
              return (
                <motion.button
                  key={p.model}
                  initial={{ opacity: 0, y: 14 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.05 + i * 0.07 }}
                  whileHover={{ y: -4 }}
                  onClick={() => setModel(p.model)}
                  className={clsx(
                    "relative rounded-2xl border bg-white p-5 text-left shadow-card transition-shadow hover:shadow-lift",
                    active ? "border-brand-300 ring-4 ring-brand-100" : "border-slate-200/70",
                  )}
                >
                  <div className="flex items-start justify-between">
                    <span className={`grid size-11 place-items-center rounded-xl bg-gradient-to-br text-white shadow-sm ${s.tone}`}>
                      <s.icon className="size-5" />
                    </span>
                    {final && (
                      <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-2.5 py-1 text-[11px] font-semibold text-amber-700 ring-1 ring-amber-200">
                        <Award className="size-3.5" /> Modèle final
                      </span>
                    )}
                  </div>
                  <div className="mt-4 font-semibold text-slate-900">{name(p.model)}</div>
                  <p className="mt-1 text-[13px] text-slate-500">{s.text}</p>
                  <div className="mt-5 space-y-3">
                    {METRICS.map((m, j) => (
                      <div key={m.key}>
                        <div className="flex justify-between text-xs">
                          <span className="text-slate-500">
                            {m.label} <span className="text-slate-400">· {m.hint}</span>
                          </span>
                          <span className="font-semibold tabular-nums text-slate-900">{fmt.dec(p[m.key], 3)}</span>
                        </div>
                        <div className="mt-1 h-1.5 rounded-full bg-slate-100">
                          <motion.div
                            className="h-full rounded-full"
                            style={{ background: s.color }}
                            initial={{ width: 0 }}
                            animate={{ width: `${p[m.key] * 100}%` }}
                            transition={{ delay: 0.25 + i * 0.07 + j * 0.05, duration: 0.8, ease: [0.22, 1, 0.36, 1] }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                  <div className={clsx("mt-5 text-xs font-medium", active ? "text-brand-600" : "text-slate-400")}>
                    {active ? "Modèle actif dans la plateforme" : "Cliquer pour l'utiliser"}
                  </div>
                </motion.button>
              );
            })
          : [0, 1, 2].map((i) => <Skeleton key={i} className="h-80" />)}
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[1.4fr_1fr]">
        <Card delay={0.15}>
          <CardHeader icon={ChartColumnBig} title="Comparaison sur le jeu de test" subtitle="Seuil de 0,5 pour tous les modèles" />
          <div className="h-80 px-3 pt-4 pb-3">
            {perf.length ? (
              <ResponsiveContainer>
                <BarChart data={chartData} margin={{ top: 10, right: 16, left: 0, bottom: 0 }} barGap={4}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#eef2f7" vertical={false} />
                  <XAxis dataKey="metric" tick={{ fontSize: 12, fill: "#64748b" }} axisLine={false} tickLine={false} />
                  <YAxis domain={[0, 1]} tick={{ fontSize: 11, fill: "#94a3b8" }} axisLine={false} tickLine={false} width={36} />
                  <Tooltip
                    cursor={{ fill: "#f1f5f9" }}
                    contentStyle={{ borderRadius: 12, border: "1px solid #e2e8f0", fontSize: 12 }}
                    formatter={(v, n) => [fmt.dec(Number(v), 3), name(n as ModelId)]}
                  />
                  <Legend formatter={(v) => <span className="text-xs text-slate-600">{name(v as ModelId)}</span>} iconType="circle" iconSize={8} />
                  {perf.map((p) => (
                    <Bar key={p.model} dataKey={p.model} fill={MODEL_STYLE[p.model].color} radius={[6, 6, 0, 0]} maxBarSize={28} />
                  ))}
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <Skeleton className="size-full" />
            )}
          </div>
        </Card>

        <Card delay={0.2}>
          <CardHeader icon={TriangleAlert} title="Bon usage et limites" subtitle="À garder en tête avant d'agir" />
          <div className="space-y-3 p-6 pt-5">
            {LIMITS.map((l) => (
              <div key={l.title} className="flex gap-3 rounded-xl bg-slate-50 p-4">
                <span className="grid size-9 shrink-0 place-items-center rounded-lg bg-white text-amber-600 shadow-sm ring-1 ring-slate-200">
                  <l.icon className="size-[18px]" />
                </span>
                <div>
                  <div className="text-sm font-semibold text-slate-900">{l.title}</div>
                  <p className="mt-0.5 text-[13px] leading-snug text-slate-500">{l.text}</p>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>

      {/* Galerie */}
      <Card delay={0.25} className="mt-6">
        <CardHeader icon={Images} title="Diagnostics détaillés" subtitle="Figures de l'évaluation (partie 5) · cliquer pour agrandir" />
        <div className="grid gap-4 p-6 sm:grid-cols-2 xl:grid-cols-3">
          {(meta?.figures ?? []).map((f, i) => (
            <motion.button
              key={f.file}
              layoutId={`fig-${f.file}`}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 + i * 0.05 }}
              onClick={() => setZoom(f)}
              className="group overflow-hidden rounded-2xl border border-slate-200 bg-white text-left transition-shadow hover:shadow-lift"
            >
              <div className="relative aspect-[16/10] overflow-hidden bg-slate-50">
                <img src={`/figures/${f.file}`} alt={f.title} loading="lazy" className="size-full object-contain p-2 transition-transform duration-500 group-hover:scale-105" />
                <span className="absolute top-3 right-3 grid size-8 place-items-center rounded-lg bg-white/90 text-slate-600 opacity-0 shadow transition group-hover:opacity-100">
                  <Expand className="size-4" />
                </span>
              </div>
              <div className="p-4">
                <div className="text-sm font-semibold text-slate-900">{f.title}</div>
                <p className="mt-0.5 text-[13px] text-slate-500">{f.caption}</p>
              </div>
            </motion.button>
          ))}
        </div>
      </Card>

      <AnimatePresence>
        {zoom && (
          <motion.div
            className="fixed inset-0 z-50 grid place-items-center bg-ink-950/70 p-4 backdrop-blur-sm"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setZoom(null)}
          >
            <motion.div
              layoutId={`fig-${zoom.file}`}
              className="relative max-h-[90vh] w-full max-w-5xl overflow-hidden rounded-3xl bg-white shadow-2xl"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="flex items-start justify-between gap-4 border-b border-slate-100 px-6 py-4">
                <div>
                  <div className="font-semibold text-slate-900">{zoom.title}</div>
                  <p className="text-sm text-slate-500">{zoom.caption}</p>
                </div>
                <button onClick={() => setZoom(null)} className="grid size-9 shrink-0 place-items-center rounded-xl text-slate-500 hover:bg-slate-100" aria-label="Fermer">
                  <X className="size-5" />
                </button>
              </div>
              <img src={`/figures/${zoom.file}`} alt={zoom.title} className="max-h-[75vh] w-full object-contain p-4" />
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </Page>
  );
}
