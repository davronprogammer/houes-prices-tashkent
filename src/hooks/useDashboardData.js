import { useEffect, useMemo, useState } from "react";
import Papa from "papaparse";
import { parseRow, deriveDomainValues } from "../lib/data-utils";

export function useDashboardData() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let isActive = true;

    async function loadData() {
      try {
        const response = await fetch("/final_dataset_ijara.csv");
        const csvText = await response.text();
        const parsed = Papa.parse(csvText, { header: true, skipEmptyLines: true });
        const normalized = parsed.data.map(parseRow).filter((item) => item.price && item.district);

        if (isActive) {
          setRows(normalized);
          setLoading(false);
        }
      } catch (loadError) {
        if (isActive) {
          setError("Unable to load dashboard dataset.");
          setLoading(false);
        }
      }
    }

    loadData();

    return () => {
      isActive = false;
    };
  }, []);

  const domain = useMemo(() => (rows.length ? deriveDomainValues(rows) : null), [rows]);

  return { rows, domain, loading, error };
}
