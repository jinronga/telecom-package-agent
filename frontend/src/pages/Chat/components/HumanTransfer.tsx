import React, { useState } from "react";

interface Props {
  visible: boolean;
  onTransfer: (reason: string) => Promise<void>;
}

const HumanTransfer: React.FC<Props> = ({ visible, onTransfer }) => {
  const [open, setOpen] = useState(false);
  const [reason, setReason] = useState(
    "我希望由人工客服进一步确认套餐或账单问题。"
  );
  const [loading, setLoading] = useState(false);

  const handleClick = () => {
    setOpen(true);
  };

  const handleOk = async () => {
    if (!reason.trim()) return;
    setLoading(true);
    try {
      await onTransfer(reason.trim());
      setOpen(false);
    } finally {
      setLoading(false);
    }
  };

  if (!visible) return null;

  return (
    <div className="mt-3 rounded-2xl border border-[#cad9eb] bg-[#f7fbff] px-4 py-3">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-sm font-semibold text-[#1a3f68]">人工服务升级通道</p>
          <p className="mt-1 text-xs text-[#5f7898]">
            当前会话已触发人工协助建议。若需要，请提交问题摘要进行转接。
          </p>
        </div>
        <button
          type="button"
          onClick={handleClick}
          className="rounded-full border border-[#9fb9d8] bg-white px-3 py-1.5 text-xs font-semibold text-[#1b4c80] transition hover:border-[#7ca1ca] hover:bg-[#f1f7ff]"
        >
          发起转人工
        </button>
      </div>

      {open ? (
        <div className="fixed inset-0 z-40 flex items-center justify-center bg-[#0e2138]/45 p-4">
          <div className="w-full max-w-xl rounded-3xl border border-[#c8d7ea] bg-white p-5 shadow-[0_24px_60px_rgba(10,31,57,0.24)]">
            <h3 className="text-lg font-semibold text-[#16365b]">转接人工客服</h3>
            <p className="mt-2 text-sm text-[#5f7898]">
              请描述你希望人工客服协助处理的问题，系统会根据内容分配专席。
            </p>
            <textarea
              rows={5}
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              className="mt-3 w-full resize-none rounded-2xl border border-[#c7d7eb] bg-[#fbfdff] px-3 py-2 text-sm text-[#1a3e65] outline-none transition focus:border-[#7ca1ca] focus:ring-2 focus:ring-[#7ca1ca]/15"
            />
            <div className="mt-4 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setOpen(false)}
                className="rounded-full border border-[#c4d3e5] px-4 py-1.5 text-xs font-semibold text-[#4f6988] transition hover:bg-[#f5f9fe]"
              >
                取消
              </button>
              <button
                type="button"
                onClick={() => void handleOk()}
                disabled={loading || !reason.trim()}
                className="rounded-full bg-[#124a88] px-4 py-1.5 text-xs font-semibold text-white transition hover:bg-[#0f3f73] disabled:cursor-not-allowed disabled:bg-[#8da8c8]"
              >
                {loading ? "提交中..." : "提交转接"}
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
};

export default HumanTransfer;
