import { useState, type ReactNode } from "react";
import { NavLink, useLocation } from "react-router";
import { AnimatePresence, motion } from "motion/react";
import clsx from "clsx";
import {
  ChartColumn,
  LayoutDashboard,
  Menu,
  ShieldCheck,
  SlidersHorizontal,
  UserSearch,
  UsersRound,
  X,
  CircleAlert,
} from "lucide-react";
import { useSettings } from "../lib/settings";
import { fmt } from "../lib/format";
import { Segmented } from "./ui";
import type { ModelId } from "../lib/api";

export const NAV = [
  { to: "/", label: "Vue d'ensemble", icon: LayoutDashboard, title: "Vue d'ensemble", subtitle: "Le churn en un coup d'œil" },
  { to: "/client", label: "Analyse client", icon: UserSearch, title: "Analyse client", subtitle: "Score, explication et actions pour un abonné" },
  { to: "/portefeuille", label: "Portefeuille", icon: UsersRound, title: "Portefeuille", subtitle: "Qui contacter, et à quel coût" },
  { to: "/modele", label: "Performance", icon: ChartColumn, title: "Performance du modèle", subtitle: "Comparaison et diagnostic des modèles" },
];

function Logo() {
  return (
    <div className="flex items-center gap-3 px-2">
      <span className="relative grid size-10 place-items-center rounded-xl bg-gradient-to-br from-brand-400 to-brand-700 shadow-lg shadow-brand-900/40">
        <svg viewBox="0 0 24 24" className="size-6 text-white" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round">
          <circle cx="12" cy="12" r="8" strokeOpacity={0.4} />
          <circle cx="12" cy="12" r="3.5" strokeOpacity={0.7} />
          <path d="M12 12 L18 6.5" />
        </svg>
        <span className="absolute right-1.5 bottom-2 size-2 rounded-full bg-rose-400 ring-2 ring-brand-700" />
      </span>
      <div>
        <div className="font-semibold tracking-tight text-white">Churn Radar</div>
        <div className="text-[11px] text-slate-400">Plateforme de fidélisation</div>
      </div>
    </div>
  );
}

function Sidebar({ onNavigate }: { onNavigate?: () => void }) {
  const { meta, threshold, ratio, error } = useSettings();
  return (
    <div className="flex h-full flex-col bg-ink-900 bg-[radial-gradient(ellipse_at_top_left,rgb(99_102_241/0.18),transparent_55%)] px-4 py-6">
      <Logo />
      <div className="mt-9 px-3 text-[11px] font-semibold uppercase tracking-wider text-slate-500">Navigation</div>
      <nav className="mt-3 space-y-1">
        {NAV.map(({ to, label, icon: I }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            onClick={onNavigate}
            className={({ isActive }) =>
              clsx(
                "group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors",
                isActive ? "text-white" : "text-slate-400 hover:bg-white/5 hover:text-slate-200",
              )
            }
          >
            {({ isActive }) => (
              <>
                {isActive && (
                  <motion.span
                    layoutId="nav-active"
                    className="absolute inset-0 rounded-xl bg-gradient-to-r from-brand-500/25 to-brand-500/5 ring-1 ring-inset ring-brand-400/30"
                    transition={{ type: "spring", stiffness: 420, damping: 36 }}
                  />
                )}
                <I className={clsx("relative size-[18px]", isActive ? "text-brand-300" : "text-slate-500 group-hover:text-slate-300")} />
                <span className="relative">{label}</span>
              </>
            )}
          </NavLink>
        ))}
      </nav>

      <div className="mt-auto space-y-3">
        <div className="rounded-2xl bg-white/[0.04] p-4 ring-1 ring-white/10">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-300">
            <SlidersHorizontal className="size-3.5 text-brand-300" /> Règle de décision
          </div>
          <dl className="mt-3 space-y-1.5 text-xs">
            <div className="flex justify-between text-slate-400">
              <dt>Seuil d'alerte</dt>
              <dd className="font-semibold tabular-nums text-white">{fmt.dec(threshold)}</dd>
            </div>
            <div className="flex justify-between text-slate-400">
              <dt>Coût départ / contact</dt>
              <dd className="font-semibold tabular-nums text-white">{fmt.dec(ratio, 1)} : 1</dd>
            </div>
          </dl>
        </div>
        <div className="flex items-center gap-2 px-2 text-[11px] text-slate-500">
          {error ? (
            <>
              <CircleAlert className="size-3.5 text-rose-400" /> API hors ligne
            </>
          ) : (
            <>
              <span className="relative flex size-2">
                <span className="absolute inline-flex size-full animate-ping rounded-full bg-emerald-400 opacity-60" />
                <span className="relative inline-flex size-2 rounded-full bg-emerald-400" />
              </span>
              {meta ? `${fmt.int(meta.dataset.n_test)} clients · modèles chargés` : "Connexion…"}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

function Topbar({ onMenu }: { onMenu: () => void }) {
  const { pathname } = useLocation();
  const page = NAV.find((n) => n.to === pathname) ?? NAV[0];
  const { meta, model, setModel } = useSettings();
  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/70 bg-canvas/80 backdrop-blur-xl">
      <div className="mx-auto flex max-w-[1400px] flex-wrap items-center gap-x-4 gap-y-3 px-4 py-3.5 sm:flex-nowrap sm:px-8">
        <button onClick={onMenu} className="grid size-10 place-items-center rounded-xl text-slate-600 hover:bg-slate-200/60 lg:hidden" aria-label="Ouvrir le menu">
          <Menu className="size-5" />
        </button>
        <AnimatePresence mode="wait">
          <motion.div
            key={page.to}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -6 }}
            transition={{ duration: 0.2 }}
            className="min-w-0"
          >
            <h1 className="truncate text-lg font-semibold tracking-tight text-slate-900">{page.title}</h1>
            <p className="hidden truncate text-[13px] text-slate-500 sm:block">{page.subtitle}</p>
          </motion.div>
        </AnimatePresence>
        <div className="flex w-full items-center gap-3 sm:ml-auto sm:w-auto">
          <span className="hidden text-xs font-medium text-slate-500 xl:inline">Modèle</span>
          <div className="w-full sm:w-[min(340px,42vw)]">
            <Segmented<ModelId>
              size="sm"
              layoutId="model-switch"
              value={model}
              onChange={setModel}
              options={(meta?.models ?? []).map((m) => ({ value: m.id, label: m.short, icon: m.final ? ShieldCheck : undefined }))}
            />
          </div>
        </div>
      </div>
    </header>
  );
}

export function Shell({ children }: { children: ReactNode }) {
  const [open, setOpen] = useState(false);
  const { error } = useSettings();
  return (
    <div className="min-h-dvh">
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-[264px] lg:block">
        <Sidebar />
      </aside>

      <AnimatePresence>
        {open && (
          <>
            <motion.div
              className="fixed inset-0 z-40 bg-slate-900/50 backdrop-blur-sm lg:hidden"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setOpen(false)}
            />
            <motion.aside
              className="fixed inset-y-0 left-0 z-50 w-[280px] lg:hidden"
              initial={{ x: -300 }}
              animate={{ x: 0 }}
              exit={{ x: -300 }}
              transition={{ type: "spring", stiffness: 380, damping: 38 }}
            >
              <button onClick={() => setOpen(false)} className="absolute top-6 right-4 z-10 text-slate-400 hover:text-white" aria-label="Fermer">
                <X className="size-5" />
              </button>
              <Sidebar onNavigate={() => setOpen(false)} />
            </motion.aside>
          </>
        )}
      </AnimatePresence>

      <div className="min-w-0 overflow-x-clip lg:pl-[264px]">
        <Topbar onMenu={() => setOpen(true)} />
        {error && (
          <div className="mx-auto mt-6 max-w-[1400px] px-4 sm:px-8">
            <div className="flex items-center gap-3 rounded-2xl border border-rose-200 bg-rose-50 px-5 py-4 text-sm text-rose-800">
              <CircleAlert className="size-5 shrink-0" /> {error}
            </div>
          </div>
        )}
        <main className="mx-auto max-w-[1400px] px-4 py-6 sm:px-8 sm:py-8">{children}</main>
      </div>
    </div>
  );
}

/** Transition commune à toutes les pages. */
export function Page({ children }: { children: ReactNode }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 18, filter: "blur(4px)" }}
      animate={{ opacity: 1, y: 0, filter: "blur(0px)" }}
      exit={{ opacity: 0, y: -10, filter: "blur(4px)" }}
      transition={{ duration: 0.38, ease: [0.22, 1, 0.36, 1] }}
    >
      {children}
    </motion.div>
  );
}
