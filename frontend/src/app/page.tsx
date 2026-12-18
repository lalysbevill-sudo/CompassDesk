"use client";

import { useState } from "react";
import { CopilotChat } from "@copilotkit/react-ui";

interface FactItem {
  label: string;
  value: string;
  confirmed: boolean;
}

export default function HomePage() {
  const [facts] = useState<FactItem[]>([
    { label: "目标方向", value: "待确认（输入后自动沉淀）", confirmed: false },
    { label: "核心硬指标", value: "待确认（严禁自动填 0）", confirmed: false },
  ]);

  return (
    <main style={{ display: "grid", gridTemplateColumns: "1fr 360px", height: "100vh" }}>
      <section style={{ borderRight: "1px solid #E5E7EB", display: "flex", flexDirection: "column" }}>
        <header style={{ padding: "14px 20px", borderBottom: "1px solid #E5E7EB", background: "#FFFFFF" }}>
          <strong>CompassDesk</strong>
          <span style={{ marginLeft: 10, fontSize: 13, color: "#6B7280" }}>
            专业领域有状态问答工作台
          </span>
        </header>
        <div style={{ flex: 1, overflow: "hidden" }}>
          <CopilotChat
            labels={{
              title: "专业顾问",
              initial: "你好，请用两段话介绍你的背景与目标，或直接提出具体问题。",
            }}
          />
        </div>
      </section>

      <aside style={{ padding: 20, background: "#FFFFFF", overflowY: "auto" }}>
        <h2 style={{ marginTop: 0, fontSize: 16 }}>结构化客户档案（硬事实真源）</h2>
        <p style={{ fontSize: 12, color: "#6B7280", lineHeight: 1.5 }}>
          硬事实由 PostgreSQL 独占存储并经你确认锁定；长期偏好与沟通上下文由 Mem0 + VoyageAI 软记忆层辅助召回。
        </p>
        <ul style={{ listStyle: "none", padding: 0, marginTop: 16, display: "grid", gap: 10 }}>
          {facts.map((item) => (
            <li
              key={item.label}
              style={{
                padding: 12,
                borderRadius: 8,
                border: "1px solid #E5E7EB",
                background: "#FAF8F5",
              }}
            >
              <div style={{ fontSize: 12, color: "#6B7280" }}>{item.label}</div>
              <div style={{ fontSize: 14, fontWeight: 500, marginTop: 4 }}>{item.value}</div>
            </li>
          ))}
        </ul>
      </aside>
    </main>
  );
}
