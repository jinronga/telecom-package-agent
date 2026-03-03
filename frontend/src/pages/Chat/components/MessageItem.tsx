import React from "react";

import type { Message } from "../types";

interface Props {
  message: Message;
}

const MessageItem: React.FC<Props> = ({ message }) => {
  const isUser = message.type === "user";
  const isAgent = message.type === "agent";
  const isHuman = message.type === "human";

  const align = isUser ? "justify-end" : "justify-start";
  const contentAlign = isUser ? "items-end" : "items-start";

  const bubbleBase = "inline-block rounded-2xl px-4 py-2.5 text-sm shadow-sm";
  const bubbleColor = isUser
    ? "border border-[#0f3d72] bg-[#124a88] text-white"
    : isAgent
    ? "border border-[#d0dcec] bg-white text-[#203a58]"
    : isHuman
    ? "border border-[#b9ddd7] bg-[#edfaf6] text-[#186c5f]"
    : "border border-[#e2c7c7] bg-[#fff5f4] text-[#7d3a3a]";

  const timeText = message.timestamp.toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });

  const nameLabel = isUser
    ? "我"
    : isAgent
    ? "智能助手"
    : isHuman
    ? "人工客服"
    : "系统";

  return (
    <div className={`mb-3 flex ${align}`}>
      {!isUser && (
        <div
          className={`mr-2 flex h-8 w-8 items-center justify-center rounded-full border text-xs font-semibold ${
            isAgent
              ? "border-[#bfd1e6] bg-[#edf4ff] text-[#1a4f84]"
              : isHuman
              ? "border-[#b9ddd7] bg-[#e9f8f4] text-[#1b6a5f]"
              : "border-[#e5c8c8] bg-[#fff2f1] text-[#8a4646]"
          }`}
        >
          {nameLabel.slice(0, 1)}
        </div>
      )}
      <div className={`flex max-w-[min(75vw,42rem)] flex-col ${contentAlign}`}>
        <div className={`${bubbleBase} ${bubbleColor}`}>
          <p className="m-0 whitespace-pre-wrap break-words leading-relaxed">
            {message.content}
          </p>
        </div>
        <div className="mt-1 text-[11px] text-[#7a8ea9]">{timeText}</div>
      </div>
      {isUser && (
        <div className="ml-2 flex h-8 w-8 items-center justify-center rounded-full border border-[#0f3d72] bg-[#124a88] text-xs font-semibold text-white">
          我
        </div>
      )}
    </div>
  );
};

export default MessageItem;
