import katex from "katex";
import { marked } from "marked";

marked.setOptions({ gfm: true, breaks: false });

/**
 * Markdown with $...$ / $$...$$ math. Math is cut out before markdown runs (so "_" and "*" inside TeX survive)
 * and put back as KaTeX HTML. Code spans and fenced blocks are left alone, so "$" in code stays literal.
 */
export function renderMd(src: string): string {
  const math: string[] = [];
  const parts = src.split(/(```[\s\S]*?```|`[^`\n]*`)/g);
  const protectedSrc = parts
    .map((p, i) => {
      if (i % 2 === 1) return p;
      return p.replace(/\$\$([\s\S]+?)\$\$|\$([^$\n]+?)\$/g, (_m, block, inline) => {
        const tex = block ?? inline;
        let html: string;
        try {
          html = katex.renderToString(tex, { displayMode: block !== undefined, throwOnError: false, output: "html" });
        } catch {
          html = tex;
        }
        math.push(html);
        return `@@MATH${math.length - 1}@@`;
      });
    })
    .join("");
  const html = marked.parse(protectedSrc, { async: false }) as string;
  return html.replace(/@@MATH(\d+)@@/g, (_m, i) => math[Number(i)]);
}
