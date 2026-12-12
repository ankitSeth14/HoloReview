import { useState } from "react";
import { Layout, type Tab } from "./components/Layout";
import { DashboardPage } from "./pages/DashboardPage";
import { NewAuditPage } from "./pages/NewAuditPage";
import { AuditResultsPage } from "./pages/AuditResultsPage";
import { useAudit } from "./hooks/useAudit";

export default function App() {
  const [tab, setTab] = useState<Tab>("dashboard");
  const {
    loading,
    error,
    result,
    setResult,
    history,
    runAudit,
    clearError,
  } = useAudit();

  return (
    <Layout
      activeTab={tab}
      hasResult={result !== null}
      onTabChange={setTab}
    >
      {tab === "dashboard" && (
        <DashboardPage
          history={history}
          onStartNew={() => setTab("new")}
          onSelectAudit={(audit) => {
            setResult(audit);
            setTab("results");
          }}
        />
      )}
      {tab === "new" && (
        <NewAuditPage
          error={error}
          loading={loading}
          onClearError={clearError}
          onSubmit={async (payload) => {
            const response = await runAudit(payload);
            if (response) setTab("results");
          }}
        />
      )}
      {tab === "results" && result && <AuditResultsPage audit={result} />}
    </Layout>
  );
}
