import { Route, Routes, useLocation, Navigate } from "react-router";
import { AnimatePresence, MotionConfig } from "motion/react";
import { Shell } from "./components/Shell";
import { Overview } from "./pages/Overview";
import { ClientPage } from "./pages/Client";
import { PortfolioPage } from "./pages/Portfolio";
import { ModelPage } from "./pages/Model";

export function App() {
  const location = useLocation();
  return (
    <MotionConfig reducedMotion="user">
      <Shell>
        <AnimatePresence mode="wait">
          <Routes location={location} key={location.pathname}>
            <Route path="/" element={<Overview />} />
            <Route path="/client" element={<ClientPage />} />
            <Route path="/portefeuille" element={<PortfolioPage />} />
            <Route path="/modele" element={<ModelPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </AnimatePresence>
      </Shell>
    </MotionConfig>
  );
}
