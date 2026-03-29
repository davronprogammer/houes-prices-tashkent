import { DISTRICT_COORDINATES } from "./constants";

export function parseRow(row) {
  return {
    id: row.id,
    district: row.district || "Unknown",
    price: Number(row.price_usd || row.price || 0),
    rooms: Number(row.rooms || 0),
    area: Number(row.area_m2 || row.area || 0),
    year: Number(row.year || 0),
    amenities: Number(row.amenity_score || row.amenities || 0),
    condition: row.condition || "Unknown",
    furniture: row.furniture || "Unknown",
    season: row.season || "Unknown",
    quarter: row.quarter || "Unknown",
    priceCategory: row.price_category || "Unknown",
    districtAveragePrice: Number(row.district_avg_price || 0),
    pricePerM2: Number(row.price_per_m2 || 0),
    internet: row.internet || "No",
    parking: row.parking || "No",
    elevator: row.elevator || "No",
    latitude: row.latitude ? Number(row.latitude) : undefined,
    longitude: row.longitude ? Number(row.longitude) : undefined,
  };
}

export function deriveDomainValues(rows) {
  const prices = rows.map((item) => item.price);
  const areas = rows.map((item) => item.area);

  return {
    districts: [...new Set(rows.map((item) => item.district))].sort(),
    roomOptions: [...new Set(rows.map((item) => item.rooms))].filter(Boolean).sort((a, b) => a - b),
    years: [...new Set(rows.map((item) => item.year))].filter(Boolean).sort((a, b) => a - b),
    maxAmenities: Math.max(...rows.map((item) => item.amenities), 0),
    priceRange: [Math.min(...prices), Math.max(...prices)],
    areaRange: [Math.min(...areas), Math.max(...areas)],
  };
}

export function filterRows(rows, filters) {
  return rows.filter((item) => {
    const districtMatch = !filters.districts.length || filters.districts.includes(item.district);
    const roomMatch = !filters.rooms.length || filters.rooms.includes(item.rooms);
    const priceMatch = item.price >= filters.priceRange[0] && item.price <= filters.priceRange[1];
    const areaMatch = item.area >= filters.areaRange[0] && item.area <= filters.areaRange[1];
    const yearMatch = !filters.years.length || filters.years.includes(item.year);

    return districtMatch && roomMatch && priceMatch && areaMatch && yearMatch;
  });
}

function median(values) {
  if (!values.length) return 0;
  const sorted = values.toSorted((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

export function computeKpis(rows) {
  if (!rows.length) {
    return {
      averagePrice: 0,
      medianPrice: 0,
      expensiveDistrict: "N/A",
      cheapestDistrict: "N/A",
      avgArea: 0,
      avgAmenities: 0,
    };
  }

  const districtStats = Object.values(
    rows.reduce((acc, item) => {
      if (!acc[item.district]) {
        acc[item.district] = { district: item.district, total: 0, count: 0 };
      }
      acc[item.district].total += item.price;
      acc[item.district].count += 1;
      return acc;
    }, {}),
  ).map((item) => ({ ...item, average: item.total / item.count }));

  const sortedDistricts = districtStats.toSorted((a, b) => b.average - a.average);
  const prices = rows.map((item) => item.price);

  return {
    averagePrice: prices.reduce((sum, value) => sum + value, 0) / prices.length,
    medianPrice: median(prices),
    expensiveDistrict: sortedDistricts[0]?.district || "N/A",
    cheapestDistrict: sortedDistricts.at(-1)?.district || "N/A",
    avgArea: rows.reduce((sum, item) => sum + item.area, 0) / rows.length,
    avgAmenities: rows.reduce((sum, item) => sum + item.amenities, 0) / rows.length,
  };
}

export function buildDistrictPriceData(rows, order = "desc") {
  const aggregated = Object.values(
    rows.reduce((acc, item) => {
      if (!acc[item.district]) {
        acc[item.district] = { district: item.district, total: 0, count: 0 };
      }
      acc[item.district].total += item.price;
      acc[item.district].count += 1;
      return acc;
    }, {}),
  ).map((item) => ({
    district: item.district,
    averagePrice: Math.round(item.total / item.count),
    listings: item.count,
  }));

  return aggregated.toSorted((a, b) =>
    order === "asc" ? a.averagePrice - b.averagePrice : b.averagePrice - a.averagePrice,
  );
}

export function buildYearlyTrendData(rows) {
  const grouped = rows.reduce((acc, item) => {
    const key = item.year;
    if (!acc[key]) {
      acc[key] = { year: item.year, totalPrice: 0, totalArea: 0, count: 0 };
    }
    acc[key].totalPrice += item.price;
    acc[key].totalArea += item.area;
    acc[key].count += 1;
    return acc;
  }, {});

  return Object.values(grouped)
    .map((item) => ({
      year: item.year,
      averagePrice: Math.round(item.totalPrice / item.count),
      averageArea: Math.round(item.totalArea / item.count),
      listings: item.count,
    }))
    .toSorted((a, b) => a.year - b.year);
}

export function buildDistributionData(rows, bins = 10) {
  if (!rows.length) return [];
  const prices = rows.map((item) => item.price);
  const min = Math.min(...prices);
  const max = Math.max(...prices);
  const width = Math.max(1, Math.ceil((max - min) / bins));
  const distribution = Array.from({ length: bins }, (_, index) => ({
    bucket: `${min + index * width}-${min + (index + 1) * width}`,
    count: 0,
    midpoint: min + index * width + width / 2,
  }));

  for (const price of prices) {
    const index = Math.min(distribution.length - 1, Math.floor((price - min) / width));
    distribution[index].count += 1;
  }

  return distribution;
}

export function buildScatterData(rows) {
  return rows.map((item) => ({
    x: item.rooms,
    y: item.price,
    z: Math.max(item.area / 8, 6),
    district: item.district,
    area: item.area,
    pricePerM2: item.pricePerM2,
  }));
}

export function buildHeatmapData(rows) {
  const grouped = rows.reduce((acc, item) => {
    const key = `${item.district}-${item.year}`;
    if (!acc[key]) {
      acc[key] = { district: item.district, year: item.year, total: 0, count: 0 };
    }
    acc[key].total += item.price;
    acc[key].count += 1;
    return acc;
  }, {});

  return Object.values(grouped)
    .map((item) => ({
      district: item.district,
      year: item.year,
      averagePrice: Math.round(item.total / item.count),
    }))
    .toSorted((a, b) => a.year - b.year || a.district.localeCompare(b.district));
}

export function buildPriceCategoryData(rows) {
  return Object.entries(
    rows.reduce((acc, item) => {
      acc[item.priceCategory] = (acc[item.priceCategory] || 0) + 1;
      return acc;
    }, {}),
  ).map(([name, value]) => ({ name, value }));
}

export function buildAmenitiesData(rows) {
  const labels = [
    ["Internet", "internet"],
    ["Parking", "parking"],
    ["Elevator", "elevator"],
    ["Furnished", "furniture"],
  ];

  return labels.map(([name, key]) => ({
    name,
    value: rows.filter((item) => {
      if (key === "furniture") return item.furniture !== "None" && item.furniture !== "Unknown";
      return item[key] === "Yes";
    }).length,
  }));
}

export function buildMapPoints(rows) {
  const aggregated = rows.reduce((acc, item) => {
    if (!acc[item.district]) {
      acc[item.district] = { district: item.district, total: 0, count: 0 };
    }
    acc[item.district].total += item.price;
    acc[item.district].count += 1;
    return acc;
  }, {});

  return Object.values(aggregated).map((item) => {
    const coordinate = DISTRICT_COORDINATES[item.district] || DISTRICT_COORDINATES.Unknown;
    return {
      district: item.district,
      x: coordinate.x,
      y: coordinate.y,
      averagePrice: Math.round(item.total / item.count),
      listings: item.count,
    };
  });
}

export function generateInsights(rows, kpis) {
  if (!rows.length) return [];

  const byYear = buildYearlyTrendData(rows);
  const districtRanking = buildDistrictPriceData(rows, "desc");
  const strongestTrend = byYear.at(-1);

  return [
    {
      title: "Market pulse",
      description: `${strongestTrend?.year || "Current"} inventory averages ${Math.round(
        kpis.averagePrice,
      )} USD, with ${Math.round(kpis.avgArea)} m² apartments driving the most visible demand.`,
    },
    {
      title: "Premium district",
      description: `${districtRanking[0]?.district || "N/A"} leads the filtered view, staying ahead of ${districtRanking[1]?.district || "the pack"} on average monthly pricing.`,
    },
    {
      title: "Value signal",
      description: `${kpis.cheapestDistrict} currently offers the softest pricing in the selected slice, making it the strongest affordability pocket.`,
    },
  ];
}
