import { useEffect, useState } from "react";
import { Link } from "react-router";
import { motion } from "motion/react";
import { Cell, Pie, PieChart, Tooltip } from "recharts";
import {
  ArrowRight,
  BadgeCheck,
  CalendarClock,
  CreditCard,
  Database,
  Gauge as GaugeIcon,
  Megaphone,
  ShieldOff,
  Target,
  TrendingDown,
  UsersRound,
  Wallet,
  Wifi,
  FileSignature,
} from "lucide-react";
import { Page } from "../components/Shell";
import { AnimatedNumber, Card, CardHeader, Kpi, Skeleton } from "../components/ui";
import { HeroIllustration } from "../illustrations";
import { api, type Portfolio } from "../lib/api";
import { fmt } from "../lib/format";
import { useSettings } from "../lib/settings";

const SIGNALS = [
  { icon: FileSignature, title: "Contrat sans engagement", text: "Les abonnés au mois partent bien plus souvent que ceux engagés 1 ou 2 ans.", tone: "bg-rose-50 text-rose-600" },
  { icon: CalendarClock, title: "Premiers mois", text: "Les départs se concentrent dans la première année d'abonnement.", tone: "bg-orange-50 text-orange-600" },
  { icon: Wifi, title: "Fibre optique", text: "Clients fibre plus exigeants sur le prix et la qualité de service.", tone: "bg-amber-50 text-amber-600" },
  { icon: CreditCard, title: "Chèque électronique", text: "Moyen de paiement associé au taux de départ le plus élevé.", tone: "bg-violet-50 text-violet-600" },
  { icon: ShieldOff, title: "Internet sans protection", text: "Sans sécurité en ligne ni support technique, le client est moins attaché.", tone: "bg-sky-50 text-sky-600" },
];

const STEPS = [
  { icon: Database, title: "Données client", text: "Profil, services souscrits, contrat et facturation : 19 informations par abonné." },
  { icon: GaugeIcon, title: "Indice de risque", text: "Le modèle classe chaque client de 0 à 100 et explique ce qui pèse sur son score." },
  { icon: Megaphone, title: "Action ciblée", text: "Les clients au-dessus du seuil reçoivent l'offre la plus adaptée à leur profil." },
];

const pct1 = (v: number) => fmt.pct(v, 1);
const int = (v: number) => fmt.int(v);
const money = (v: number) => fmt.money(v);

export function Overview() {
  const { meta, model, threshold, ratio } = useSettings();
  const [pf, setPf] = useState<Portfolio | null>(null);

  useEffect(() => {
    const ctrl = new AbortController();
    api.portfolio(model, threshold, ratio, ctrl.signal).then(setPf).catch(() => {});
    return () => ctrl.abort();
  }, [model, threshold, ratio]);

  const auc = meta?.performance.find((p) => p.model === "logreg")?.roc_auc ?? 0.846;
  const donut = pf
    ? [
        { name: "Départs détectés", value: pf.confusion.vp, color: "#4f46e5" },
        { name: "Départs manqués", value: pf.confusion.fn, color: "#fb7185" },
        { name: "Fausses alertes", value: pf.confusion.fp, color: "#c7d2fe" },
      ]
    : [];

  return (
    <Page>
      {/* Bandeau */}
      <motion.section
        initial={{ opacity: 0, scale: 0.985 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
        className="relative overflow-hidden rounded-3xl bg-ink-900 text-white shadow-2xl shadow-brand-900/20"
      >
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_80%_20%,rgb(99_102_241/0.45),transparent_55%),radial-gradient(ellipse_at_0%_100%,rgb(225_29_72/0.18),transparent_50%)]" />
        <div className="absolute inset-0 bg-[linear-gradient(rgb(255_255_255/0.03)_1px,transparent_1px),linear-gradient(90deg,rgb(255_255_255/0.03)_1px,transparent_1px)] bg-[size:36px_36px]" />
        <div className="relative grid items-center gap-4 px-6 py-8 sm:px-10 sm:py-10 lg:grid-cols-[1.1fr_1fr]">
          <div>
            <motion.span
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.15 }}
              className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-1 text-xs font-medium text-brand-100 ring-1 ring-white/15"
            >
              <BadgeCheck className="size-3.5 text-emerald-300" /> Modèle validé · AUC {fmt.dec(auc, 2)} sur {fmt.int(meta?.dataset.n_test ?? 1409)} clients
            </motion.span>
            <motion.h2
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.22, duration: 0.5 }}
              className="mt-5 text-3xl font-semibold leading-[1.15] tracking-tight sm:text-[40px]"
            >
              Repérez les clients sur le départ{" "}
              <span className="bg-gradient-to-r from-brand-300 via-violet-300 to-rose-300 bg-clip-text text-transparent">avant qu'ils ne résilient.</span>
            </motion.h2>
            <motion.p
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3, duration: 0.5 }}
              className="mt-4 max-w-xl text-[15px] leading-relaxed text-slate-300"
            >
              Churn Radar attribue un indice de risque à chaque abonné de l'opérateur, explique ce qui l'alimente et propose
              l'action de fidélisation la plus pertinente.
            </motion.p>
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.38, duration: 0.5 }}
              className="mt-7 flex flex-wrap gap-3"
            >
              <Link
                to="/client"
                className="group inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-semibold text-ink-900 shadow-lg shadow-black/20 transition hover:bg-brand-50"
              >
                Analyser un client <ArrowRight className="size-4 transition-transform group-hover:translate-x-1" />
              </Link>
              <Link
                to="/portefeuille"
                className="inline-flex items-center gap-2 rounded-xl bg-white/10 px-5 py-3 text-sm font-semibold text-white ring-1 ring-white/20 backdrop-blur transition hover:bg-white/15"
              >
                <UsersRound className="size-4" /> Clients à contacter
              </Link>
            </motion.div>
          </div>
          <HeroIllustration className="mx-auto w-full max-w-[480px]" />
        </div>
      </motion.section>

      {/* Indicateurs */}
      <div className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Kpi delay={0.05} icon={UsersRound} label="Clients du jeu de test" value={<AnimatedNumber value={meta?.dataset.n_test ?? 0} format={int} />} sub={`Modèle entraîné sur ${fmt.int(meta?.dataset.n_train ?? 5634)} autres clients`} />
        <Kpi delay={0.1} icon={TrendingDown} tone="rose" label="Taux de départ observé" value={<AnimatedNumber value={meta?.dataset.churn_rate ?? 0} format={pct1} />} sub={`${fmt.int(meta?.dataset.n_churn ?? 0)} clients ont résilié`} />
        <Kpi delay={0.15} icon={Target} tone="amber" label="Clients à contacter" value={<AnimatedNumber value={pf?.contacted ?? 0} format={int} />} sub={pf ? `${fmt.pct(pf.recall)} des départs détectés` : "…"} />
        <Kpi delay={0.2} icon={Wallet} tone="emerald" label="Revenu mensuel à sécuriser" value={<AnimatedNumber value={pf?.monthly_at_risk ?? 0} format={money} />} sub="Mensualités des clients signalés" />
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[1.35fr_1fr]">
        {/* Signaux */}
        <Card delay={0.15}>
          <CardHeader icon={TrendingDown} title="Les signaux qui annoncent un départ" subtitle="Ce que le modèle a appris de l'historique (associations, pas causes)" />
          <div className="grid gap-3 p-6 sm:grid-cols-2">
            {SIGNALS.map((s, i) => (
              <motion.div
                key={s.title}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.25 + i * 0.06 }}
                whileHover={{ y: -3 }}
                className="flex gap-3 rounded-xl border border-slate-100 bg-slate-50/50 p-4 transition-colors hover:border-brand-100 hover:bg-white hover:shadow-card"
              >
                <span className={`grid size-10 shrink-0 place-items-center rounded-xl ${s.tone}`}>
                  <s.icon className="size-5" />
                </span>
                <div>
                  <div className="text-sm font-semibold text-slate-900">{s.title}</div>
                  <p className="mt-0.5 text-[13px] leading-snug text-slate-500">{s.text}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </Card>

        {/* Bilan de la règle */}
        <Card delay={0.2}>
          <CardHeader icon={Target} title="Ce que donne la règle actuelle" subtitle={`Seuil ${fmt.dec(threshold)} sur le jeu de test`} />
          <div className="flex flex-col items-center gap-6 p-6 sm:flex-row xl:flex-col 2xl:flex-row">
            <div className="relative size-48 shrink-0">
              {pf ? (
                  <PieChart width={192} height={192}>
                    <Pie data={donut} dataKey="value" innerRadius="68%" outerRadius="100%" paddingAngle={2} stroke="none" startAngle={90} endAngle={-270}>
                      {donut.map((d) => (
                        <Cell key={d.name} fill={d.color} />
                      ))}
                    </Pie>
                    <Tooltip formatter={(v) => fmt.int(Number(v))} contentStyle={{ borderRadius: 12, border: "1px solid #e2e8f0", fontSize: 12 }} />
                  </PieChart>
              ) : (
                <Skeleton className="size-48 rounded-full" />
              )}
              <div className="pointer-events-none absolute inset-0 grid place-items-center text-center">
                <div>
                  <div className="text-3xl font-semibold tracking-tight text-slate-900">{pf ? fmt.pct(pf.recall) : "–"}</div>
                  <div className="text-xs text-slate-500">des départs repérés</div>
                </div>
              </div>
            </div>
            <ul className="w-full space-y-3">
              {donut.map((d) => (
                <li key={d.name} className="flex items-center gap-3 text-sm">
                  <span className="size-3 rounded-full" style={{ background: d.color }} />
                  <span className="text-slate-600">{d.name}</span>
                  <span className="ml-auto font-semibold tabular-nums text-slate-900">{fmt.int(d.value)}</span>
                </li>
              ))}
              {pf && (
                <li className="rounded-xl bg-emerald-50 px-3 py-2.5 text-[13px] text-emerald-800">
                  Coût moyen divisé par <b>{fmt.dec(pf.cost_nothing / pf.cost, 1)}</b> par rapport à « ne rien faire ».
                </li>
              )}
            </ul>
          </div>
        </Card>
      </div>

      {/* Parcours */}
      <Card delay={0.25} className="mt-6">
        <CardHeader icon={GaugeIcon} title="Comment fonctionne la plateforme" subtitle="De la donnée brute à l'appel de fidélisation" />
        <div className="grid gap-4 p-6 md:grid-cols-3">
          {STEPS.map((s, i) => (
            <motion.div
              key={s.title}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.35 + i * 0.1 }}
              className="relative flex gap-4 rounded-2xl bg-gradient-to-br from-brand-50/80 to-white p-5 ring-1 ring-brand-100/70"
            >
              <span className="grid size-11 shrink-0 place-items-center rounded-xl bg-white text-brand-600 shadow-sm ring-1 ring-brand-100">
                <s.icon className="size-5" />
              </span>
              <div>
                <div className="text-[11px] font-semibold uppercase tracking-wider text-brand-500">Étape {i + 1}</div>
                <div className="mt-0.5 font-semibold text-slate-900">{s.title}</div>
                <p className="mt-1 text-[13px] leading-snug text-slate-500">{s.text}</p>
              </div>
              {i < STEPS.length - 1 && (
                <ArrowRight className="absolute top-1/2 -right-3.5 z-10 hidden size-5 -translate-y-1/2 rounded-full bg-white p-0.5 text-brand-400 shadow ring-1 ring-brand-100 md:block" />
              )}
            </motion.div>
          ))}
        </div>
      </Card>
    </Page>
  );
}
