import { useEffect, useState } from "react";
import PageHeader from "../components/common/PageHeader";
import KPIGrid from "../components/dashboard/KPIGrid";
import QualityOverview from "../components/dashboard/QualityOverview";
import DatasetTable from "../components/dashboard/DatasetTable";
import RecentActivity from "../components/dashboard/RecentActivity";
import QuickActions from "../components/dashboard/QuickActions";
import { api } from "../services/api";

const formatTime = (value) => {
  const elapsedMinutes = Math.floor((Date.now() - new Date(value).getTime()) / 60000);
  if (!Number.isFinite(elapsedMinutes) || elapsedMinutes < 1) return "Just now";
  if (elapsedMinutes < 60) return `${elapsedMinutes} min ago`;
  const hours = Math.floor(elapsedMinutes / 60);
  if (hours < 24) return `${hours} hr${hours === 1 ? "" : "s"} ago`;
  return `${Math.floor(hours / 24)} day(s) ago`;
};

const Dashboard = () => {
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/datasets/dashboard/summary")
      .then(setSummary)
      .catch((requestError) => setError(requestError.message));
  }, []);

  const datasets = (summary?.datasets || []).map((dataset) => ({
    id: dataset.id,
    name: dataset.name,
    source: "CSV upload",
    records: dataset.rowCount.toLocaleString(),
    quality: dataset.quality.completeness,
    lastUpdated: formatTime(dataset.createdAt),
    status: dataset.quality.issueCount ? "Warning" : "Healthy",
  }));
  const stats = [
    { title: "Total Datasets", value: summary?.totalDatasets ?? "—" },
    { title: "Average Completeness", value: summary ? `${summary.qualityScore}%` : "—" },
    { title: "Total Rows Profiled", value: summary?.totalRows?.toLocaleString() ?? "—" },
    { title: "Data Issues", value: summary?.issueCount ?? "—" },
  ];
  const metrics = [
    { label: "Average Completeness", score: summary?.qualityScore ?? 0, color: "bg-blue-600" },
    { label: "Datasets with findings", score: summary?.totalDatasets ? Math.round((datasets.filter((item) => item.status === "Warning").length / summary.totalDatasets) * 100) : 0, color: "bg-orange-500" },
  ];
  const activities = (summary?.recentActivities || []).map((activity) => ({ ...activity, timestamp: formatTime(activity.timestamp) }));

  return (
    <div className="space-y-6">
      <PageHeader
        title="Data Observatory"
        subtitle="Intelligent Platform for Enterprise Data Observability and Analytics"
        breadcrumbs={[{ label: "Home", href: "/" }, { label: "Dashboard" }]}
      />

      {/* KPI Section */}
      {error && <p role="alert" className="rounded bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      <KPIGrid stats={stats} />

      {/* Overview Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <DatasetTable datasets={datasets} />
        </div>
        <div className="lg:col-span-1">
          <QualityOverview metrics={metrics} />
        </div>
      </div>

      {/* Activity & Actions Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 pb-8">
        <RecentActivity activities={activities} />
        <QuickActions />
      </div>
    </div>
  );
};

export default Dashboard;
