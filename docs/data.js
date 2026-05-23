// Merge Tactics — Season 8 troop data
// Edit TROOPS or EXCLUDED_TRAITS to update the roster.

const TROOPS = {
  "Goblins":           ["Goblin",    "Assassin"],
  "Goblin Demolisher": ["Goblin",    "Warrior"],
  "Bandit":            ["Ace",       "Assassin"],
  "Prince":            ["Noble",     "Warrior"],
  "Golden Knight":     ["Noble",     "Assassin"],
  "Royal Ghost":       ["Assassin",  "Undead"],
  "Musketeer":         ["Marksman",  "Noble"],
  "Princess":          ["Noble",     "Hinder"],
  "Knight":            ["Tank",      "Noble"],
  "Goblin Machine":    ["Superstar", "Goblin"],
  "Valkyrie":          ["Tank",      "Clan"],
  "Barbarians":        ["Clan",      "Warrior"],
  "Archer Queen":      ["Clan",      "Superstar"],
  "Archers":           ["Marksman",  "Clan"],
  "Dart Goblin":       ["Goblin",    "Marksman"],
  "Giant":             ["Superstar", "Titan"],
  "Royal Giant":       ["Titan",     "Marksman"],
  "Monk":              ["Tank",      "Ace"],
  "P.E.K.K.A":         ["Superstar", "Ace"],
  "Witch":             ["Hinder",    "Undead"],
  "Executioner":       ["Ace",       "Hinder"],
  "Skeleton King":     ["Undead",    "Warrior"],
  "Giant Skeleton":    ["Tank",      "Undead"],
  "Baby Dragon":       ["Dragon",    "Fire"],
  "Skeleton Dragons":  ["Undead",    "Dragon"],
  "Wizard":            ["Hinder",    "Fire"],
};

const TROOP_NAMES = Object.keys(TROOPS);
const ALL_TRAITS = [...new Set(Object.values(TROOPS).flat())].sort();
const EXCLUDED_TRAITS = new Set(["Goblin"]);

// Curated trait colors (consistent palette for the UI)
const TRAIT_COLORS = {
  "Ace":       "#f59e0b",  // amber
  "Assassin":  "#7c3aed",  // violet
  "Clan":      "#ef4444",  // red
  "Dragon":    "#f97316",  // orange
  "Fire":      "#dc2626",  // crimson
  "Goblin":    "#84cc16",  // lime (filtered)
  "Hinder":    "#3b82f6",  // blue
  "Marksman":  "#06b6d4",  // cyan
  "Noble":     "#eab308",  // yellow
  "Superstar": "#ec4899",  // pink
  "Tank":      "#64748b",  // slate
  "Titan":     "#a16207",  // bronze
  "Undead":    "#10b981",  // emerald
  "Warrior":   "#b45309",  // dark amber
};
