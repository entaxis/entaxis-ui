// The contrast of two colors as Chromium computes them (WCAG 2.2).

/** The channels of a computed color, `rgb(9, 15, 26)` or `rgb(9 15 26)` alike. */
export const channels = color => (color.match(/[0-9.]+/g) ?? []).slice(0, 3).map(Number)

/** The relative luminance of an sRGB color. */
export function luminance([r, g, b]) {
  const linear = c => {
    const s = c / 255
    return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4
  }
  return 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b)
}

/** The contrast ratio of two colors, from 1 to 21. */
export function ratio(a, b) {
  const [la, lb] = [luminance(a), luminance(b)]
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05)
}
