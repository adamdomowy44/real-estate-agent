#!/usr/bin/env node
/**
 * Generator natywnego, w pełni kastomizowalnego projektu OpenPencil v0.8.6 (.op)
 * dla Szablonu A — Dolny pasek kart + drill-down (Bottom Tab Bar)
 * ze specyfikacji szablony_mobile.md.
 *
 * Użycie:
 *   node generate_szablon_a.mjs [--params szablon-a-params.json] [--out ../exports/szablon-a-bottom-tab.op]
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const SCREEN_W = 390;
const SCREEN_H = 844;
const SCREEN_GAP = 80;

function parseArgs(argv) {
  const args = {};
  for (let i = 2; i < argv.length; i++) {
    if (argv[i].startsWith("--") && i + 1 < argv.length) {
      args[argv[i].slice(2)] = argv[i + 1];
      i++;
    }
  }
  return args;
}

const cli = parseArgs(process.argv);
const paramsPath = path.resolve(cli.params || path.join(__dirname, "szablon-a-params.json"));
const outPath = path.resolve(
  cli.out || path.join(__dirname, "..", "exports", "szablon-a-bottom-tab.op"),
);
const cfg = JSON.parse(fs.readFileSync(paramsPath, "utf8"));

// Szablon A design tokens are the single source of truth (colours, typography, touch size).
const tokensPath = cli.tokens
  ? path.resolve(cli.tokens)
  : path.join(__dirname, "design-tokens.json");
const tokens = JSON.parse(fs.readFileSync(tokensPath, "utf8"));

const FONT = tokens.typography?.fontFamily || cfg.brand?.font_family || "Inter";
const PRIMARY_LIGHT = tokens.colors?.primary?.light || cfg.brand?.primary_light || "#0F62FE";
const PRIMARY_DARK = tokens.colors?.primary?.dark || cfg.brand?.primary_dark || "#4589FF";
const TOUCH = Number(tokens.touchTargetPt) || 48;

let seq = 0;
const uid = (p) => `${p}${++seq}`;

const solid = (color) => [{ type: "solid", color }];
const border = (color, thickness = 1) => ({ thickness, fill: solid(color) });

// --- Semantyczne tokeny z sekcji 2.1–2.3 szablony_mobile.md (Light + Dark) ---
const themes = { Mode: ["Light", "Dark"] };
const themedColor = (light, dark) => ({
  type: "color",
  value: [
    { value: light, theme: { Mode: "Light" } },
    { value: dark, theme: { Mode: "Dark" } },
  ],
});

const variables = {
  primary: themedColor(PRIMARY_LIGHT, PRIMARY_DARK),
  "primary-soft": themedColor("#EDF5FF", "#1C2E4A"),
  "on-primary": { type: "color", value: "#FFFFFF" },
  surface: themedColor("#FFFFFF", "#161616"),
  "surface-variant": themedColor("#F4F4F4", "#262626"),
  outline: themedColor("#E0E0E0", "#393939"),
  text: themedColor("#161616", "#F4F4F4"),
  "text-secondary": themedColor("#525252", "#C6C6C6"),
  success: themedColor("#24A148", "#42BE65"),
  "success-soft": themedColor("#DEFBE6", "#163822"),
  warning: { type: "color", value: "#F1C21B" },
  "warning-text": themedColor("#7A5900", "#F1C21B"),
  "warning-soft": themedColor("#FFF8E1", "#3A300C"),
  danger: themedColor("#DA1E28", "#FA4D56"),
  "danger-soft": themedColor("#FFF1F1", "#3F1A1D"),
  scrim: themedColor("#00000066", "#00000099"),
  "skeleton-base": themedColor("#E5E7EB", "#333333"),
  "skeleton-hi": themedColor("#F0F2F5", "#2D2D2D"),

  "space-4": { type: "number", value: 4 },
  "space-8": { type: "number", value: 8 },
  "space-12": { type: "number", value: 12 },
  "space-16": { type: "number", value: 16 },
  "space-24": { type: "number", value: 24 },
  "space-32": { type: "number", value: 32 },
  "space-48": { type: "number", value: 48 },

  "radius-sm": { type: "number", value: 8 },
  "radius-md": { type: "number", value: 12 },
  "radius-lg": { type: "number", value: 16 },
  "radius-sheet": { type: "number", value: 24 },
  "radius-full": { type: "number", value: 999 },

  "type-display": { type: "number", value: 28 },
  "type-title-l": { type: "number", value: 22 },
  "type-title-m": { type: "number", value: 17 },
  "type-body": { type: "number", value: 16 },
  "type-label": { type: "number", value: 14 },
  "type-caption": { type: "number", value: 12 },
};

// --- Pomocniki budowania węzłów (zgodne ze schema.md & interactivity.md) ---
function txt(
  name,
  content,
  {
    size = 16,
    weight = 400,
    color = "$text",
    lineHeight = 1.35,
    align = "left",
    width = "fit_content",
    growth = "auto",
  } = {},
) {
  return {
    type: "text",
    id: uid("t"),
    name,
    content: String(content),
    fontFamily: FONT,
    fontSize: size,
    fontWeight: weight,
    lineHeight,
    letterSpacing: 0,
    textAlign: align,
    textGrowth: width === "fill_container" ? "fixed-width" : growth,
    width,
    height: "fit_content",
    fill: solid(color),
  };
}

function icon(name, iconName, { size = 20, color = "$text" } = {}) {
  return {
    type: "icon_font",
    id: uid("i"),
    name,
    iconFontName: iconName,
    iconFontFamily: "lucide",
    width: size,
    height: size,
    fill: solid(color),
  };
}

function divider(name) {
  return {
    type: "rectangle",
    id: uid("d"),
    name,
    width: "fill_container",
    height: 1,
    fill: solid("$outline"),
  };
}

function badge(name, label, tone = "primary") {
  const toneMap = {
    primary: { bg: "$primary-soft", fg: "$primary" },
    success: { bg: "$success-soft", fg: "$success" },
    warning: { bg: "$warning-soft", fg: "$warning-text" },
    danger: { bg: "$danger-soft", fg: "$danger" },
    neutral: { bg: "$surface-variant", fg: "$text-secondary" },
  };
  const { bg, fg } = toneMap[tone] || toneMap.neutral;
  return {
    type: "frame",
    id: uid("b"),
    name,
    width: "fit_content",
    height: 24,
    layout: "horizontal",
    padding: [0, 10],
    justifyContent: "center",
    alignItems: "center",
    cornerRadius: 999,
    fill: solid(bg),
    children: [txt(`${name}/Label`, label, { size: 12, weight: 600, color: fg, lineHeight: 1.2 })],
  };
}

function iconButton(name, iconName, { color = "$text", bg = "$surface-variant", events } = {}) {
  return {
    type: "frame",
    id: uid("b"),
    name,
    width: TOUCH,
    height: TOUCH,
    layout: "horizontal",
    justifyContent: "center",
    alignItems: "center",
    cornerRadius: 12,
    fill: bg ? solid(bg) : [],
    ...(events ? { events } : {}),
    children: [icon(`${name}/Icon`, iconName, { size: 20, color })],
  };
}

function primaryButton(name, label, { iconName, events, variant = "primary" } = {}) {
  const isPrimary = variant === "primary";
  const isDanger = variant === "danger";
  const fillColor = isPrimary ? "$primary" : isDanger ? "$danger-soft" : "$surface-variant";
  const textColor = isPrimary ? "$on-primary" : isDanger ? "$danger" : "$text";
  const children = [];
  if (iconName) children.push(icon(`${name}/Icon`, iconName, { size: 18, color: textColor }));
  children.push(txt(`${name}/Label`, label, { size: 15, weight: 600, color: textColor, lineHeight: 1.2 }));

  return {
    type: "frame",
    id: uid("b"),
    name,
    width: "fill_container",
    height: 48,
    layout: "horizontal",
    gap: 8,
    padding: [0, 16],
    justifyContent: "center",
    alignItems: "center",
    cornerRadius: 12,
    fill: solid(fillColor),
    ...(isDanger ? { stroke: border("$danger", 1) } : {}),
    ...(events ? { events } : {}),
    children,
  };
}

// --- Komponenty wspólne z sekcji 2.4 szablony_mobile.md ---
function buildStatusBar(prefix) {
  return {
    type: "frame",
    id: uid("f"),
    name: `${prefix}/StatusBar`,
    role: "status-bar",
    width: "fill_container",
    height: 47,
    layout: "horizontal",
    padding: [0, 20, 0, 24],
    justifyContent: "space_between",
    alignItems: "center",
    fill: [],
    children: [
      txt(`${prefix}/StatusBar/Time`, "9:41", { size: 15, weight: 600, color: "$text", lineHeight: 1.2 }),
      {
        type: "frame",
        id: uid("f"),
        name: `${prefix}/StatusBar/Icons`,
        width: "fit_content",
        height: "fit_content",
        layout: "horizontal",
        gap: 6,
        alignItems: "center",
        fill: [],
        children: [
          icon(`${prefix}/StatusBar/Signal`, "signal", { size: 15, color: "$text" }),
          icon(`${prefix}/StatusBar/Wifi`, "wifi", { size: 15, color: "$text" }),
          icon(`${prefix}/StatusBar/Battery`, "battery-full", { size: 17, color: "$text" }),
        ],
      },
    ],
  };
}

function buildHomeIndicator(prefix) {
  return {
    type: "frame",
    id: uid("f"),
    name: `${prefix}/HomeIndicator`,
    width: "fill_container",
    height: 34,
    layout: "horizontal",
    padding: [16, 0, 8, 0],
    justifyContent: "center",
    alignItems: "center",
    fill: [],
    children: [
      {
        type: "rectangle",
        id: uid("r"),
        name: `${prefix}/HomeIndicator/Pill`,
        width: 134,
        height: 5,
        cornerRadius: 999,
        fill: solid("$text"),
        opacity: 0.28,
      },
    ],
  };
}

function buildTabBar(prefix, activeIndex, currentRoute) {
  const mods = cfg.modules.slice(0, 4);
  const tabNodes = mods.map((m, idx) => {
    const isActive = idx === activeIndex;
    const color = isActive ? "$primary" : "$text-secondary";
    const events =
      m.route && m.route !== currentRoute
        ? { onTap: [{ replace: JSON.stringify(m.route) }] }
        : undefined;

    const iconRowChildren = [icon(`${prefix}/TabBar/${m.id}/Icon`, m.icon, { size: 22, color })];
    if (m.badge) {
      iconRowChildren.push({
        type: "frame",
        id: uid("b"),
        name: `${prefix}/TabBar/${m.id}/Badge`,
        width: "fit_content",
        height: 16,
        layout: "horizontal",
        padding: [0, 5],
        justifyContent: "center",
        alignItems: "center",
        cornerRadius: 999,
        fill: solid("$danger"),
        children: [
          txt(`${prefix}/TabBar/${m.id}/BadgeVal`, m.badge, {
            size: 10,
            weight: 700,
            color: "$on-primary",
            lineHeight: 1.1,
          }),
        ],
      });
    }

    return {
      type: "frame",
      id: uid("b"),
      name: `${prefix}/TabBar/Tab_${m.label}`,
      width: "fill_container",
      height: 49,
      layout: "vertical",
      gap: 3,
      padding: [6, 4, 4, 4],
      justifyContent: "center",
      alignItems: "center",
      fill: [],
      ...(events ? { events } : {}),
      children: [
        {
          type: "frame",
          id: uid("f"),
          name: `${prefix}/TabBar/${m.id}/IconRow`,
          width: "fit_content",
          height: 22,
          layout: "horizontal",
          gap: 3,
          alignItems: "center",
          fill: [],
          children: iconRowChildren,
        },
        txt(`${prefix}/TabBar/${m.id}/Label`, m.label, {
          size: 11,
          weight: isActive ? 600 : 400,
          color,
          lineHeight: 1.2,
          align: "center",
        }),
      ],
    };
  });

  return {
    type: "frame",
    id: uid("f"),
    name: `${prefix}/TabBar`,
    role: "navigation",
    width: "fill_container",
    height: 83,
    layout: "vertical",
    fill: solid("$surface"),
    stroke: border("$outline", { top: 1, right: 0, bottom: 0, left: 0 }),
    children: [
      {
        type: "frame",
        id: uid("f"),
        name: `${prefix}/TabBar/Items`,
        width: "fill_container",
        height: 49,
        layout: "horizontal",
        padding: [0, 8],
        alignItems: "center",
        fill: [],
        children: tabNodes,
      },
      buildHomeIndicator(prefix),
    ],
  };
}

function buildTopBarLarge(prefix, title, subtitle, rightActions = []) {
  return {
    type: "frame",
    id: uid("f"),
    name: `${prefix}/TopAppBar`,
    width: "fill_container",
    height: "fit_content",
    layout: "horizontal",
    padding: [6, 16, 12, 16],
    justifyContent: "space_between",
    alignItems: "center",
    fill: [],
    children: [
      {
        type: "frame",
        id: uid("f"),
        name: `${prefix}/TopAppBar/TitleCol`,
        width: "fill_container",
        height: "fit_content",
        layout: "vertical",
        gap: 2,
        fill: [],
        children: [
          txt(`${prefix}/TopAppBar/Title`, title, {
            size: 22,
            weight: 600,
            color: "$text",
            lineHeight: 1.25,
          }),
          ...(subtitle
            ? [
                txt(`${prefix}/TopAppBar/Subtitle`, subtitle, {
                  size: 12,
                  weight: 400,
                  color: "$text-secondary",
                  lineHeight: 1.3,
                }),
              ]
            : []),
        ],
      },
      ...(rightActions.length > 0
        ? [
            {
              type: "frame",
              id: uid("f"),
              name: `${prefix}/TopAppBar/Actions`,
              width: "fit_content",
              height: "fit_content",
              layout: "horizontal",
              gap: 8,
              alignItems: "center",
              fill: [],
              children: rightActions,
            },
          ]
        : []),
    ],
  };
}

function buildTopBarBack(prefix, title, backLabel, rightNode = null) {
  return {
    type: "frame",
    id: uid("f"),
    name: `${prefix}/TopAppBar`,
    width: "fill_container",
    height: 56,
    layout: "horizontal",
    padding: [6, 16],
    justifyContent: "space_between",
    alignItems: "center",
    fill: solid("$surface"),
    stroke: border("$outline", { top: 0, right: 0, bottom: 1, left: 0 }),
    children: [
      {
        type: "frame",
        id: uid("b"),
        name: `${prefix}/TopAppBar/BackBtn`,
        width: "fit_content",
        height: TOUCH,
        layout: "horizontal",
        gap: 4,
        padding: [0, 8, 0, 0],
        alignItems: "center",
        fill: [],
        events: { onTap: [{ pop: null }] },
        children: [
          icon(`${prefix}/TopAppBar/BackIcon`, "chevron-left", { size: 20, color: "$primary" }),
          txt(`${prefix}/TopAppBar/BackLabel`, backLabel, {
            size: 15,
            weight: 500,
            color: "$primary",
            lineHeight: 1.2,
          }),
        ],
      },
      txt(`${prefix}/TopAppBar/Title`, title, {
        size: 16,
        weight: 600,
        color: "$text",
        lineHeight: 1.25,
        align: "center",
      }),
      rightNode || {
        type: "frame",
        id: uid("f"),
        name: `${prefix}/TopAppBar/Spacer`,
        width: TOUCH,
        height: TOUCH,
        layout: "horizontal",
        fill: [],
        children: [],
      },
    ],
  };
}

function buildListRow(
  name,
  {
    title,
    subtitle,
    iconName,
    iconColor = "$primary",
    iconBg = "$primary-soft",
    statusLabel,
    statusTone = "neutral",
    valueText,
    chevron = true,
    destructive = false,
    events,
    compact = false,
  },
) {
  const leftNodes = [];
  if (iconName) {
    leftNodes.push({
      type: "frame",
      id: uid("f"),
      name: `${name}/IconWrap`,
      width: 34,
      height: 34,
      layout: "horizontal",
      justifyContent: "center",
      alignItems: "center",
      cornerRadius: 8,
      fill: solid(destructive ? "$danger-soft" : iconBg),
      children: [icon(`${name}/Icon`, iconName, { size: 17, color: destructive ? "$danger" : iconColor })],
    });
  }

  leftNodes.push({
    type: "frame",
    id: uid("f"),
    name: `${name}/TextCol`,
    width: "fill_container",
    height: "fit_content",
    layout: "vertical",
    gap: 2,
    fill: [],
    children: [
      txt(`${name}/Title`, title, {
        size: compact ? 14 : 15,
        weight: 500,
        color: destructive ? "$danger" : "$text",
        lineHeight: 1.25,
        width: "fill_container",
      }),
      ...(subtitle
        ? [
            txt(`${name}/Subtitle`, subtitle, {
              size: 12,
              weight: 400,
              color: "$text-secondary",
              lineHeight: 1.25,
              width: "fill_container",
            }),
          ]
        : []),
    ],
  });

  const rightNodes = [];
  if (statusLabel) rightNodes.push(badge(`${name}/Status`, statusLabel, statusTone));
  if (valueText) {
    rightNodes.push(
      txt(`${name}/Value`, valueText, {
        size: 13,
        weight: 500,
        color: "$text-secondary",
        lineHeight: 1.2,
      }),
    );
  }
  if (chevron) rightNodes.push(icon(`${name}/Chevron`, "chevron-right", { size: 16, color: "$text-secondary" }));

  return {
    type: "frame",
    id: uid("b"),
    name,
    width: "fill_container",
    height: "fit_content",
    layout: "horizontal",
    gap: 10,
    padding: [compact ? 10 : 12, 12],
    justifyContent: "space_between",
    alignItems: "center",
    fill: [],
    ...(events ? { events } : {}),
    children: [
      {
        type: "frame",
        id: uid("f"),
        name: `${name}/Left`,
        width: "fill_container",
        height: "fit_content",
        layout: "horizontal",
        gap: 10,
        alignItems: "center",
        fill: [],
        children: leftNodes,
      },
      ...(rightNodes.length > 0
        ? [
            {
              type: "frame",
              id: uid("f"),
              name: `${name}/Right`,
              width: "fit_content",
              height: "fit_content",
              layout: "horizontal",
              gap: 6,
              alignItems: "center",
              fill: [],
              children: rightNodes,
            },
          ]
        : []),
    ],
  };
}

function buildListGroup(name, { header, footer, rows = [] }) {
  const inner = [];
  rows.forEach((row, i) => {
    inner.push(row);
    if (i < rows.length - 1) inner.push(divider(`${name}/Div_${i + 1}`));
  });

  const children = [];
  if (header) {
    children.push(
      txt(`${name}/Header`, header.toUpperCase(), {
        size: 12,
        weight: 600,
        color: "$text-secondary",
        lineHeight: 1.3,
      }),
    );
  }
  children.push({
    type: "frame",
    id: uid("f"),
    name: `${name}/Card`,
    width: "fill_container",
    height: "fit_content",
    layout: "vertical",
    cornerRadius: 12,
    clipContent: true,
    fill: solid("$surface-variant"),
    stroke: border("$outline", 1),
    children: inner,
  });
  if (footer) {
    children.push(
      txt(`${name}/Footer`, footer, {
        size: 12,
        weight: 400,
        color: "$text-secondary",
        lineHeight: 1.35,
        width: "fill_container",
      }),
    );
  }

  return {
    type: "frame",
    id: uid("f"),
    name,
    width: "fill_container",
    height: "fit_content",
    layout: "vertical",
    gap: 6,
    fill: [],
    children,
  };
}

function makeScreen(index, screenName, route, children) {
  return {
    type: "frame",
    id: uid("s"),
    name: `TabBar/${screenName}`,
    screen: route,
    x: index * (SCREEN_W + SCREEN_GAP),
    y: 0,
    width: SCREEN_W,
    height: SCREEN_H,
    layout: "vertical",
    clipContent: true,
    cornerRadius: 40,
    fill: solid("$surface"),
    stroke: border("$outline", 1),
    children,
  };
}

function contentScroll(prefix, children, { gap = 14, padding = [8, 16, 16, 16] } = {}) {
  return {
    type: "frame",
    id: uid("f"),
    name: `${prefix}/Content`,
    width: "fill_container",
    height: "fill_container",
    layout: "vertical",
    gap,
    padding,
    clipContent: true,
    fill: [],
    children,
  };
}

// --- Przykładowe dane biznesowe z parametrów (serwis terenowy / Zlecenia) ---
const sampleOrders = [
  { id: "ZL-0142", title: "Przegląd pompy ciepła — bud. B", meta: "Dziś 10:30 · ul. Kalwaryjska 18", status: "W trakcie", tone: "primary" },
  { id: "ZL-0141", title: "Awaria czujnika ciśnienia CO", meta: "Dziś 09:00 · ul. Mogilska 44", status: "Po terminie", tone: "danger" },
  { id: "ZL-0140", title: "Kalibracja zaworu strefowego", meta: "Dziś 13:15 · os. Podwawelskie", status: "Nowe", tone: "warning" },
  { id: "ZL-0139", title: "Wymiana filtra centrali VMC", meta: "Wczoraj · ul. Zakopiańska 9", status: "Zakończone", tone: "success" },
  { id: "ZL-0138", title: "Odbiór techniczny instalacji", meta: "Wczoraj · al. Pokoju 22", status: "Zakończone", tone: "success" },
  { id: "ZL-0137", title: "Diagnostyka sterownika PLC", meta: "04.12 · ul. Wielicka 76", status: "W trakcie", tone: "primary" },
  { id: "ZL-0136", title: "Konserwacja agregatu wody", meta: "03.12 · ul. Lea 112", status: "Oczekuje", tone: "warning" },
  { id: "ZL-0135", title: "Test szczelności obiegu glikolu", meta: "02.12 · ul. Balicka 54", status: "Zakończone", tone: "success" },
];

// ============================================================================
// A1 — PULPIT (/)
// ============================================================================
const kpiCards = cfg.kpi.slice(0, 3).map((item, idx) => {
  const toneColor =
    item.tone === "danger" ? "$danger" : item.tone === "success" ? "$success" : "$primary";
  return {
    type: "frame",
    id: uid("b"),
    name: `TabBar/A1_Pulpit/KpiCard_${idx + 1}`,
    width: "fill_container",
    height: 92,
    layout: "vertical",
    gap: 6,
    padding: [12, 10],
    justifyContent: "space_between",
    cornerRadius: 12,
    fill: solid("$surface-variant"),
    stroke: border(idx === 2 ? "$danger" : "$outline", 1),
    events: { onTap: [{ replace: '"/zadania"' }] },
    children: [
      txt(`TabBar/A1_Pulpit/KpiVal_${idx + 1}`, item.value, {
        size: 28,
        weight: 700,
        color: toneColor,
        lineHeight: 1.15,
      }),
      txt(`TabBar/A1_Pulpit/KpiLbl_${idx + 1}`, item.label, {
        size: 12,
        weight: 500,
        color: "$text-secondary",
        lineHeight: 1.25,
        width: "fill_container",
      }),
    ],
  };
});

const screenA1 = makeScreen(0, "A1_Pulpit", "/", [
  buildStatusBar("TabBar/A1_Pulpit"),
  buildTopBarLarge(
    "TabBar/A1_Pulpit",
    cfg.modules[0].label,
    `${cfg.app.user_role} · ${cfg.app.name}`,
    [
      iconButton("TabBar/A1_Pulpit/NotifBtn", "bell", {
        events: { onTap: [{ push: '"/ustawienia-grupa"' }] },
      }),
      iconButton("TabBar/A1_Pulpit/AddBtn", "plus", {
        color: "$on-primary",
        bg: "$primary",
        events: { onTap: [{ push: '"/edycja"' }] },
      }),
    ],
  ),
  contentScroll(
    "TabBar/A1_Pulpit",
    [
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A1_Pulpit/KpiRow",
        width: "fill_container",
        height: "fit_content",
        layout: "horizontal",
        gap: 8,
        fill: [],
        children: kpiCards,
      },
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A1_Pulpit/RecentHeader",
        width: "fill_container",
        height: "fit_content",
        layout: "horizontal",
        justifyContent: "space_between",
        alignItems: "center",
        fill: [],
        children: [
          txt("TabBar/A1_Pulpit/RecentTitle", `Ostatnie ${cfg.app.primary_object_plural}`, {
            size: 17,
            weight: 600,
            color: "$text",
          }),
          {
            type: "frame",
            id: uid("b"),
            name: "TabBar/A1_Pulpit/SeeAllBtn",
            width: "fit_content",
            height: 32,
            layout: "horizontal",
            padding: [0, 4],
            alignItems: "center",
            fill: [],
            events: { onTap: [{ replace: '"/zadania"' }] },
            children: [
              txt("TabBar/A1_Pulpit/SeeAllLbl", "Wszystkie ›", {
                size: 14,
                weight: 500,
                color: "$primary",
              }),
            ],
          },
        ],
      },
      buildListGroup("TabBar/A1_Pulpit/RecentList", {
        rows: sampleOrders.slice(0, 5).map((o, i) =>
          buildListRow(`TabBar/A1_Pulpit/RecentRow_${i + 1}`, {
            title: o.title,
            subtitle: `${o.id} · ${o.meta}`,
            statusLabel: o.status,
            statusTone: o.tone,
            compact: true,
            events: { onTap: [{ push: '"/szczegoly"' }] },
          }),
        ),
      }),
    ],
    { gap: 14 },
  ),
  buildTabBar("TabBar/A1_Pulpit", 0, "/"),
]);

// ============================================================================
// A2 — LISTA OBIEKTÓW (/zadania)
// ============================================================================
const filterChips = [
  { label: "Wszystkie (12)", active: true },
  { label: "Otwarte (7)", active: false },
  { label: "Zamknięte (5)", active: false },
].map((ch, i) => ({
  type: "frame",
  id: uid("b"),
  name: `TabBar/A2_Lista/Chip_${i + 1}`,
  width: "fit_content",
  height: 34,
  layout: "horizontal",
  padding: [0, 14],
  justifyContent: "center",
  alignItems: "center",
  cornerRadius: 999,
  fill: solid(ch.active ? "$primary" : "$surface-variant"),
  stroke: border(ch.active ? "$primary" : "$outline", 1),
  events: { onTap: [{ toast: `'Filtr: ${ch.label}'` }] },
  children: [
    txt(`TabBar/A2_Lista/ChipLbl_${i + 1}`, ch.label, {
      size: 13,
      weight: 500,
      color: ch.active ? "$on-primary" : "$text",
      lineHeight: 1.2,
    }),
  ],
}));

const screenA2 = makeScreen(1, "A2_Lista", "/zadania", [
  buildStatusBar("TabBar/A2_Lista"),
  buildTopBarLarge("TabBar/A2_Lista", cfg.modules[1].label, `${cfg.app.primary_object_plural} · 12 pozycji`, [
    iconButton("TabBar/A2_Lista/StatesBtn", "inbox", {
      events: { onTap: [{ push: '"/stany-pusty"' }] },
    }),
    iconButton("TabBar/A2_Lista/AddBtn", "plus", {
      color: "$on-primary",
      bg: "$primary",
      events: { onTap: [{ push: '"/edycja"' }] },
    }),
  ]),
  contentScroll(
    "TabBar/A2_Lista",
    [
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A2_Lista/SearchField",
        width: "fill_container",
        height: TOUCH,
        layout: "horizontal",
        gap: 10,
        padding: [0, 14],
        alignItems: "center",
        cornerRadius: 12,
        fill: solid("$surface-variant"),
        stroke: border("$outline", 1),
        children: [
          icon("TabBar/A2_Lista/SearchIcon", "search", { size: 18, color: "$text-secondary" }),
          txt("TabBar/A2_Lista/SearchPlaceholder", `Szukaj (${cfg.app.primary_object_plural.toLowerCase()})...`, {
            size: 15,
            weight: 400,
            color: "$text-secondary",
            width: "fill_container",
          }),
        ],
      },
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A2_Lista/FilterChips",
        width: "fill_container",
        height: "fit_content",
        layout: "horizontal",
        gap: 8,
        fill: [],
        children: filterChips,
      },
      buildListGroup("TabBar/A2_Lista/OrdersList", {
        rows: sampleOrders.map((o, i) =>
          buildListRow(`TabBar/A2_Lista/OrderRow_${i + 1}`, {
            title: o.title,
            subtitle: `${o.id} · ${o.meta}`,
            statusLabel: o.status,
            statusTone: o.tone,
            compact: true,
            events: { onTap: [{ push: '"/szczegoly"' }] },
          }),
        ),
      }),
    ],
    { gap: 12 },
  ),
  buildTabBar("TabBar/A2_Lista", 1, "/zadania"),
]);

// ============================================================================
// A3 — SZCZEGÓŁY OBIEKTU (/szczegoly)
// ============================================================================
const screenA3 = makeScreen(2, "A3_Szczegoly", "/szczegoly", [
  buildStatusBar("TabBar/A3_Szczegoly"),
  buildTopBarBack(
    "TabBar/A3_Szczegoly",
    "ZL-0142",
    cfg.modules[1].label,
    iconButton("TabBar/A3_Szczegoly/MoreBtn", "ellipsis", {
      bg: null,
      events: { onTap: [{ push: '"/edycja"' }] },
    }),
  ),
  contentScroll(
    "TabBar/A3_Szczegoly",
    [
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A3_Szczegoly/ObjectHeader",
        width: "fill_container",
        height: "fit_content",
        layout: "vertical",
        gap: 8,
        padding: [14, 14],
        cornerRadius: 12,
        fill: solid("$surface-variant"),
        stroke: border("$outline", 1),
        children: [
          {
            type: "frame",
            id: uid("f"),
            name: "TabBar/A3_Szczegoly/BadgesRow",
            width: "fill_container",
            height: "fit_content",
            layout: "horizontal",
            gap: 8,
            alignItems: "center",
            fill: [],
            children: [
              badge("TabBar/A3_Szczegoly/StatusBadge", "W trakcie", "primary"),
              badge("TabBar/A3_Szczegoly/PriorityBadge", "Pilne", "danger"),
            ],
          },
          txt("TabBar/A3_Szczegoly/ObjectTitle", "Przegląd pompy ciepła — bud. B", {
            size: 18,
            weight: 600,
            color: "$text",
            width: "fill_container",
          }),
          txt("TabBar/A3_Szczegoly/ObjectSub", "Okresowy serwis układu grzewczego wraz z kontrolą czujników i protokołem.", {
            size: 13,
            weight: 400,
            color: "$text-secondary",
            width: "fill_container",
          }),
        ],
      },
      buildListGroup("TabBar/A3_Szczegoly/GroupInfo", {
        header: "Informacje",
        rows: [
          buildListRow("TabBar/A3_Szczegoly/RowLoc", {
            title: "Lokalizacja",
            valueText: "ul. Kalwaryjska 18",
            iconName: "map-pin",
            chevron: false,
          }),
          buildListRow("TabBar/A3_Szczegoly/RowDate", {
            title: "Termin realizacji",
            valueText: "07.12 · 10:30",
            iconName: "calendar",
            chevron: false,
          }),
        ],
      }),
      buildListGroup("TabBar/A3_Szczegoly/GroupPeople", {
        header: "Osoby",
        rows: [
          buildListRow("TabBar/A3_Szczegoly/RowAssignee", {
            title: cfg.app.user_name,
            subtitle: cfg.app.user_role,
            iconName: "user",
            chevron: false,
            compact: true,
          }),
        ],
      }),
      buildListGroup("TabBar/A3_Szczegoly/GroupHistory", {
        header: "Historia",
        rows: [
          buildListRow("TabBar/A3_Szczegoly/RowHist1", {
            title: "Zmiana statusu → W trakcie",
            subtitle: "Dziś 08:45 · Jan Kowalski",
            iconName: "clock",
            iconColor: "$text-secondary",
            iconBg: "$surface",
            chevron: false,
            compact: true,
          }),
        ],
      }),
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A3_Szczegoly/ThumbZoneActions",
        width: "fill_container",
        height: "fit_content",
        layout: "horizontal",
        gap: 10,
        fill: [],
        children: [
          primaryButton("TabBar/A3_Szczegoly/EditBtn", "Edytuj", {
            iconName: "pencil",
            variant: "secondary",
            events: { onTap: [{ push: '"/edycja"' }] },
          }),
          primaryButton("TabBar/A3_Szczegoly/PrimaryActionBtn", cfg.app.primary_action, {
            iconName: "plus",
            variant: "primary",
            events: { onTap: [{ push: '"/edycja"' }] },
          }),
        ],
      },
    ],
    { gap: 12 },
  ),
  buildTabBar("TabBar/A3_Szczegoly", 1, "/szczegoly"),
]);

// ============================================================================
// A4 — EDYCJA OBIEKTU (/edycja, HIDE_TABBAR_ON_EDIT = true)
// ============================================================================
const screenA4 = makeScreen(3, "A4_Edycja", "/edycja", [
  buildStatusBar("TabBar/A4_Edycja"),
  {
    type: "frame",
    id: uid("f"),
    name: "TabBar/A4_Edycja/TopAppBar",
    width: "fill_container",
    height: 56,
    layout: "horizontal",
    padding: [6, 16],
    justifyContent: "space_between",
    alignItems: "center",
    fill: solid("$surface"),
    stroke: border("$outline", { top: 0, right: 0, bottom: 1, left: 0 }),
    children: [
      {
        type: "frame",
        id: uid("b"),
        name: "TabBar/A4_Edycja/CancelBtn",
        width: "fit_content",
        height: TOUCH,
        layout: "horizontal",
        alignItems: "center",
        fill: [],
        events: { onTap: [{ pop: null }] },
        children: [
          txt("TabBar/A4_Edycja/CancelLbl", "Anuluj", { size: 15, weight: 500, color: "$text-secondary" }),
        ],
      },
      txt("TabBar/A4_Edycja/Title", `Edycja: ${cfg.app.primary_object}`, {
        size: 16,
        weight: 600,
        color: "$text",
      }),
      {
        type: "frame",
        id: uid("b"),
        name: "TabBar/A4_Edycja/SaveBtn",
        width: "fit_content",
        height: TOUCH,
        layout: "horizontal",
        alignItems: "center",
        fill: [],
        events: { onTap: [{ toast: "'Zapisano zmiany zlecenia'" }, { pop: null }] },
        children: [
          txt("TabBar/A4_Edycja/SaveLbl", "Zapisz", { size: 15, weight: 600, color: "$primary" }),
        ],
      },
    ],
  },
  contentScroll(
    "TabBar/A4_Edycja",
    [
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A4_Edycja/FormBasic",
        width: "fill_container",
        height: "fit_content",
        layout: "vertical",
        gap: 10,
        padding: [14, 14],
        cornerRadius: 12,
        fill: solid("$surface-variant"),
        stroke: border("$outline", 1),
        children: [
          txt("TabBar/A4_Edycja/SecBasic", "DANE PODSTAWOWE", {
            size: 12,
            weight: 600,
            color: "$text-secondary",
          }),
          txt("TabBar/A4_Edycja/LblTitle", "Tytuł zlecenia", { size: 13, weight: 500, color: "$text" }),
          {
            type: "text_input",
            id: uid("in"),
            name: "TabBar/A4_Edycja/InputTitle",
            width: "fill_container",
            height: TOUCH,
            placeholder: "Wpisz tytuł zlecenia",
            value: "Przegląd pompy ciepła — bud. B",
            cornerRadius: 8,
            fill: solid("$surface"),
            stroke: border("$outline", 1),
          },
          txt("TabBar/A4_Edycja/LblStatus", "Status", { size: 13, weight: 500, color: "$text" }),
          {
            type: "select",
            id: uid("sel"),
            name: "TabBar/A4_Edycja/SelectStatus",
            width: "fill_container",
            height: TOUCH,
            placeholder: "Wybierz status",
            value: "in_progress",
            options: [
              { value: "new", label: "Nowe" },
              { value: "in_progress", label: "W trakcie" },
              { value: "done", label: "Zakończone" },
            ],
            cornerRadius: 8,
            fill: solid("$surface"),
            stroke: border("$outline", 1),
          },
          txt("TabBar/A4_Edycja/LblDue", "Termin realizacji *", { size: 13, weight: 500, color: "$danger" }),
          {
            type: "text_input",
            id: uid("in"),
            name: "TabBar/A4_Edycja/InputDueError",
            width: "fill_container",
            height: TOUCH,
            placeholder: "RRRR-MM-DD HH:MM",
            value: "",
            cornerRadius: 8,
            fill: solid("$surface"),
            stroke: border("$danger", 1.5),
          },
          {
            type: "frame",
            id: uid("f"),
            name: "TabBar/A4_Edycja/InlineValidation",
            width: "fill_container",
            height: "fit_content",
            layout: "horizontal",
            gap: 6,
            alignItems: "center",
            fill: [],
            children: [
              icon("TabBar/A4_Edycja/ErrIcon", "alert-triangle", { size: 14, color: "$danger" }),
              txt("TabBar/A4_Edycja/ErrMsg", "Pole jest wymagane — podaj termin realizacji", {
                size: 12,
                weight: 500,
                color: "$danger",
                width: "fill_container",
              }),
            ],
          },
        ],
      },
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A4_Edycja/FormNotes",
        width: "fill_container",
        height: "fit_content",
        layout: "vertical",
        gap: 10,
        padding: [14, 14],
        cornerRadius: 12,
        fill: solid("$surface-variant"),
        stroke: border("$outline", 1),
        children: [
          txt("TabBar/A4_Edycja/LblDesc", "Opis i uwagi serwisowe", { size: 13, weight: 500, color: "$text" }),
          {
            type: "text_area",
            id: uid("ta"),
            name: "TabBar/A4_Edycja/TextareaDesc",
            width: "fill_container",
            height: 86,
            placeholder: "Dodaj notatki z przeglądu...",
            value: "Sprawdzić ciśnienie i czystość filtra.",
            maxVisibleLines: 4,
            cornerRadius: 8,
            fill: solid("$surface"),
            stroke: border("$outline", 1),
          },
          {
            type: "frame",
            id: uid("f"),
            name: "TabBar/A4_Edycja/SignRow",
            width: "fill_container",
            height: TOUCH,
            layout: "horizontal",
            justifyContent: "space_between",
            alignItems: "center",
            fill: [],
            children: [
              txt("TabBar/A4_Edycja/SignLbl", "Wymaga podpisu klienta", { size: 14, weight: 500, color: "$text" }),
              {
                type: "switch",
                id: uid("sw"),
                name: "TabBar/A4_Edycja/SwitchSign",
                width: 51,
                height: 31,
                checked: true,
                cornerRadius: 999,
                fill: solid("$primary"),
                stroke: border("$outline", 1),
              },
            ],
          },
        ],
      },
      primaryButton("TabBar/A4_Edycja/BottomSaveBtn", "Zapisz zmiany", {
        iconName: "check-circle",
        events: { onTap: [{ toast: "'Zapisano zmiany zlecenia'" }, { pop: null }] },
      }),
    ],
    { gap: 14 },
  ),
  cfg.app.hide_tabbar_on_edit ? buildHomeIndicator("TabBar/A4_Edycja") : buildTabBar("TabBar/A4_Edycja", 1, "/edycja"),
]);

// ============================================================================
// A5 — USTAWIENIA (KORZEŃ) (/ustawienia)
// ============================================================================
const screenA5 = makeScreen(4, "A5_Ustawienia", "/ustawienia", [
  buildStatusBar("TabBar/A5_Ustawienia"),
  buildTopBarLarge("TabBar/A5_Ustawienia", cfg.modules[3].label, null, []),
  contentScroll(
    "TabBar/A5_Ustawienia",
    [
      {
        type: "frame",
        id: uid("b"),
        name: "TabBar/A5_Ustawienia/ProfileCard",
        width: "fill_container",
        height: 76,
        layout: "horizontal",
        gap: 12,
        padding: [12, 14],
        justifyContent: "space_between",
        alignItems: "center",
        cornerRadius: 12,
        fill: solid("$surface-variant"),
        stroke: border("$outline", 1),
        events: { onTap: [{ push: '"/ustawienia-grupa"' }] },
        children: [
          {
            type: "frame",
            id: uid("f"),
            name: "TabBar/A5_Ustawienia/ProfileLeft",
            width: "fill_container",
            height: "fit_content",
            layout: "horizontal",
            gap: 12,
            alignItems: "center",
            fill: [],
            children: [
              {
                type: "frame",
                id: uid("f"),
                name: "TabBar/A5_Ustawienia/Avatar",
                width: 48,
                height: 48,
                layout: "horizontal",
                justifyContent: "center",
                alignItems: "center",
                cornerRadius: 999,
                fill: solid("$primary"),
                children: [
                  txt("TabBar/A5_Ustawienia/AvatarInitials", "JK", {
                    size: 16,
                    weight: 700,
                    color: "$on-primary",
                  }),
                ],
              },
              {
                type: "frame",
                id: uid("f"),
                name: "TabBar/A5_Ustawienia/ProfileText",
                width: "fill_container",
                height: "fit_content",
                layout: "vertical",
                gap: 2,
                fill: [],
                children: [
                  txt("TabBar/A5_Ustawienia/UserName", cfg.app.user_name, {
                    size: 16,
                    weight: 600,
                    color: "$text",
                  }),
                  txt("TabBar/A5_Ustawienia/UserRole", `${cfg.app.user_role} · ${cfg.app.user_email}`, {
                    size: 12,
                    weight: 400,
                    color: "$text-secondary",
                    width: "fill_container",
                  }),
                ],
              },
            ],
          },
          icon("TabBar/A5_Ustawienia/ProfileChevron", "chevron-right", { size: 18, color: "$text-secondary" }),
        ],
      },
      buildListGroup("TabBar/A5_Ustawienia/GroupsList", {
        header: "Konfiguracja",
        rows: cfg.settings_groups.slice(0, 6).map((g, i) =>
          buildListRow(`TabBar/A5_Ustawienia/SetRow_${i + 1}`, {
            title: g.label,
            subtitle: g.subtitle,
            iconName: g.icon,
            compact: true,
            events: { onTap: [{ push: '"/ustawienia-grupa"' }] },
          }),
        ),
      }),
      buildListGroup("TabBar/A5_Ustawienia/LogoutGroup", {
        rows: [
          buildListRow("TabBar/A5_Ustawienia/LogoutRow", {
            title: "Wyloguj",
            iconName: "log-out",
            destructive: true,
            chevron: false,
            events: { onTap: [{ toast: "'Wymagane potwierdzenie wylogowania'" }] },
          }),
        ],
      }),
    ],
    { gap: 12 },
  ),
  buildTabBar("TabBar/A5_Ustawienia", 3, "/ustawienia"),
]);

// ============================================================================
// A6 — USTAWIENIA — SZCZEGÓŁ GRUPY (/ustawienia-grupa, Toggle + Accordion)
// ============================================================================
function buildSwitchRow(name, label, subtitle, checked) {
  return {
    type: "frame",
    id: uid("f"),
    name,
    width: "fill_container",
    height: subtitle ? 64 : 54,
    layout: "horizontal",
    gap: 10,
    padding: [8, 12],
    justifyContent: "space_between",
    alignItems: "center",
    fill: [],
    children: [
      {
        type: "frame",
        id: uid("f"),
        name: `${name}/Text`,
        width: "fill_container",
        height: "fit_content",
        layout: "vertical",
        gap: 2,
        fill: [],
        children: [
          txt(`${name}/Title`, label, { size: 15, weight: 500, color: "$text", width: "fill_container" }),
          ...(subtitle
            ? [
                txt(`${name}/Sub`, subtitle, {
                  size: 12,
                  weight: 400,
                  color: "$text-secondary",
                  width: "fill_container",
                }),
              ]
            : []),
        ],
      },
      {
        type: "switch",
        id: uid("sw"),
        name: `${name}/Toggle`,
        width: 51,
        height: 31,
        checked,
        cornerRadius: 999,
        fill: solid(checked ? "$primary" : "$outline"),
        stroke: border("$outline", 1),
      },
    ],
  };
}

const screenA6 = makeScreen(5, "A6_UstawieniaGrupa", "/ustawienia-grupa", [
  buildStatusBar("TabBar/A6_UstawieniaGrupa"),
  buildTopBarBack("TabBar/A6_UstawieniaGrupa", "Powiadomienia", cfg.modules[3].label),
  contentScroll(
    "TabBar/A6_UstawieniaGrupa",
    [
      buildListGroup("TabBar/A6_UstawieniaGrupa/MainToggles", {
        header: "Kanały alertów",
        footer: "Zmiany zapisują się automatycznie i synchronizują między urządzeniami.",
        rows: [
          buildSwitchRow("TabBar/A6_UstawieniaGrupa/SwPush", "Powiadomienia push", "Natychmiastowe przypisania zleceń", true),
          buildSwitchRow("TabBar/A6_UstawieniaGrupa/SwOverdue", "Alerty po terminie", "Przypomnienie 30 min przed czasem", true),
          buildSwitchRow("TabBar/A6_UstawieniaGrupa/SwSound", "Dźwięk i wibracja", null, false),
        ],
      }),
      // Akordeon „Zaawansowane” rozwinięty — zastępuje 4. poziom drill-down (sekcja 3.1)
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A6_UstawieniaGrupa/AccordionAdvanced",
        width: "fill_container",
        height: "fit_content",
        layout: "vertical",
        gap: 6,
        fill: [],
        children: [
          txt("TabBar/A6_UstawieniaGrupa/AccLabel", "POZIOM 3 — AKORDEON (ZAMIAST 4. POZIOMU)", {
            size: 11,
            weight: 600,
            color: "$text-secondary",
          }),
          {
            type: "frame",
            id: uid("f"),
            name: "TabBar/A6_UstawieniaGrupa/AccordionCard",
            width: "fill_container",
            height: "fit_content",
            layout: "vertical",
            cornerRadius: 12,
            clipContent: true,
            fill: solid("$surface-variant"),
            stroke: border("$primary", 1),
            children: [
              {
                type: "frame",
                id: uid("b"),
                name: "TabBar/A6_UstawieniaGrupa/AccordionHeader",
                width: "fill_container",
                height: 54,
                layout: "horizontal",
                padding: [0, 14],
                justifyContent: "space_between",
                alignItems: "center",
                fill: solid("$primary-soft"),
                events: { onTap: [{ toast: "'Przełączono akordeon Zaawansowane'" }] },
                children: [
                  txt("TabBar/A6_UstawieniaGrupa/AccTitle", "Zaawansowane", {
                    size: 15,
                    weight: 600,
                    color: "$primary",
                  }),
                  icon("TabBar/A6_UstawieniaGrupa/AccChevron", "chevron-up", { size: 18, color: "$primary" }),
                ],
              },
              divider("TabBar/A6_UstawieniaGrupa/AccDiv1"),
              buildListRow("TabBar/A6_UstawieniaGrupa/AccQuiet", {
                title: "Godziny ciszy",
                valueText: "22:00 – 07:00",
                chevron: true,
                events: { onTap: [{ toast: "'Edycja godzin ciszy'" }] },
              }),
              divider("TabBar/A6_UstawieniaGrupa/AccDiv2"),
              buildListRow("TabBar/A6_UstawieniaGrupa/AccFreq", {
                title: "Częstotliwość synchronizacji",
                valueText: "Co 15 min",
                chevron: true,
                events: { onTap: [{ toast: "'Wybrano co 15 min'" }] },
              }),
              divider("TabBar/A6_UstawieniaGrupa/AccDiv3"),
              buildSwitchRow("TabBar/A6_UstawieniaGrupa/AccCritical", "Omijaj tryb Nie przeszkadzać", "Tylko awarie krytyczne", true),
            ],
          },
          txt(
            "TabBar/A6_UstawieniaGrupa/AccFooter",
            "Akordeon utrzymuje głębokość konfiguracji w limicie 3 poziomów zgodnie z wytycznymi Szablonu A.",
            { size: 12, weight: 400, color: "$text-secondary", width: "fill_container" },
          ),
        ],
      },
    ],
    { gap: 16 },
  ),
  buildTabBar("TabBar/A6_UstawieniaGrupa", 3, "/ustawienia-grupa"),
]);

// ============================================================================
// A7a — STAN PUSTY (EmptyState, /stany-pusty)
// ============================================================================
const screenA7a = makeScreen(6, "A7a_StanPusty", "/stany-pusty", [
  buildStatusBar("TabBar/A7a_StanPusty"),
  buildTopBarBack(
    "TabBar/A7a_StanPusty",
    "Stan: Pusto",
    cfg.modules[1].label,
    {
      type: "frame",
      id: uid("b"),
      name: "TabBar/A7a_StanPusty/ToSkeletonBtn",
      width: "fit_content",
      height: 36,
      layout: "horizontal",
      padding: [0, 10],
      alignItems: "center",
      cornerRadius: 8,
      fill: solid("$surface-variant"),
      events: { onTap: [{ replace: '"/stany-ladowanie"' }] },
      children: [
        txt("TabBar/A7a_StanPusty/ToSkelLbl", "Skeleton ›", { size: 12, weight: 600, color: "$primary" }),
      ],
    },
  ),
  {
    type: "frame",
    id: uid("f"),
    name: "TabBar/A7a_StanPusty/EmptyState",
    width: "fill_container",
    height: "fill_container",
    layout: "vertical",
    gap: 14,
    padding: [32, 32],
    justifyContent: "center",
    alignItems: "center",
    fill: [],
    children: [
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A7a_StanPusty/IconCircle",
        width: 72,
        height: 72,
        layout: "horizontal",
        justifyContent: "center",
        alignItems: "center",
        cornerRadius: 999,
        fill: solid("$primary-soft"),
        children: [icon("TabBar/A7a_StanPusty/EmptyIcon", "inbox", { size: 32, color: "$primary" })],
      },
      txt("TabBar/A7a_StanPusty/EmptyTitle", `Brak aktywnych zleceń`, {
        size: 18,
        weight: 600,
        color: "$text",
        align: "center",
      }),
      txt(
        "TabBar/A7a_StanPusty/EmptyDesc",
        `Nie masz jeszcze żadnych pozycji pasujących do aktywnego filtra. Utwórz pierwsze ${cfg.app.primary_object.toLowerCase()}, aby rozpocząć pracę.`,
        {
          size: 14,
          weight: 400,
          color: "$text-secondary",
          align: "center",
          width: "fill_container",
        },
      ),
      primaryButton("TabBar/A7a_StanPusty/EmptyCta", cfg.app.primary_action, {
        iconName: "plus",
        events: { onTap: [{ push: '"/edycja"' }] },
      }),
    ],
  },
  buildTabBar("TabBar/A7a_StanPusty", 1, "/stany-pusty"),
]);

// ============================================================================
// A7b — STAN ŁADOWANIA (Skeleton, /stany-ladowanie)
// ============================================================================
function skeletonRow(idx) {
  return {
    type: "frame",
    id: uid("f"),
    name: `TabBar/A7b_StanLadowania/SkelRow_${idx}`,
    width: "fill_container",
    height: 66,
    layout: "horizontal",
    gap: 12,
    padding: [12, 12],
    alignItems: "center",
    fill: [],
    children: [
      {
        type: "rectangle",
        id: uid("r"),
        name: `TabBar/A7b_StanLadowania/SkelIcon_${idx}`,
        width: 34,
        height: 34,
        cornerRadius: 8,
        fill: solid("$skeleton-base"),
      },
      {
        type: "frame",
        id: uid("f"),
        name: `TabBar/A7b_StanLadowania/SkelLines_${idx}`,
        width: "fill_container",
        height: "fit_content",
        layout: "vertical",
        gap: 8,
        fill: [],
        children: [
          {
            type: "rectangle",
            id: uid("r"),
            name: `TabBar/A7b_StanLadowania/SkelTitle_${idx}`,
            width: idx % 2 === 0 ? 190 : 220,
            height: 14,
            cornerRadius: 6,
            fill: solid("$skeleton-base"),
          },
          {
            type: "rectangle",
            id: uid("r"),
            name: `TabBar/A7b_StanLadowania/SkelSub_${idx}`,
            width: idx % 2 === 0 ? 130 : 160,
            height: 10,
            cornerRadius: 5,
            fill: solid("$skeleton-hi"),
          },
        ],
      },
      {
        type: "rectangle",
        id: uid("r"),
        name: `TabBar/A7b_StanLadowania/SkelBadge_${idx}`,
        width: 58,
        height: 22,
        cornerRadius: 999,
        fill: solid("$skeleton-base"),
      },
    ],
  };
}

const screenA7b = makeScreen(7, "A7b_StanLadowania", "/stany-ladowanie", [
  buildStatusBar("TabBar/A7b_StanLadowania"),
  buildTopBarBack(
    "TabBar/A7b_StanLadowania",
    "Stan: Ładowanie",
    cfg.modules[1].label,
    {
      type: "frame",
      id: uid("b"),
      name: "TabBar/A7b_StanLadowania/ToEmptyBtn",
      width: "fit_content",
      height: 36,
      layout: "horizontal",
      padding: [0, 10],
      alignItems: "center",
      cornerRadius: 8,
      fill: solid("$surface-variant"),
      events: { onTap: [{ replace: '"/stany-pusty"' }] },
      children: [
        txt("TabBar/A7b_StanLadowania/ToEmptyLbl", "Pusto ›", { size: 12, weight: 600, color: "$primary" }),
      ],
    },
  ),
  contentScroll(
    "TabBar/A7b_StanLadowania",
    [
      {
        type: "rectangle",
        id: uid("r"),
        name: "TabBar/A7b_StanLadowania/SkelSearch",
        width: "fill_container",
        height: TOUCH,
        cornerRadius: 12,
        fill: solid("$skeleton-base"),
      },
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A7b_StanLadowania/SkelChips",
        width: "fill_container",
        height: 34,
        layout: "horizontal",
        gap: 8,
        fill: [],
        children: [96, 84, 92].map((w, i) => ({
          type: "rectangle",
          id: uid("r"),
          name: `TabBar/A7b_StanLadowania/SkelChip_${i + 1}`,
          width: w,
          height: 34,
          cornerRadius: 999,
          fill: solid("$skeleton-base"),
        })),
      },
      buildListGroup("TabBar/A7b_StanLadowania/SkelList", {
        rows: [1, 2, 3, 4, 5, 6, 7].map((n) => skeletonRow(n)),
      }),
    ],
    { gap: 12 },
  ),
  buildTabBar("TabBar/A7b_StanLadowania", 1, "/stany-ladowanie"),
]);

// ============================================================================
// A8 — RAPORTY (3. zakładka TabBar, /raporty — zero martwych zakładek!)
// ============================================================================
const barData = [
  { day: "Pn", h: 52, active: false },
  { day: "Wt", h: 78, active: false },
  { day: "Śr", h: 64, active: false },
  { day: "Cz", h: 96, active: true },
  { day: "Pt", h: 84, active: false },
  { day: "So", h: 36, active: false },
];

const screenA8 = makeScreen(8, "A8_Raporty", "/raporty", [
  buildStatusBar("TabBar/A8_Raporty"),
  buildTopBarLarge("TabBar/A8_Raporty", cfg.modules[2].label, "Podsumowanie tygodnia · Grudzień 2026", [
    iconButton("TabBar/A8_Raporty/ExportBtn", "file-text", {
      events: { onTap: [{ toast: "'Wyeksportowano raport PDF'" }] },
    }),
  ]),
  contentScroll(
    "TabBar/A8_Raporty",
    [
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A8_Raporty/SummaryRow",
        width: "fill_container",
        height: "fit_content",
        layout: "horizontal",
        gap: 12,
        fill: [],
        children: [
          {
            type: "frame",
            id: uid("f"),
            name: "TabBar/A8_Raporty/SlaCard",
            width: "fill_container",
            height: 100,
            layout: "vertical",
            gap: 4,
            padding: [14, 14],
            justifyContent: "space_between",
            cornerRadius: 12,
            fill: solid("$surface-variant"),
            stroke: border("$outline", 1),
            children: [
              txt("TabBar/A8_Raporty/SlaVal", "94%", { size: 28, weight: 700, color: "$success", lineHeight: 1.15 }),
              txt("TabBar/A8_Raporty/SlaLbl", "Terminowość SLA", { size: 12, weight: 500, color: "$text-secondary" }),
            ],
          },
          {
            type: "frame",
            id: uid("f"),
            name: "TabBar/A8_Raporty/AvgCard",
            width: "fill_container",
            height: 100,
            layout: "vertical",
            gap: 4,
            padding: [14, 14],
            justifyContent: "space_between",
            cornerRadius: 12,
            fill: solid("$surface-variant"),
            stroke: border("$outline", 1),
            children: [
              txt("TabBar/A8_Raporty/AvgVal", "1h 42m", { size: 24, weight: 700, color: "$primary", lineHeight: 1.2 }),
              txt("TabBar/A8_Raporty/AvgLbl", "Średni czas realizacji", { size: 12, weight: 500, color: "$text-secondary" }),
            ],
          },
        ],
      },
      {
        type: "frame",
        id: uid("f"),
        name: "TabBar/A8_Raporty/ChartCard",
        width: "fill_container",
        height: "fit_content",
        layout: "vertical",
        gap: 12,
        padding: [16, 16],
        cornerRadius: 12,
        fill: solid("$surface-variant"),
        stroke: border("$outline", 1),
        children: [
          txt("TabBar/A8_Raporty/ChartTitle", `Zamknięte ${cfg.app.primary_object_plural.toLowerCase()} (tydzień)`, {
            size: 15,
            weight: 600,
            color: "$text",
          }),
          {
            type: "frame",
            id: uid("f"),
            name: "TabBar/A8_Raporty/BarsRow",
            width: "fill_container",
            height: 124,
            layout: "horizontal",
            gap: 10,
            justifyContent: "space_between",
            alignItems: "end",
            fill: [],
            children: barData.map((b) => ({
              type: "frame",
              id: uid("f"),
              name: `TabBar/A8_Raporty/Bar_${b.day}`,
              width: "fill_container",
              height: "fit_content",
              layout: "vertical",
              gap: 6,
              alignItems: "center",
              fill: [],
              children: [
                {
                  type: "rectangle",
                  id: uid("r"),
                  name: `TabBar/A8_Raporty/Rect_${b.day}`,
                  width: 28,
                  height: b.h,
                  cornerRadius: 6,
                  fill: solid(b.active ? "$primary" : "$outline"),
                },
                txt(`TabBar/A8_Raporty/Day_${b.day}`, b.day, {
                  size: 11,
                  weight: b.active ? 600 : 400,
                  color: b.active ? "$primary" : "$text-secondary",
                }),
              ],
            })),
          },
        ],
      },
      buildListGroup("TabBar/A8_Raporty/ArchiveList", {
        header: "Zestawienia",
        rows: [
          buildListRow("TabBar/A8_Raporty/RepRow1", {
            title: "Raport dzienny — 07.12",
            subtitle: "12 zleceń · 94% SLA",
            iconName: "file-text",
            compact: true,
            events: { onTap: [{ replace: '"/zadania"' }] },
          }),
          buildListRow("TabBar/A8_Raporty/RepRow2", {
            title: "Podsumowanie miesiąca",
            subtitle: "148 zleceń · 3 reklamacje",
            iconName: "bar-chart-2",
            compact: true,
            events: { onTap: [{ replace: '"/zadania"' }] },
          }),
        ],
      }),
    ],
    { gap: 14 },
  ),
  buildTabBar("TabBar/A8_Raporty", 2, "/raporty"),
]);

// --- Złożenie dokumentu .op ---
const doc = {
  version: "1.0.0",
  name: `Szablon A — ${cfg.app.name} (Bottom Tab Bar)`,
  themes,
  variables,
  children: [
    screenA1,
    screenA2,
    screenA3,
    screenA4,
    screenA5,
    screenA6,
    screenA7a,
    screenA7b,
    screenA8,
  ],
};

fs.mkdirSync(path.dirname(outPath), { recursive: true });
const json = JSON.stringify(doc, null, 2);
fs.writeFileSync(outPath, json, "utf8");

// Podsumowanie statystyk i walidacja tras
const routes = new Set(doc.children.map((s) => s.screen));
let totalNodes = 0;
const byType = {};
const eventCounts = { replace: 0, push: 0, pop: 0, toast: 0 };
let brokenNav = 0;

function walk(n) {
  totalNodes++;
  byType[n.type] = (byType[n.type] || 0) + 1;
  if (n.events?.onTap) {
    for (const a of n.events.onTap) {
      const k = Object.keys(a)[0];
      eventCounts[k] = (eventCounts[k] || 0) + 1;
      if (k === "replace" || k === "push") {
        const target = JSON.parse(a[k]);
        if (!routes.has(target)) brokenNav++;
      }
    }
  }
  for (const c of n.children || []) walk(c);
}
for (const s of doc.children) walk(s);

console.log(
  JSON.stringify(
    {
      outPath,
      bytes: Buffer.byteLength(json, "utf8"),
      screens: doc.children.map((s) => ({ id: s.id, name: s.name, route: s.screen })),
      totalNodes,
      byType,
      variables: Object.keys(variables).length,
      eventCounts,
      brokenNav,
    },
    null,
    2,
  ),
);
