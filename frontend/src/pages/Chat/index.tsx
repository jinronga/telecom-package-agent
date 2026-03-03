import React, { useMemo } from "react";

import MessageList from "./components/MessageList";
import InputArea from "./components/InputArea";
import SuggestionChips from "./components/SuggestionChips";
import HumanTransfer from "./components/HumanTransfer";
import { useChat } from "./hooks/useChat";
import { useUser } from "@/contexts/UserContext";

const ChatPage: React.FC = () => {
  const { userId, userPhone } = useUser();
  const {
    messages,
    loading,
    needHuman,
    lastError,
    sendMessage,
    sendQuickReply,
    transferToHuman,
  } = useChat();

  const latestAgentSuggestions = useMemo(() => {
    for (let i = messages.length - 1; i >= 0; i -= 1) {
      const msg = messages[i];
      if (msg.type === "agent" && msg.suggestions?.length) {
        return msg.suggestions;
      }
    }
    return [] as string[];
  }, [messages]);
  const userDisplay = userPhone ? userPhone : `ID:${userId}`;

  return (
    <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_330px]">
      <section className="ops-panel flex min-h-[72vh] flex-col p-4 md:p-5">
        <div className="mb-3 flex flex-wrap items-start justify-between gap-3">
          <div>
            <div className="text-[10px] uppercase tracking-[0.16em] text-[#5f7e9f]">
              Conversational Operations
            </div>
            <h2 className="mt-1 text-2xl font-bold text-[#153253]">智能服务会话台</h2>
            <p className="mt-1 text-sm text-[#5f7898]">
              当前用户：{userDisplay}。支持套餐咨询、用量查询、权益领取与人工转接联动。
            </p>
          </div>
          <div className="rounded-xl border border-[#c7d6e8] bg-[#f5f9ff] px-3 py-2 text-right">
            <div className="text-[10px] uppercase tracking-[0.1em] text-[#6d84a2]">
              Session Status
            </div>
            <div className="mt-1 text-xs font-semibold text-[#1d4a7a]">
              {loading ? "机器人处理中" : "会话在线"}
            </div>
          </div>
        </div>

        <div className="relative flex flex-1 flex-col">
          {loading ? (
            <div className="pointer-events-none absolute right-3 top-3 rounded-full border border-[#c9d8ea] bg-white/95 px-2.5 py-1 text-[11px] font-semibold text-[#285485] shadow-sm">
              正在思考...
            </div>
          ) : null}
          <div className="flex h-full min-h-[58vh] flex-col">
            <MessageList messages={messages} />
            {latestAgentSuggestions.length > 0 && (
              <SuggestionChips
                suggestions={latestAgentSuggestions}
                onClick={(text) => void sendQuickReply(text)}
              />
            )}
            <InputArea loading={loading} onSend={sendMessage} />
            <HumanTransfer visible={needHuman} onTransfer={transferToHuman} />
            {lastError && (
              <div className="mt-2 rounded-xl border border-[#e3c3c3] bg-[#fff3f3] px-3 py-2 text-xs text-[#9b4242]">
                {lastError}
              </div>
            )}
          </div>
        </div>
      </section>

      <aside className="space-y-4">
        <div className="ops-panel p-4">
          <div className="text-xs font-semibold uppercase tracking-[0.1em] text-[#5f7e9f]">
            Assistant Scope
          </div>
          <ul className="mt-2 space-y-2 text-sm text-[#35516f]">
            <li className="rounded-xl border border-[#d6e1ef] bg-[#f9fbff] px-3 py-2">
              套餐推荐与对比
            </li>
            <li className="rounded-xl border border-[#d6e1ef] bg-[#f9fbff] px-3 py-2">
              流量/语音用量分析
            </li>
            <li className="rounded-xl border border-[#d6e1ef] bg-[#f9fbff] px-3 py-2">
              权益查询与领取
            </li>
            <li className="rounded-xl border border-[#d6e1ef] bg-[#f9fbff] px-3 py-2">
              投诉分流与转人工
            </li>
          </ul>
        </div>

        <div className="ops-panel p-4">
          <div className="text-xs font-semibold uppercase tracking-[0.1em] text-[#5f7e9f]">
            Suggested Prompts
          </div>
          <div className="mt-2 space-y-2 text-xs text-[#4f6988]">
            <p className="rounded-xl border border-[#d7e1ef] bg-[#f8fbff] px-3 py-2">
              “我这月流量还剩多少，是否需要加油包？”
            </p>
            <p className="rounded-xl border border-[#d7e1ef] bg-[#f8fbff] px-3 py-2">
              “按 60 元以内预算推荐 2 个套餐。”
            </p>
            <p className="rounded-xl border border-[#d7e1ef] bg-[#f8fbff] px-3 py-2">
              “帮我看看有没有待领取权益。”
            </p>
          </div>
        </div>
      </aside>
    </div>
  );
};

export default ChatPage;
