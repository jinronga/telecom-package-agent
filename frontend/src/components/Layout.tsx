import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Select, Spin } from "antd";
import { Link, useLocation } from "react-router-dom";
import { useUser } from "@/contexts/UserContext";
import { ApiUser, getUserInfo, getUsersPage } from "@/services/api";

const USER_PAGE_SIZE = 20;

const navItems = [
  { key: "/chat", label: "服务对话", subtitle: "Agent Console", badge: "AI" },
  { key: "/dashboard", label: "运营仪表盘", subtitle: "Business Snapshot", badge: "OPS" },
  { key: "/users", label: "号码管理", subtitle: "Subscriber Directory", badge: "CRM" },
  { key: "/packages", label: "套餐管理", subtitle: "Offer Catalog", badge: "SKU" },
  { key: "/benefits", label: "权益中心", subtitle: "Benefits Vault", badge: "LOY" },
];

interface Props {
  children: React.ReactNode;
}

const mergeUsers = (current: ApiUser[], incoming: ApiUser[]) => {
  const merged = [...current];
  const indexMap = new Map<number, number>();
  merged.forEach((item, idx) => indexMap.set(item.id, idx));

  for (const item of incoming) {
    const existingIndex = indexMap.get(item.id);
    if (existingIndex === undefined) {
      indexMap.set(item.id, merged.length);
      merged.push(item);
      continue;
    }
    merged[existingIndex] = item;
  }

  return merged;
};

const Layout: React.FC<Props> = ({ children }) => {
  const location = useLocation();
  const { userId, setUserId } = useUser();
  const [users, setUsers] = useState<ApiUser[]>([]);
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [keyword, setKeyword] = useState("");
  const [loadingUsers, setLoadingUsers] = useState(false);
  const loadingUsersRef = useRef(false);

  const selectedKey = useMemo(() => {
    if (location.pathname.startsWith("/dashboard")) return "/dashboard";
    if (location.pathname.startsWith("/users")) return "/users";
    if (location.pathname.startsWith("/packages")) return "/packages";
    if (location.pathname.startsWith("/benefits")) return "/benefits";
    return "/chat";
  }, [location.pathname]);

  const selectedNav = useMemo(
    () => navItems.find((item) => item.key === selectedKey) ?? navItems[0],
    [selectedKey]
  );

  const hasMoreUsers = users.length < total;

  const loadUsers = useCallback(
    async (nextPage: number, nextKeyword: string, reset: boolean) => {
      if (loadingUsersRef.current) return;
      loadingUsersRef.current = true;
      setLoadingUsers(true);
      try {
        const result = await getUsersPage({
          page: nextPage,
          page_size: USER_PAGE_SIZE,
          keyword: nextKeyword || undefined,
        });
        setTotal(result.total);
        setPage(result.page);
        setUsers((prev) => (reset ? result.items : mergeUsers(prev, result.items)));
      } finally {
        loadingUsersRef.current = false;
        setLoadingUsers(false);
      }
    },
    []
  );

  useEffect(() => {
    void loadUsers(1, "", true);
  }, [loadUsers]);

  useEffect(() => {
    const handleUsersUpdated = () => {
      void loadUsers(1, keyword, true);
    };
    window.addEventListener("telecom-users-updated", handleUsersUpdated);
    return () => {
      window.removeEventListener("telecom-users-updated", handleUsersUpdated);
    };
  }, [keyword, loadUsers]);

  useEffect(() => {
    if (!userId || users.some((item) => String(item.id) === userId)) return;

    void getUserInfo(userId)
      .then((user) => {
        setUsers((prev) => mergeUsers(prev, [user]));
      })
      .catch(() => undefined);
  }, [userId, users]);

  const userOptions = useMemo(
    () =>
      users.map((item) => ({
        value: item.id,
        label: `${item.phone_number}${
          item.name ? ` · ${item.name}` : ""
        } (ID:${item.id})`,
      })),
    [users]
  );

  return (
    <div className="min-h-screen">
      <aside className="fixed inset-y-0 left-0 hidden w-72 flex-col border-r border-[#ced9ea] bg-white/88 px-5 py-5 backdrop-blur-lg lg:flex">
        <div className="ops-panel px-4 py-4">
          <div className="text-[10px] uppercase tracking-[0.22em] text-[#55779f]">
            Telecom Service Platform
          </div>
          <div className="mt-1 flex items-center justify-between">
            <div className="text-base font-bold text-[#112c4a]">运营中台</div>
            <span className="rounded-full border border-[#b4c7df] bg-[#f4f8ff] px-2 py-0.5 text-[10px] font-semibold text-[#215387]">
              v1.0
            </span>
          </div>
          <p className="mt-2 text-xs leading-relaxed text-[#617c9b]">
            面向客服与运营团队的统一业务工作区。
          </p>
        </div>

        <div className="mt-6 space-y-1">
          {navItems.map((item) => {
            const isActive = selectedKey === item.key;
            return (
              <Link key={item.key} to={item.key} className="ops-nav-link" data-active={isActive}>
                <div className="flex min-w-0 items-center gap-3">
                  <span className="ops-nav-marker" />
                  <div className="min-w-0">
                    <div className="truncate text-sm font-semibold">{item.label}</div>
                    <div className="truncate text-[11px] text-[#7a8fa8]">{item.subtitle}</div>
                  </div>
                </div>
                <span className="rounded border border-[#c4d1e4] bg-white px-1.5 py-0.5 text-[10px] font-semibold tracking-wide text-[#5f7998]">
                  {item.badge}
                </span>
              </Link>
            );
          })}
        </div>

        <div className="mt-auto grid gap-2">
          <div className="ops-panel ops-panel-muted px-3 py-3">
            <div className="text-[11px] uppercase tracking-[0.12em] text-[#607c9f]">
              Active Segment
            </div>
            <div className="mt-1 text-sm font-semibold text-[#16375f]">
              {selectedNav.subtitle}
            </div>
          </div>
          <div className="ops-panel ops-panel-muted px-3 py-3">
            <div className="text-[11px] uppercase tracking-[0.12em] text-[#607c9f]">
              Directory Cache
            </div>
            <div className="mt-1 text-sm font-semibold text-[#16375f]">
              {users.length}/{total} users
            </div>
            <div className="mt-1 text-[11px] text-[#7691b1]">
              keyword: {keyword || "all"}
            </div>
          </div>
        </div>
      </aside>

      <div className="lg:pl-72">
        <header className="sticky top-0 z-30 border-b border-[#cfdaeb] bg-white/82 backdrop-blur-lg">
          <div className="mx-auto flex w-full max-w-[1480px] flex-wrap items-center justify-between gap-3 px-4 py-3 md:px-6 lg:px-8">
            <div className="min-w-0">
              <div className="text-[10px] uppercase tracking-[0.22em] text-[#5b7da3]">
                Telecom Operations Suite
              </div>
              <div className="mt-1 flex items-center gap-2">
                <h1 className="ops-page-title text-lg text-[#122b49]">{selectedNav.label}</h1>
                <span className="rounded border border-[#bfd1e8] bg-[#f0f6ff] px-2 py-0.5 text-[10px] font-semibold tracking-[0.1em] text-[#1d588f]">
                  LIVE
                </span>
              </div>
            </div>

            <div className="flex min-w-[280px] flex-1 items-center justify-end gap-3">
              <div className="ops-panel flex min-w-[260px] items-center gap-2 px-3 py-2">
                <div className="min-w-0">
                  <div className="text-[10px] uppercase tracking-[0.12em] text-[#6a819d]">
                    Active User
                  </div>
                  <div className="text-xs font-semibold text-[#1a3d66]">ID {userId}</div>
                </div>
                <Select
                  value={Number(userId)}
                  options={userOptions}
                  onChange={(nextUserId) => setUserId(String(nextUserId))}
                  showSearch
                  filterOption={false}
                  placeholder="选择手机号"
                  onSearch={(nextKeyword) => {
                    const normalized = nextKeyword.trim();
                    setKeyword(normalized);
                    void loadUsers(1, normalized, true);
                  }}
                  onPopupScroll={(e) => {
                    const target = e.target as HTMLDivElement;
                    const nearBottom =
                      target.scrollHeight - target.scrollTop - target.clientHeight < 24;
                    if (nearBottom && hasMoreUsers && !loadingUsers) {
                      void loadUsers(page + 1, keyword, false);
                    }
                  }}
                  notFoundContent={loadingUsers ? <Spin size="small" /> : "暂无用户"}
                  className="w-60"
                  size="middle"
                  dropdownStyle={{ maxHeight: 280, overflow: "auto" }}
                />
              </div>
            </div>
          </div>

          <div className="overflow-x-auto px-4 pb-3 lg:hidden">
            <div className="flex min-w-max gap-2">
              {navItems.map((item) => {
                const isActive = selectedKey === item.key;
                return (
                  <Link
                    key={item.key}
                    to={item.key}
                    className={`rounded-full border px-3 py-1.5 text-xs font-semibold transition ${
                      isActive
                        ? "border-[#96b3d6] bg-[#edf4ff] text-[#1b4f84]"
                        : "border-[#d0dced] bg-white text-[#4d6785] hover:border-[#bfd0e6]"
                    }`}
                  >
                    {item.label}
                  </Link>
                );
              })}
            </div>
          </div>
        </header>

        <main className="mx-auto w-full max-w-[1480px] px-4 py-4 md:px-6 md:py-6 lg:px-8">
          {children}
        </main>
      </div>
    </div>
  );
};

export default Layout;
