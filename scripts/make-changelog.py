#!/usr/bin/env python3
"""Generate a plain-language changelog for the daily firmware release.

The main section is written for non-developers: no commit hashes, file paths
or package internals. Technical details are kept inside a collapsed section.
"""

import argparse
import json
import os
import urllib.error
import urllib.request
from collections import Counter

# 面向普通用户的分类。每条提交只归入第一个匹配到的分类，
# 这样“Wi-Fi 驱动里顺手改了 LED”不会被算成两次。
TOPICS = [
    {
        "key": "wifi",
        "label": "Wi-Fi 无线网络",
        "sentence": "改善无线连接的稳定性和兼容性。",
        "keywords": [
            "wifi", "wi-fi", "wireless", "mac80211", "rtw89", "802.11",
            "ap firmware", "rfe", "efuse", "rf calibration", "wfo", "无线",
        ],
    },
    {
        "key": "port",
        "label": "2.5G 网口",
        "sentence": "改善 2.5G 网口连接百兆网络时的稳定性。",
        "keywords": [
            "2.5g", "2.5 g", "10/100", "negotiation", "phy", "mdio",
            "ethernet", "网口",
        ],
    },
    {
        "key": "ipv6",
        "label": "上网设置",
        "sentence": "调整部分上网参数，改善 IPv6、域名解析等场景的连接体验。",
        "keywords": ["ipv6", "dnsmasq", "odhcpd", "dns", "dhcp", "拨号", "dns"],
    },
    {
        "key": "led",
        "label": "指示灯 / 按键",
        "sentence": "完善指示灯和按键功能。",
        "keywords": ["led", "button", "指示灯", "按键"],
    },
    {
        "key": "fxs",
        "label": "电话口",
        "sentence": "完善电话口（FXS）适配。",
        "keywords": ["fxs", "slic", "voice", "telephone", "电话"],
    },
    {
        "key": "usb",
        "label": "USB / 扩展",
        "sentence": "完善 USB、扩展卡等外接功能。",
        "keywords": ["usb", "pcie", "usb3", "usb2"],
    },
    {
        "key": "cpu",
        "label": "性能 / 功耗",
        "sentence": "调整处理器频率和功耗，兼顾性能与发热。",
        "keywords": [
            "opp", "cpu", "clock", "cpll", "power", "governor", "thermal",
            "功耗", "频率", "散热",
        ],
    },
    {
        "key": "storage",
        "label": "存储兼容性",
        "sentence": "改善对部分存储芯片的兼容性。",
        "keywords": ["mtd", "spinand", "nand", "存储"],
    },
    {
        "key": "luci",
        "label": "管理页面",
        "sentence": "调整管理页面和操作体验。",
        "keywords": ["luci", "web ui", "webui", "theme", "argon", "界面"],
    },
    {
        "key": "kernel",
        "label": "系统稳定性",
        "sentence": "包含系统稳定性修复。",
        "keywords": [
            "kernel", "dma", "irq", "pinctrl", "clk", "regmap", "watchdog",
            "oom", "panic", "内核", "稳定性",
        ],
    },
]


def api_get(url, token):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": "Bearer " + token if token else "",
        "User-Agent": "rtl9617c-daily-changelog",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def classify(message):
    low = message.lower()
    for topic in TOPICS:
        if any(k in low for k in topic["keywords"]):
            return topic
    return None


def short(sha):
    return sha[:8] if sha else ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default="crysister/rtl9617c-immortalwrt")
    parser.add_argument("--prev", default="")
    parser.add_argument("--current", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--date", default="")
    parser.add_argument("--image", default="")
    parser.add_argument("--run-url", default="")
    args = parser.parse_args()

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    date = args.date or "最新"
    prev = args.prev.strip()
    current = args.current.strip()

    commits = []
    files = []
    compare_url = ""
    compare_error = ""
    if prev and prev != current:
        compare_url = f"https://github.com/{args.repo}/compare/{prev}...{current}"
        try:
            data = api_get(
                f"https://api.github.com/repos/{args.repo}/compare/{prev}...{current}",
                token,
            )
            commits = data.get("commits", [])
            files = data.get("files", [])
        except urllib.error.HTTPError as e:
            compare_error = f"HTTP {e.code}"
        except Exception as e:
            compare_error = str(e)

    items = []
    for c in commits:
        msg = (c.get("commit", {}).get("message") or "").splitlines()[0].strip()
        if msg:
            items.append((c.get("sha", ""), msg))

    counts = Counter()
    for _, msg in items:
        topic = classify(msg)
        if topic:
            counts[topic["key"]] += 1
    ordered = sorted(
        [t for t in TOPICS if counts[t["key"]]],
        key=lambda t: (-counts[t["key"]], TOPICS.index(t)),
    )
    unmatched = len(items) - sum(counts.values())

    if not prev:
        headline = "这是首次生成更新摘要，暂时没有上一版可以对比；下面是本次固件的基本信息。"
    elif prev == current:
        headline = "本次上游代码和上一版相同，属于重新构建和发布，没有代码层面的变化。"
    elif compare_error:
        headline = "这次没能自动对比上一版，可能是上游历史有调整；可以先看下面的固件信息。"
    elif not items:
        headline = "这次没有检测到上游代码变化，属于重新构建和发布。"
    elif len(items) <= 2:
        labels = "、".join(t["label"] for t in ordered[:2]) or "一些细节"
        headline = f"这次更新内容不多，主要是 {labels} 方面的小幅调整。"
    else:
        labels = "、".join(t["label"] for t in ordered[:2]) or "稳定性和兼容性"
        headline = f"这次更新主要涉及 {labels}，偏向稳定性和兼容性改进。"

    lines = []
    lines.append(f"# {date} 固件更新")
    lines.append("")
    lines.append("> 本摘要由脚本根据上游提交自动生成，仅供快速了解变化；具体改动以提交记录和固件实测为准。")
    lines.append("")
    lines.append(f"**一句话总结：** {headline}")
    lines.append("")

    lines.append("## 本次更新概览")
    lines.append("")
    if ordered:
        for topic in ordered[:6]:
            lines.append(f"- **{topic['label']}**：{topic['sentence']}")
        if len(ordered) > 6 or unmatched:
            lines.append("- **其他细节**：还有一些小修小补。")
    elif prev == current:
        lines.append("- 本次上游代码和上一版相同，没有代码变化。")
    elif prev and prev != current and not compare_error:
        lines.append("- 本次没有检测到上游代码变化。")
    elif compare_error:
        lines.append("- 本次无法自动对比上一版，建议查看文末的技术细节。")
    else:
        lines.append("- 首次生成摘要，暂无历史对比。")

    lines.append("- **EasyTier Pro**：仍然内置在固件里，刷机后不用重新安装；普通升级会保留原来的配置。")
    lines.append("")

    lines.append("## 升级提示")
    lines.append("")
    lines.append("- 适用设备：友华 PT1570-H10 2.5G（CU 版）")
    lines.append("- 在 LuCI 管理页面「系统 → 备份/升级」上传固件，默认会保留现有配置。")
    lines.append("- 只有主动选择“不保留配置”或使用 `sysupgrade -n`，才会清空配置。")
    if args.image and os.path.exists(args.image):
        size_mb = os.path.getsize(args.image) / (1024 * 1024)
        lines.append(f"- 固件大小：约 {size_mb:.1f} MB")
    lines.append("")

    lines.append("<details>")
    lines.append("<summary>技术细节（给开发者/想深入看的人）</summary>")
    lines.append("")
    lines.append(f"- 上游仓库：`{args.repo}`")
    lines.append(f"- 上一版提交：`{short(prev) or '无'}`")
    lines.append(f"- 本次提交：`{short(current)}`")
    if compare_url:
        lines.append(f"- 对比链接：{compare_url}")
    if args.run_url:
        lines.append(f"- 本次构建：{args.run_url}")
    if compare_error:
        lines.append(f"- 自动对比失败：{compare_error}")
    lines.append("")

    if items:
        lines.append("### 提交列表")
        lines.append("")
        for sha, msg in items[:100]:
            lines.append(f"- `{short(sha)}` {msg}")
        if len(items) > 100:
            lines.append(f"- ……另有 {len(items) - 100} 条未列出")
        lines.append("")

    if files:
        lines.append("### 改动文件")
        lines.append("")
        for f in files[:40]:
            status = f.get("status", "changed")
            lines.append(
                f"- `{f.get('filename', '')}`（{status}，+{f.get('additions', 0)}/-{f.get('deletions', 0)}）"
            )
        if len(files) > 40:
            lines.append(f"- ……另有 {len(files) - 40} 个文件未列出")
        lines.append("")

    lines.append("</details>")
    lines.append("")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))

    print(f"wrote {args.out}: {len(items)} commits, {len(files)} files")


if __name__ == "__main__":
    main()
