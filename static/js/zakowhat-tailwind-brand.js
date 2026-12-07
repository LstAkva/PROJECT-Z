/**
 * ZakoWhat brand theme (Tailwind config) for the tool pages: Question Bank, Builder, Owner panel.
 *
 * Not loaded by the pages at runtime: it is the config static/css/tailwind-tools.css was generated with
 * (the pages link that stylesheet instead of running cdn.tailwindcss.com). Change it, then regenerate the CSS.
 *
 * The pages' markup keeps its slate/indigo utility names; this file re-points those scales at the
 * design system's own colours (static/css/zakowhat-design-system.css :root), so the tools match the
 * rest of the site without touching any page logic:
 *   slate  -> ink/charcoal neutrals (obsidian scale), ivory text
 *   indigo -> burgundy (600 = brand burgundy #782F3B), light steps readable on ink
 *   radii  -> the site's tighter scale (cards 8-12px instead of 12-24px)
 *   display font -> Playfair Display (editorial headings), UI stays Plus Jakarta Sans
 *   sky / purple / violet -> brass (secondary accents)
 * Semantic colours (emerald, amber, rose) are left as they are.
 */
(function () {
  var brass = {
    50: "#FBF7EC", 100: "#F3E7CA", 200: "#EDDDB4", 300: "#E6D09C", 400: "#D8B779",
    500: "#C5A059", 600: "#997834", 700: "#7A602B", 800: "#5C4820", 900: "#3D3016", 950: "#241C0D"
  };
  var burgundy = {
    50: "#FBF2F3", 100: "#F7E4E7", 200: "#F0CDD2", 300: "#E6B3BB", 400: "#D9919E",
    500: "#8C3A48", 600: "#782F3B", 700: "#6B2934", 800: "#5E2230", 900: "#3F1720", 950: "#2A0F16"
  };
  window.tailwind = window.tailwind || {};
  window.tailwind.config = {
    darkMode: "class",
    theme: {
      extend: {
        fontFamily: {
          sans: ['"Plus Jakarta Sans"', "-apple-system", "BlinkMacSystemFont", '"Segoe UI"', "sans-serif"],
          display: ['"Playfair Display"', "Georgia", "serif"],
          mono: ['"JetBrains Mono"', "Consolas", "monospace"]
        },
        colors: {
          slate: {
            50: "#FAF7F2", 100: "#F1EBDD", 200: "#E4DDD1", 300: "#CFC6BE", 400: "#B5ACA8",
            500: "#9A8F95", 600: "#6A5C63", 700: "#43363D", 800: "#30252B", 900: "#171417", 950: "#100E10"
          },
          indigo: burgundy,
          brand: burgundy,
          // secondary accents (preview, info badges) were sky blue / purple: brass instead
          sky: brass,
          purple: brass,
          violet: brass,
          // white text on emerald-600 buttons (Publish) was 3.8:1; one step deeper reads 5.5:1
          emerald: { 600: "#047857" }
        },
        borderRadius: { md: "4px", lg: "6px", xl: "8px", "2xl": "10px", "3xl": "12px" }
      }
    }
  };
})();
