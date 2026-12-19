import React from 'react';
import { StyleProp, Text, TextStyle } from 'react-native';

// --- superscripts: x^2 -> x², 10^-3 -> 10⁻³ ---
const SUP: Record<string, string> = {
  '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵',
  '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹', '-': '⁻', '+': '⁺', n: 'ⁿ',
};

function toSup(s: string): string {
  return Array.from(s)
    .map((c) => SUP[c] ?? c)
    .join('');
}

function superscripts(text: string): string {
  return text
    .replace(/\^\{([^}]+)\}/g, (_, g) => toSup(g))
    .replace(/\^(-?\+?\d+|[a-zA-Z])/g, (_, g) => toSup(g));
}

// --- thousands separators: "45 000" -> "45,000", 5+ digit ints get commas ---
function addCommas(digits: string): string {
  return digits.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

function thousands(text: string): string {
  // collapse space-grouped thousands (the exam space separator that renders as a big gap)
  text = text.replace(/\b\d{1,3}(?: \d{3})+\b/g, (m) => addCommas(m.replace(/ /g, '')));
  // bare integers with 5+ digits (avoid decimals and already-comma'd numbers; no lookbehind for Hermes)
  text = text.replace(/(^|[^\d.,])(\d{5,})(?![\d.])/g, (_, pre, num) => pre + addCommas(num));
  return text;
}

// exam multiplication sign: "3 x 4" / "6 * 10" -> "3 × 4" (but leaves the variable x in "3x")
function multiply(text: string): string {
  return text.replace(/([\d)])(\s*)[x*](\s*)(?=[\d(])/g, '$1$2×$3');
}

export function normalizeText(text: string): string {
  return thousands(multiply(superscripts(text || '')));
}

// --- bold the key quantities (number + unit, money, angles, percentages), exam style ---
const UNIT =
  '(?:cm²|cm³|cm2|cm3|cm|mm|km|m²|m³|m\\/s²|m\\/s|kg|mol|°C|°|%|N·m|N|kJ|J|W|V|A|Ω|Hz|Pa|rad|ml|litres?|g|m|s)';
const QTY = new RegExp(`(£\\s?\\d[\\d,]*(?:\\.\\d+)?|\\d[\\d,]*(?:\\.\\d+)?\\s?${UNIT}\\b)`, 'g');

export function RichText({
  text,
  style,
}: {
  text: string;
  style?: StyleProp<TextStyle>;
}) {
  const norm = normalizeText(text);
  const parts: React.ReactNode[] = [];
  let last = 0;
  let key = 0;
  let m: RegExpExecArray | null;
  QTY.lastIndex = 0;
  while ((m = QTY.exec(norm)) !== null) {
    if (m.index > last) parts.push(<Text key={key++}>{norm.slice(last, m.index)}</Text>);
    parts.push(
      <Text key={key++} style={{ fontWeight: '600' }}>
        {m[0]}
      </Text>
    );
    last = m.index + m[0].length;
  }
  if (last < norm.length) parts.push(<Text key={key++}>{norm.slice(last)}</Text>);
  return <Text style={style}>{parts}</Text>;
}

// --- split a question into a stem and the trailing instruction ("Find… / Work out…") ---
const IMPERATIVES =
  'Find|Work out|Calculate|Show|Solve|Determine|Evaluate|Write|Express|Give|Estimate|' +
  'State|Prove|Hence|Simplify|Factorise|Expand|Sketch|Complete|Explain|Describe|Compare';

export function splitQuestion(text: string): { stem: string; formula: string; prompt: string } {
  let t = (text || '').trim();
  // 1. Pull a trailing instruction ("… . Find the radius.") onto its own line.
  //    No lookbehind (Hermes-safe); the greedy prefix stops at the last full stop.
  let prompt = '';
  const pm = t.match(new RegExp(`^(.*[.?!])\\s+((?:${IMPERATIVES})\\b.*)$`, 'i'));
  if (pm) {
    t = pm[1].trim();
    prompt = pm[2].trim();
  }
  // 2. Pull an equation onto its own line when it's clearly introduced
  //    (e.g. "… has equation x² + y² − 6x + 4y − 3 = 0.").
  let formula = '';
  const fm = t.match(/^(.*\b(?:equation|formula|expression)\b\s*:?\s+)([A-Za-z0-9(][^.]*?=[^.]*?)\.?\s*$/i);
  if (fm) {
    t = fm[1].trim();
    formula = fm[2].trim();
  }
  return { stem: t, formula, prompt };
}
