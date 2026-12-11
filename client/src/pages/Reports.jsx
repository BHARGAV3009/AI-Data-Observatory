import { useEffect, useState } from "react";
import PageHeader from "../components/common/PageHeader";
import Card from "../components/common/Card";
import { api } from "../services/api";

const Reports = () => {
  const [datasets, setDatasets] = useState([]);
  const [error, setError] = useState("");
  useEffect(() => {
    api
      .get("/datasets")
      .then(({ datasets: items }) => setDatasets(items))
      .catch((e) => setError(e.message));
  }, []);
  return (
    <div className="space-y-6">
      <PageHeader
        title="Reports"
        subtitle="Download a dataset profile with its checks and limitations."
        breadcrumbs={[{ label: "Home", href: "/" }, { label: "Reports" }]}
      />
      {error && (
        <p role="alert" className="text-sm text-red-700">
          {error}
        </p>
      )}
      {datasets.map((dataset) => (
        <Card key={dataset.id} title={dataset.name}>
          <p className="mb-3 text-sm text-gray-600">
            {dataset.rowCount.toLocaleString()} rows ·{" "}
            {dataset.quality.completeness}% complete
          </p>
          <a
            className="inline-flex items-center justify-center h-[25px] px-3 font-medium text-sm text-white bg-blue-400 hover:bg-blue-500 rounded-xl whitespace-nowrap"
            href={`/api/datasets/${dataset.id}/report`}
            download
          >
            Download JSON report
          </a>
        </Card>
      ))}
      {!datasets.length && !error && (
        <Card title="No reports yet">
          <p className="text-sm text-gray-500">
            Upload a CSV to create a dataset report.
          </p>
        </Card>
      )}
    </div>
  );
};

export default Reports;
