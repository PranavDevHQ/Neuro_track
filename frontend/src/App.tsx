import { ReactNode } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { getToken } from "./api";
import { AllocationPage } from "./pages/AllocationPage";
import { CaseDetailPage } from "./pages/CaseDetailPage";
import { DecisionLogPage } from "./pages/DecisionLogPage";
import { DifferencePage } from "./pages/DifferencePage";
import { LoginPage } from "./pages/LoginPage";
import { PortfolioPage } from "./pages/PortfolioPage";
import { RankVsAllocatePage } from "./pages/RankVsAllocatePage";

function RequireAuth({ children }: { children: ReactNode }) {
  if (!getToken()) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/"
          element={
            <RequireAuth>
              <PortfolioPage />
            </RequireAuth>
          }
        />
        <Route
          path="/cases/:businessId"
          element={
            <RequireAuth>
              <CaseDetailPage />
            </RequireAuth>
          }
        />
        <Route
          path="/rank-vs-allocate"
          element={
            <RequireAuth>
              <RankVsAllocatePage />
            </RequireAuth>
          }
        />
        <Route
          path="/allocation"
          element={
            <RequireAuth>
              <AllocationPage />
            </RequireAuth>
          }
        />
        <Route
          path="/decisions"
          element={
            <RequireAuth>
              <DecisionLogPage />
            </RequireAuth>
          }
        />
        <Route
          path="/difference"
          element={
            <RequireAuth>
              <DifferencePage />
            </RequireAuth>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
