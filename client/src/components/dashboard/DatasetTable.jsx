import Card from "../common/Card";

const DatasetTable = ({ datasets }) => (
  <Card title="Dataset overview" subtitle="A quick view of your latest uploads.">
    {datasets.length > 0 ? (
      <div className="table-wrap">
        <table className="data-table min-w-full">
          <thead>
            <tr>
              <th>Dataset</th>
              <th>Source</th>
              <th className="numeric-cell">Records</th>
              <th className="numeric-cell">Complete</th>
              <th>Last updated</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {datasets.map((dataset) => (
              <tr key={dataset.id}>
                <td className="font-semibold">{dataset.name}</td>
                <td className="text-gray-500">{dataset.source}</td>
                <td className="numeric-cell">{dataset.records}</td>
                <td className="numeric-cell font-semibold">{dataset.quality}%</td>
                <td className="text-gray-500">{dataset.lastUpdated}</td>
                <td>
                  <span className={`status-pill ${dataset.status === "Healthy" ? "status-good" : dataset.status === "Critical" ? "status-critical" : "status-attention"}`}>
                    <span aria-hidden="true">{dataset.status === "Healthy" ? "✓" : dataset.status === "Critical" ? "!" : "•"}</span>
                    {dataset.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    ) : (
      <div className="rounded-xl border border-dashed border-gray-300 bg-gray-50 px-5 py-9 text-center">
        <p className="font-semibold text-[var(--color-text-main)]">No datasets yet</p>
        <p className="mt-1 text-sm text-gray-500">Upload a CSV to see its quality and activity here.</p>
      </div>
    )}
  </Card>
);

export default DatasetTable;
