import React from "react";

import type { Package } from "../types";

interface Props {
  packages: Package[];
}

const PackageCompare: React.FC<Props> = ({ packages }) => {
  if (!packages.length) return null;

  return (
    <div className="ops-panel mt-4 p-3">
      <div className="mb-2 flex items-center justify-between text-xs text-[#5f7898]">
        <span>套餐对比（最多 3 个）</span>
      </div>
      <div className="grid gap-3 md:grid-cols-3">
        {packages.map((p) => (
          <div
            key={p.packageId}
            className="rounded-xl border border-[#d3dfed] bg-[#f8fbff] p-3 text-xs text-[#4f6988]"
          >
            <div className="mb-1 text-sm font-semibold text-[#17395f]">
              {p.name}
            </div>
            <div className="mb-1 text-[#607a99]">
              月费 ¥{p.price.toFixed(0)}
            </div>
            <div className="mb-1 flex flex-wrap gap-2">
              <span>流量 {p.dataGb}GB</span>
              <span>语音 {p.voiceMinutes} 分钟</span>
              <span>短信 {p.smsCount} 条</span>
              <span>有效期 {p.validityDays} 天</span>
            </div>
            <div className="mt-1 text-[11px] text-[#607a99]">
              {p.description}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default PackageCompare;
