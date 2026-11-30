export const INTEREST_OPTIONS = [
  {
    "value": "museums",
    "label": "Museums"
  },
  {
    "value": "history",
    "label": "History"
  },
  {
    "value": "art",
    "label": "Art galleries"
  },
  {
    "value": "architecture",
    "label": "Architecture"
  },
  {
    "value": "parks",
    "label": "Parks & gardens"
  },
  {
    "value": "nature",
    "label": "Nature"
  },
  {
    "value": "beaches",
    "label": "Beaches"
  },
  {
    "value": "zoos",
    "label": "Zoos"
  },
  {
    "value": "aquariums",
    "label": "Aquariums"
  },
  {
    "value": "monuments",
    "label": "Monuments & memorials"
  },
  {
    "value": "religious sites",
    "label": "Religious sites"
  },
  {
    "value": "sculptures",
    "label": "Sculptures"
  },
  {
    "value": "street art",
    "label": "Street art"
  },
  {
    "value": "waterfalls",
    "label": "Waterfalls"
  },
  {
    "value": "nature reserves",
    "label": "Nature reserves"
  },
  {
    "value": "national parks",
    "label": "National parks"
  },
  {
    "value": "viewpoints",
    "label": "Scenic views"
  },
  {
    "value": "churches",
    "label": "Churches"
  },
  {
    "value": "cathedrals",
    "label": "Cathedrals"
  },
  {
    "value": "mosques",
    "label": "Mosques"
  },
  {
    "value": "synagogues",
    "label": "Synagogues"
  },
  {
    "value": "entertainment",
    "label": "Entertainment venues"
  }
];

const INTEREST_ALIASES = {
  "museum": "museums",
  "museums": "museums",
  "history": "history",
  "historic": "history",
  "historical sites": "history",
  "architecture": "architecture",
  "art": "art",
  "gallery": "art",
  "galleries": "art",
  "art galleries": "art",
  "sculptures": "sculptures",
  "street art": "street art",
  "nature": "nature",
  "park": "parks",
  "parks": "parks",
  "garden": "parks",
  "gardens": "parks",
  "parks and gardens": "parks",
  "beach": "beaches",
  "beaches": "beaches",
  "waterfalls": "waterfalls",
  "nature reserves": "nature reserves",
  "national parks": "national parks",
  "viewpoints": "viewpoints",
  "scenic views": "viewpoints",
  "zoo": "zoos",
  "zoos": "zoos",
  "aquarium": "aquariums",
  "aquariums": "aquariums",
  "monument": "monuments",
  "monuments": "monuments",
  "memorials": "monuments",
  "religion": "religious sites",
  "religious sites": "religious sites",
  "churches": "churches",
  "cathedrals": "cathedrals",
  "mosques": "mosques",
  "synagogues": "synagogues",
  "theater": "entertainment",
  "theaters": "entertainment",
  "theatre": "entertainment",
  "theatres": "entertainment",
  "entertainment": "entertainment",
  "art_galleries": "art",
  "gardens_and_parks": "parks",
  "natural": "nature",
  "monuments_and_memorials": "monuments",
  "wall_painting": "street art",
  "nature_reserves": "nature reserves",
  "national_parks": "national parks",
  "view_points": "viewpoints",
  "theatres_and_entertainments": "entertainment"
};

export function normalizeInterests(values) {
  const selected = [];
  const unsupported = [];
  for (const value of Array.isArray(values) ? values : []) {
    if (typeof value !== "string") continue;
    const cleaned = value.trim().toLowerCase().replace(/\s+/g, " ");
    if (!cleaned) continue;
    const match = Object.hasOwn(INTEREST_ALIASES, cleaned)
      ? INTEREST_ALIASES[cleaned] : null;
    if (match) {
      if (!selected.includes(match)) selected.push(match);
    } else if (!unsupported.includes(cleaned)) {
      unsupported.push(cleaned);
    }
  }
  return { selected, unsupported };
}
