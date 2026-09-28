import { memo } from "react";
import { renderMd } from "./render";

export const Md = memo(function Md({ src, className }: { src: string; className?: string }) {
  return <div className={`md ${className ?? ""}`} dangerouslySetInnerHTML={{ __html: renderMd(src) }} />;
});
