import React from "react";

import type { Package } from "../types";

interface Props {
  pkg: Package;
  selectedForCompare: boolean;
  onViewDetail: () => void;
  onToggleCompare: () => void;
}

const PackageCard: React.FC<Props> = ({
  pkg,
  selectedForCompare,
  onViewDetail,
  onToggleCompare,
}) => {
  return (
    <div className="flex flex-col rounded-2xl border border-[#ccd9ea] bg-white p-4 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md">
      <div className="mb-1 flex items-center justify-between">
        <h3 className="text-base font-semibold text-[#17395f]">
          {pkg.name}
        </h3>
        <span className="rounded-full bg-[#edf4ff] px-2 py-0.5 text-xs font-medium text-[#1f4f82]">
          {pkg.targetGroup === "student"
            ? "学生专享"
            : pkg.targetGroup === "business"
            ? "商务人士"
            : pkg.targetGroup === "elder"
            ? "长辈关怀"
            : "通用套餐"}
        </span>
      </div>
      <p className="mb-2 line-clamp-2 text-xs text-[#607a99]">
        {pkg.description}
      </p>
      <div className="mb-2 flex items-baseline gap-2">
        <span className="text-xl font-bold text-[#124a88]">
          ¥{pkg.price.toFixed(0)}
        </span>
        <span className="text-xs text-[#7991ab]">/月</span>
      </div>
      <div className="mb-3 flex flex-wrap gap-3 text-xs text-[#4f6988]">
        <span>流量 {pkg.dataGb}GB</span>
        <span>语音 {pkg.voiceMinutes} 分钟</span>
        <span>短信 {pkg.smsCount} 条</span>
        <span>有效期 {pkg.validityDays} 天</span>
      </div>
      <div className="mb-3 flex flex-wrap gap-1">
        {pkg.tags.slice(0, 4).map((tag) => (
          <span
            key={tag}
            className="rounded-full border border-[#d6e1ef] bg-[#f8fbff] px-2 py-0.5 text-[11px] text-[#5f7898]"
          >
            {tag}
          </span>
        ))}
      </div>
      <div className="mt-auto flex items-center justify-between gap-2 pt-2">
        <span
          className={`rounded-full px-2 py-0.5 text-[11px] ${
            pkg.isActive
              ? "bg-[#e9f8f4] text-[#1f6b60]"
              : "bg-[#eef2f8] text-[#7388a3]"
          }`}
        >
          {pkg.isActive ? "在售" : "已下架"}
        </span>
        <button
          type="button"
          onClick={onViewDetail}
          className="rounded-full border border-[#8aa9cd] px-3 py-1 text-xs font-medium text-[#1d4f82] transition hover:bg-[#eef5ff]"
        >
          查看详情
        </button>
        <button
          type="button"
          onClick={onToggleCompare}
          className={`rounded-full px-3 py-1 text-xs font-medium transition ${
            selectedForCompare
              ? "bg-[#14866f] text-white hover:bg-[#0f6f5b]"
              : "bg-[#edf2f9] text-[#4d6786] hover:bg-[#e4ebf5]"
          }`}
        >
          {selectedForCompare ? "已加入对比" : "加入对比"}
        </button>
      </div>
    </div>
  );
};

export default PackageCard;
