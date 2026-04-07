import tkinter as tk
from tkinter import font
import json
import os
from pathlib import Path
import time
from datetime import datetime

# 状态配置 - 橙色 Claude 风格
STATES = {
    "idle": {"text": "待命中", "color": "#6b7280", "bg": "#f0f0f0"},
    "writing": {"text": "写代码中", "color": "#22c55e", "bg": "#e8f5e9"},
    "researching": {"text": "查资料中", "color": "#3b82f6", "bg": "#e3f2fd"},
    "executing": {"text": "执行中", "color": "#22c55e", "bg": "#e8f5e9"},
    "syncing": {"text": "同步中", "color": "#f59e0b", "bg": "#fff8e1"},
    "error": {"text": "出错了", "color": "#ef4444", "bg": "#ffebee"},
}

# 统计文件路径
STATS_FILE = Path(__file__).parent / "stats.json"

class ClementineAvatar(tk.Canvas):
    """绘制像素风 Clementine - 带场景"""
    def __init__(self, parent, size=64, state="idle", body_color="#fb923c", shadow_color="#f97316"):
        super().__init__(parent, width=size, height=size,
                        bg="#000001", highlightthickness=0)
        self.size = size
        self.state = state
        self.pixel_size = 3  # 每个像素的大小
        self.anim_frame = 0  # 动画帧
        self.animating = True  # 是否正在动画
        self.body_color = body_color  # 身体颜色
        self.shadow_color = shadow_color  # 阴影颜色
        self.interact_mode = False  # 互动模式
        self.interact_frame = 0  # 互动动画帧
        self.draw()
        self.animate()  # 启动动画循环

    def animate(self):
        """动画循环"""
        if self.animating:
            self.anim_frame += 1
            self.delete("all")
            self.draw()
            # 根据状态调整动画速度
            if self.state in ["writing", "executing"]:
                delay = 150  # 工作时动画快一些
            elif self.state == "idle":
                delay = 300  # idle 时慢一些
            else:
                delay = 200

            # 检查互动动画
            if hasattr(self, 'interact_mode') and self.interact_mode:
                self.interact_frame += 1
                if self.interact_frame > 20:  # 互动动画持续 20 帧
                    self.interact_mode = False
                    self.interact_frame = 0

            self.after(delay, self.animate)

    def wave(self):
        """挥手互动"""
        self.interact_mode = True
        self.interact_frame = 0
        self.draw()

    def draw(self):
        ps = self.pixel_size

        if self.state in ["writing", "executing"]:
            self.draw_working(ps)
        elif self.state == "idle":
            self.draw_idle(ps)
        elif self.state == "researching":
            self.draw_researching(ps)
        elif self.state == "error":
            self.draw_error(ps)
        else:
            self.draw_idle(ps)

    def draw_working(self, ps):
        """工作场景：坐在电脑前敲键盘"""
        cx = self.size // 2
        cy = self.size // 2
        eye_color = "#1f2937"
        body_color = self.body_color
        shadow_color = self.shadow_color

        # 桌子 (灰色)
        for i in range(18):
            self.create_rectangle(cx - 30 + i*ps, cy + 5, cx - 30 + i*ps + ps, cy + 5 + ps,
                                 fill="#6b7280", outline="")
        # 桌腿
        self.create_rectangle(cx - 25, cy + 6, cx - 20, cy + 20, fill="#4b5563", outline="")
        self.create_rectangle(cx + 20, cy + 6, cx + 25, cy + 20, fill="#4b5563", outline="")

        # 显示器
        self.create_rectangle(cx - 15, cy - 15, cx + 15, cy + 5, fill="#374151", outline="")
        self.create_rectangle(cx - 12, cy - 12, cx + 12, cy, fill="#10b981", outline="")  # 屏幕
        # 屏幕内容（代码行 - 闪烁动画）
        blink = (self.anim_frame // 5) % 2
        for i in range(3):
            alpha = 0.6 + (blink * 0.4 if i == (self.anim_frame % 3) else 0.4)
            self.create_rectangle(cx - 10, cy - 10 + i*5, cx - 2, cy - 8 + i*5, fill="#86efac", outline="")
        # 光标闪烁
        cursor_x = cx - 8 + ((self.anim_frame // 2) % 8) * ps
        self.create_rectangle(cursor_x, cy - 5, cursor_x + ps, cy - 3, fill="#ffffff", outline="")

        # 键盘
        self.create_rectangle(cx - 12, cy + 2, cx + 12, cy + 6, fill="#1f2937", outline="")

        # Clementine 坐在桌前
        # 身体（坐在椅子上）
        for row in range(5):
            for col in range(4):
                self.create_rectangle(cx - 25 + col*ps, cy - 12 + row*ps,
                                     cx - 25 + col*ps + ps, cy - 12 + row*ps + ps,
                                     fill=body_color, outline="")

        # 头部
        for row in range(4):
            for col in range(6):
                self.create_rectangle(cx - 30 + col*ps, cy - 24 + row*ps,
                                     cx - 30 + col*ps + ps, cy - 24 + row*ps + ps,
                                     fill=body_color, outline="")

        # 眼睛（盯着屏幕 - 眨眼动画）
        blink_frame = (self.anim_frame // 20) % 10
        if blink_frame < 8:  # 80% 时间眼睛是睁开的
            self.create_rectangle(cx - 22, cy - 20, cx - 19, cy - 17, fill=eye_color, outline="")
        else:  # 20% 时间眨眼
            self.create_line(cx - 22, cy - 19, cx - 19, cy - 18, fill=eye_color, width=2)

        # 手在键盘上（动画）
        hand_offset = (self.anim_frame % 3) - 1
        self.create_rectangle(cx - 18, cy, cx - 15, cy + 3, fill=self.shadow_color, outline="")
        self.create_rectangle(cx - 10 + hand_offset*ps, cy, cx - 7 + hand_offset*ps, cy + 3,
                             fill=self.shadow_color, outline="")

    def draw_idle(self, ps):
        """待命场景：坐在沙发上喝咖啡"""
        cx = self.size // 2
        cy = self.size // 2
        eye_color = "#1f2937"
        body_color = self.body_color
        shadow_color = self.shadow_color

        # 互动模式 - 挥手
        if hasattr(self, 'interact_mode') and self.interact_mode:
            self.draw_idle_waving(ps, cx, cy, eye_color, body_color, shadow_color)
            return

        # 沙发（棕色）
        for row in range(5):
            for col in range(14):
                self.create_rectangle(cx - 35 + col*ps, cy + 2, cx - 35 + col*ps + ps,
                                     cy + 2 + ps, fill="#92400e", outline="")
        # 沙发靠背
        for row in range(6):
            for col in range(3):
                self.create_rectangle(cx - 38 + col*ps, cy - 6 + row*ps,
                                     cx - 38 + col*ps + ps, cy - 6 + row*ps + ps,
                                     fill="#78350f", outline="")

        # Clementine 坐在沙发上
        # 身体
        for row in range(5):
            for col in range(4):
                self.create_rectangle(cx - 15 + col*ps, cy - 8 + row*ps,
                                     cx - 15 + col*ps + ps, cy - 8 + row*ps + ps,
                                     fill=self.body_color, outline="")

        # 头部
        for row in range(4):
            for col in range(6):
                self.create_rectangle(cx - 20 + col*ps, cy - 20 + row*ps,
                                     cx - 20 + col*ps + ps, cy - 20 + row*ps + ps,
                                     fill=self.body_color, outline="")

        # 眼睛（微笑 - 眨眼动画）
        blink_frame = (self.anim_frame // 15) % 10
        if blink_frame < 8:  # 80% 时间眼睛是睁开的
            self.create_rectangle(cx - 12, cy - 16, cx - 9, cy - 13, fill=eye_color, outline="")
            self.create_rectangle(cx - 3, cy - 16, cx, cy - 13, fill=eye_color, outline="")
        else:  # 眨眼
            self.create_line(cx - 12, cy - 15, cx - 9, cy - 14, fill=eye_color, width=2)
            self.create_line(cx - 3, cy - 15, cx, cy - 14, fill=eye_color, width=2)

        # 手拿着咖啡杯
        self.create_rectangle(cx + 5, cy - 5, cx + 8, cy, fill=self.shadow_color, outline="")
        # 咖啡杯（白色）
        self.create_rectangle(cx + 10, cy - 8, cx + 16, cy - 2, fill="#f3f4f6", outline="")
        self.create_rectangle(cx + 16, cy - 6, cx + 19, cy - 4, fill="#92400e", outline="")  # 杯柄
        # 热气（动画 - 向上飘动）
        steam_offset = (self.anim_frame // 3) % 5
        for i in range(3):
            steam_x = cx + 11 + (i % 2) * ps
            steam_y = cy - 12 - (i * 3) - steam_offset
            if steam_y > cy - 20:
                self.create_rectangle(steam_x, steam_y, steam_x + ps, steam_y + ps,
                                     fill="#e5e7eb", outline="")

        # 脚
        self.create_rectangle(cx - 12, cy + 2, cx - 9, cy + 8, fill=self.shadow_color, outline="")
        self.create_rectangle(cx - 3, cy + 2, cx, cy + 8, fill=self.shadow_color, outline="")

    def draw_idle_waving(self, ps, cx, cy, eye_color, body_color, shadow_color):
        """待命互动场景：挥手打招呼"""
        # 沙发（简化）
        for row in range(5):
            for col in range(14):
                self.create_rectangle(cx - 35 + col*ps, cy + 2, cx - 35 + col*ps + ps,
                                     cy + 2 + ps, fill="#92400e", outline="")

        # 身体
        for row in range(5):
            for col in range(4):
                self.create_rectangle(cx - 15 + col*ps, cy - 8 + row*ps,
                                     cx - 15 + col*ps + ps, cy - 8 + row*ps + ps,
                                     fill=body_color, outline="")

        # 头部
        for row in range(4):
            for col in range(6):
                self.create_rectangle(cx - 20 + col*ps, cy - 20 + row*ps,
                                     cx - 20 + col*ps + ps, cy - 20 + row*ps + ps,
                                     fill=body_color, outline="")

        # 眼睛（开心 - 弯成弧形）
        self.create_line(cx - 13, cy - 15, cx - 8, cy - 14, fill=eye_color, width=2)
        self.create_line(cx - 4, cy - 15, cx + 1, cy - 14, fill=eye_color, width=2)

        # 手挥舞（动画）
        wave_offset = (self.interact_frame // 3) % 4
        self.create_rectangle(cx + 5, cy - 8, cx + 8, cy - 3, fill=shadow_color, outline="")  # 手臂
        # 手掌上下挥动
        hand_y = cy - 12 + (wave_offset % 2) * 3
        self.create_rectangle(cx + 6, hand_y, cx + 12, hand_y + 5, fill=shadow_color, outline="")

        # 脚
        self.create_rectangle(cx - 12, cy + 2, cx - 9, cy + 8, fill=shadow_color, outline="")
        self.create_rectangle(cx - 3, cy + 2, cx, cy + 8, fill=shadow_color, outline="")

    def draw_researching(self, ps):
        """搜索场景：拿着放大镜查找"""
        cx = self.size // 2
        cy = self.size // 2
        eye_color = "#1f2937"
        body_color = self.body_color
        shadow_color = self.shadow_color

        # Clementine 站着，拿着放大镜
        # 身体
        for row in range(6):
            for col in range(4):
                self.create_rectangle(cx - 10 + col*ps, cy - 6 + row*ps,
                                     cx - 10 + col*ps + ps, cy - 6 + row*ps + ps,
                                     fill=self.body_color, outline="")

        # 头部
        for row in range(4):
            for col in range(6):
                self.create_rectangle(cx - 15 + col*ps, cy - 18 + row*ps,
                                     cx - 15 + col*ps + ps, cy - 18 + row*ps + ps,
                                     fill=self.body_color, outline="")

        # 大眼睛（好奇 - 眨眼动画）
        blink_frame = (self.anim_frame // 12) % 10
        if blink_frame < 8:
            self.create_rectangle(cx - 7, cy - 14, cx - 3, cy - 10, fill=eye_color, outline="")
            self.create_rectangle(cx + 3, cy - 14, cx + 7, cy - 10, fill=eye_color, outline="")
            # 眼白
            self.create_rectangle(cx - 6, cy - 13, cx - 4, cy - 11, fill="white", outline="")
            self.create_rectangle(cx + 4, cy - 13, cx + 6, cy - 11, fill="white", outline="")
        else:
            self.create_line(cx - 7, cy - 13, cx - 3, cy - 12, fill=eye_color, width=2)
            self.create_line(cx + 3, cy - 13, cx + 7, cy - 12, fill=eye_color, width=2)

        # 手拿着放大镜
        self.create_rectangle(cx + 8, cy - 2, cx + 11, cy + 3, fill=self.shadow_color, outline="")  # 手臂
        # 放大镜框（棕色）
        mag_x = cx + 12 - ((self.anim_frame // 8) % 3)  # 放大镜移动动画
        self.create_oval(mag_x, cy - 8, mag_x + ps*6, cy - 2, fill="#92400e", outline="#78350f", width=2)
        # 放大镜玻璃（蓝色反光）
        self.create_oval(mag_x + 2, cy - 7, mag_x + ps*6 - 2, cy - 3, fill="#60a5fa", outline="")

        # 脚
        self.create_rectangle(cx - 7, cy + 0, cx - 4, cy + 6, fill=self.shadow_color, outline="")
        self.create_rectangle(cx + 2, cy + 0, cx + 5, cy + 6, fill=self.shadow_color, outline="")

    def draw_error(self, ps):
        """错误场景：晕倒/冒烟"""
        cx = self.size // 2
        cy = self.size // 2
        body_color = "#fb923c"
        eye_color = "#1f2937"

        # Clementine 倒在地上
        # 身体（横躺）
        for row in range(3):
            for col in range(6):
                self.create_rectangle(cx - 18 + col*ps, cy + 5 + row*ps,
                                     cx - 18 + col*ps + ps, cy + 5 + row*ps + ps,
                                     fill=body_color, outline="")

        # 头部（歪着）
        for row in range(4):
            for col in range(5):
                self.create_rectangle(cx - 20 + col*ps, cy - 8 + row*ps,
                                     cx - 20 + col*ps + ps, cy - 8 + row*ps + ps,
                                     fill=body_color, outline="")

        # X 眼睛
        self.create_line(cx - 15, cy - 6, cx - 11, cy - 2, fill=eye_color, width=2)
        self.create_line(cx - 11, cy - 6, cx - 15, cy - 2, fill=eye_color, width=2)

        # 冒烟效果（动画 - 向上飘动）
        for i in range(3):
            smoke_offset = ((self.anim_frame // 2) + i * 3) % 10
            smoke_x = cx - 5 + (i * 4)
            smoke_y = cy - 10 - smoke_offset * 2
            smoke_size = ps - (smoke_offset // 3)
            if smoke_size > 0:
                self.create_rectangle(smoke_x, smoke_y, smoke_x + smoke_size * ps, smoke_y + smoke_size * ps,
                                     fill="#9ca3af", outline="")
        self.create_rectangle(cx - 5, cy - 10 - smoke_offset, cx - 2, cy - 7 - smoke_offset,
                             fill="#9ca3af", outline="")
        self.create_rectangle(cx + 2, cy - 12 - smoke_offset//2, cx + 5, cy - 9 - smoke_offset//2,
                             fill="#9ca3af", outline="")

        self.anim_frame += 1

class StateStats:
    """状态统计"""
    def __init__(self):
        self.stats_file = STATS_FILE
        self.load_stats()

    def load_stats(self):
        """加载统计数据"""
        self.today = datetime.now().strftime("%Y-%m-%d")
        self.stats = {
            "date": self.today,
            "writing": 0,
            "researching": 0,
            "executing": 0,
            "syncing": 0,
            "error": 0,
            "idle": 0,
        }
        if self.stats_file.exists():
            try:
                with open(self.stats_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if data.get("date") == self.today:
                        self.stats = data
            except:
                pass

    def save_stats(self):
        """保存统计数据"""
        with open(self.stats_file, 'w', encoding='utf-8') as f:
            json.dump(self.stats, f, ensure_ascii=False, indent=2)

    def record(self, state, duration=1):
        """记录状态持续时间（秒）"""
        # 检查是否是新的一天
        new_today = datetime.now().strftime("%Y-%m-%d")
        if new_today != self.today:
            self.today = new_today
            self.stats = {
                "date": self.today,
                "writing": 0,
                "researching": 0,
                "executing": 0,
                "syncing": 0,
                "error": 0,
                "idle": 0,
            }

        if state in self.stats:
            self.stats[state] += duration
        self.save_stats()

    def get_summary(self):
        """获取今日统计摘要"""
        total = sum(v for k, v in self.stats.items() if k != "date")
        if total == 0:
            return "今日暂未工作"

        parts = []
        if self.stats["writing"] > 0:
            parts.append(f"写代码 {self.stats['writing']}秒")
        if self.stats["researching"] > 0:
            parts.append(f"查资料 {self.stats['researching']}秒")
        if self.stats["executing"] > 0:
            parts.append(f"执行命令 {self.stats['executing']}秒")
        if self.stats["syncing"] > 0:
            parts.append(f"同步 {self.stats['syncing']}秒")

        if parts:
            return " | ".join(parts)
        return "今日暂未工作"


class StateChecker:
    def __init__(self):
        # Claude Code 会话目录
        self.sessions_dir = Path.home() / ".claude" / "sessions"
        self.projects_dir = Path.home() / ".claude" / "projects"
        self.last_state = "idle"
        self.last_detail = "待命中..."
        self.last_check_time = time.time()
        self.last_file_size = 0
        self.idle_start_time = None

    def get_latest_session(self):
        """获取最新的会话文件"""
        latest_file = None
        latest_time = 0

        for directory in [self.sessions_dir, self.projects_dir]:
            if not directory.exists():
                continue
            try:
                # 递归查找所有子目录中的 .jsonl 文件
                for f in directory.rglob("*.jsonl"):
                    try:
                        mtime = f.stat().st_mtime
                        if mtime > latest_time:
                            latest_time = mtime
                            latest_file = f
                    except:
                        pass
            except:
                pass

        return latest_file

    def analyze_session(self, filepath):
        """分析会话内容判断状态 - 读取最后 10 行检测工具调用"""
        if not filepath or not filepath.exists():
            return "idle", "等待任务中..."

        try:
            # 读取文件最后 10 行，检测最近的工具调用
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                # 取最后 10 行
                recent_lines = lines[-10:] if len(lines) > 10 else lines
                recent_content = ''.join(recent_lines)

            return self.analyze_content(recent_content)

        except Exception as e:
            return "idle", "等待任务中..."

    def analyze_content(self, content):
        """分析内容判断状态"""
        content_lower = content.lower()

        # 错误检测（最高优先级）- 严格检测
        # 只检测 JSON 格式的 is_error: true
        has_is_error_true = "is_error\": true" in content_lower or "is_error\":true" in content_lower

        # 或者检测完整的 traceback 异常链
        has_traceback_exception = ("traceback (most recent call last):" in content_lower and
                                   ("error:" in content_lower or "exception:" in content_lower))

        if has_is_error_true or has_traceback_exception:
            return "error", "遇到问题了"

        # 工具使用检测 - 检测 tool_use 块
        if "tool_use" in content_lower or "toolu_" in content_lower:
            # Bash/Shell 工具调用 → 执行中
            if "bash" in content_lower:
                return "executing", "执行命令中"
            # Read/Write/Edit 工具调用 → 写代码
            elif any(x in content_lower for x in ['read', 'write', 'edit']):
                return "writing", "写代码中"
            # WebSearch 工具调用 → 查资料
            elif "search" in content_lower or "websearch" in content_lower:
                return "researching", "查资料中"

        # JSON 格式工具名检测
        if '"name"' in content_lower:
            if '"bash"' in content_lower:
                return "executing", "执行命令中"
            elif any(x in content_lower for x in ['"read"', '"write"', '"edit"']):
                return "writing", "写代码中"
            elif '"search"' in content_lower or '"websearch"' in content_lower:
                return "researching", "查资料中"

        # 代码检测
        code_kws = ["def ", "class ", "import ", "```python", "```javascript", "```ts",
                    "代码", "function", "const ", "let ", "var ", "return "]
        if any(kw in content_lower for kw in code_kws):
            return "writing", "写代码中"

        # 搜索检测
        research_kws = ["搜索", "查找", "research", "search", "查询", "调研", "查资料"]
        if any(kw in content_lower for kw in research_kws):
            return "researching", "查资料中"

        # 执行检测
        exec_kws = ["运行", "执行", "run ", "exec ", "命令", "shell"]
        if any(kw in content_lower for kw in exec_kws):
            return "executing", "执行中"

        # 同步检测
        sync_kws = ["同步", "sync", "install", "pip", "npm", "git ", "clone"]
        if any(kw in content_lower for kw in sync_kws):
            return "syncing", "同步中"

        return "idle", "待命中"

    def check(self):
        """检查当前状态 - 基于会话文件修改时间和内容"""
        session_file = self.get_latest_session()
        current_time = time.time()

        # 没有会话文件，直接返回 idle
        if not session_file or not session_file.exists():
            if current_time - getattr(self, 'idle_start_time', current_time) > 1:
                self.last_state = "idle"
                self.last_detail = "待命中..."
            return self.last_state, self.last_detail

        try:
            mtime = session_file.stat().st_mtime
            time_since_modified = current_time - mtime

            # 如果文件超过 1.5 秒没有修改，强制进入 idle
            if time_since_modified > 1.5:
                self.last_state = "idle"
                self.last_detail = "待命中..."
                return "idle", "待命中..."

            # 文件最近被修改，分析内容
            state, detail = self.analyze_session(session_file)

            # 更新状态
            self.last_state = state
            self.last_detail = detail
            self.idle_start_time = current_time
            return state, detail

        except Exception as e:
            pass

        # 读取失败
        self.last_state = "idle"
        self.last_detail = "待命中..."
        return "idle", "待命中..."


class DesktopPet:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Claude 状态")
        self.checker = StateChecker()
        self.stats = StateStats()  # 状态统计

        # 窗口设置
        self.root.overrideredirect(True)  # 无边框
        self.root.attributes("-topmost", True)  # 置顶
        self.root.attributes("-alpha", 0.92)  # 透明度

        # Windows 透明背景
        self.root.wm_attributes("-transparentcolor", "#000001")
        self.root.configure(bg="#000001")

        # 获取屏幕尺寸
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # 窗口尺寸
        width, height = 320, 140
        x = screen_width - width - 20
        y = 20

        self.root.geometry(f"{width}x{height}+{x}+{y}")

        # 状态跟踪
        self.is_locked = False  # 是否锁定位置
        self.body_color = "#fb923c"  # 身体颜色（默认橙色）
        self.shadow_color = "#f97316"  # 阴影颜色

        # 统计跟踪
        self.last_state_time = time.time()
        self.last_recorded_state = None

        # 创建主框架
        self.frame = tk.Frame(self.root, bg="#000001", relief="flat", borderwidth=0)
        self.frame.pack(fill="both", expand=True)

        # 内容容器
        self.content_frame = tk.Frame(self.frame, bg="#000001")
        self.content_frame.pack(fill="both", expand=True)

        # 橙色 Clementine 像素小人
        self.avatar = ClementineAvatar(self.content_frame, size=56, state="idle")
        self.avatar.pack(side="left", padx=8, pady=5)

        # 文本框架
        text_frame = tk.Frame(self.content_frame, bg="#000001")
        text_frame.pack(side="right", fill="both", expand=True, padx=5, pady=5)

        # 状态名称（默认隐藏，鼠标悬停显示）
        self.status_font = font.Font(family="Microsoft YaHei", size=12, weight="bold")
        self.status_label = tk.Label(
            text_frame, text="待命中", font=self.status_font,
            bg="#000001", fg="#666666", anchor="w"
        )
        self.status_label.pack(anchor="w")
        self.status_label.pack_forget()  # 默认隐藏

        # 详情（默认隐藏）
        self.detail_font = font.Font(family="Microsoft YaHei", size=9)
        self.detail_label = tk.Label(
            text_frame, text="等待任务中...", font=self.detail_font,
            bg="#000001", fg="#888888", anchor="w"
        )
        self.detail_label.pack(anchor="w")
        self.detail_label.pack_forget()  # 默认隐藏

        # 鼠标悬停显示文字
        self.showing_text = False

        self.content_frame.bind("<Enter>", self.show_text)
        self.content_frame.bind("<Leave>", self.hide_text)
        self.avatar.bind("<Enter>", self.show_text)
        self.avatar.bind("<Leave>", self.hide_text)

        # 拖动功能
        self.drag_start_x = 0
        self.drag_start_y = 0

        self.frame.bind("<Button-1>", self.start_drag)
        self.frame.bind("<B1-Motion>", self.drag_window)
        self.avatar.bind("<Button-1>", self.start_drag)
        self.avatar.bind("<B1-Motion>", self.drag_window)
        self.status_label.bind("<Button-1>", self.start_drag)
        self.status_label.bind("<B1-Motion>", self.drag_window)
        self.detail_label.bind("<Button-1>", self.start_drag)
        self.detail_label.bind("<B1-Motion>", self.drag_window)

        # 双击关闭
        self.frame.bind("<Double-Button-1>", self.close_window)
        self.avatar.bind("<Double-Button-1>", self.close_window)
        self.content_frame.bind("<Double-Button-1>", self.close_window)

        # 单击互动 - 挥手
        self.avatar.bind("<Button-1>", self.on_click)
        self.content_frame.bind("<Button-1>", self.on_click)

        # 右键菜单
        self.frame.bind("<Button-3>", self.show_menu)
        self.avatar.bind("<Button-3>", self.show_menu)
        self.content_frame.bind("<Button-3>", self.show_menu)

        # 右键菜单
        self.menu = tk.Menu(self.root, tearoff=0)

        # 更换颜色子菜单
        self.color_menu = tk.Menu(self.menu, tearoff=0)
        self.color_menu.add_command(label="橙色 (默认)", command=lambda: self.change_color("#fb923c", "#f97316"))
        self.color_menu.add_command(label="蓝色", command=lambda: self.change_color("#60a5fa", "#3b82f6"))
        self.color_menu.add_command(label="绿色", command=lambda: self.change_color("#4ade80", "#22c55e"))
        self.color_menu.add_command(label="粉色", command=lambda: self.change_color("#fb7185", "#f43f5e"))
        self.color_menu.add_command(label="紫色", command=lambda: self.change_color("#a78bfa", "#8b5cf6"))
        self.color_menu.add_command(label="黄色", command=lambda: self.change_color("#fde047", "#eab308"))

        self.menu.add_cascade(label="更换颜色", menu=self.color_menu)

        # 设置子菜单
        self.settings_menu = tk.Menu(self.menu, tearoff=0)
        self.settings_menu.add_command(label="锁定位置", command=self.toggle_lock)
        self.menu.add_cascade(label="设置", menu=self.settings_menu)

        self.menu.add_separator()
        self.menu.add_command(label="刷新状态", command=self.update_status)
        self.menu.add_command(label="退出", command=self.close_window)

        # 更新定时器 - 500ms 快速检测
        self.update_interval = 500
        self.last_update = 0

        self.update_status()

    def show_text(self, event=None):
        """显示文字 - 同时显示统计"""
        if not self.showing_text:
            self.status_label.place(x=70, y=10, anchor="nw")
            # 更新详情为统计信息
            stats_text = self.stats.get_summary()
            self.detail_label.config(text=stats_text)
            self.detail_label.place(x=70, y=35, anchor="nw")
            self.showing_text = True

    def hide_text(self, event=None):
        """隐藏文字"""
        if self.showing_text:
            self.status_label.place_forget()
            self.detail_label.place_forget()
            self.showing_text = False

    def start_drag(self, event):
        self.drag_start_x = event.x
        self.drag_start_y = event.y

    def drag_window(self, event):
        x = self.root.winfo_x() + (event.x - self.drag_start_x)
        y = self.root.winfo_y() + (event.y - self.drag_start_y)
        self.root.geometry(f"+{x}+{y}")

    def on_click(self, event):
        """点击互动 - 挥手"""
        # 检查是否锁定
        if self.is_locked:
            return
        self.avatar.wave()

    def record_stats(self, state):
        """记录状态统计"""
        current_time = time.time()
        duration = int(current_time - self.last_state_time)

        if self.last_recorded_state and duration > 0:
            self.stats.record(self.last_recorded_state, duration)

        self.last_state_time = current_time
        self.last_recorded_state = state

    def show_menu(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def close_window(self, event=None):
        self.root.quit()
        self.root.destroy()

    def update_status(self):
        """更新状态显示"""
        current_time = time.time()

        # 限制更新频率
        if current_time - self.last_update < 2:
            self.root.after(self.update_interval, self.update_status)
            return

        state, detail = self.checker.check()
        config = STATES.get(state, STATES["idle"])

        # 记录统计
        self.record_stats(state)

        # 重绘头像
        self.avatar.state = state
        self.avatar.delete("all")
        self.avatar.anim_frame = 0  # 重置动画
        self.avatar.draw()

        # 更新文本
        self.status_label.config(text=config["text"], fg=config["color"])
        self.detail_label.config(text=detail)

        self.last_update = current_time
        self.last_state = state

        self.root.after(self.update_interval, self.update_status)

    def change_color(self, body_color, shadow_color):
        """更换 Clementine 的身体颜色"""
        self.body_color = body_color
        self.shadow_color = shadow_color
        self.avatar.body_color = body_color
        self.avatar.shadow_color = shadow_color
        # 重绘头像
        self.avatar.delete("all")
        self.avatar.draw()

    def toggle_lock(self):
        """切换位置锁定状态"""
        self.is_locked = not self.is_locked
        # 使用标签名查找菜单项并更新
        self.settings_menu.entryconfigure("锁定位置", label="✓ 锁定位置" if self.is_locked else "锁定位置")

    def start_drag(self, event):
        if self.is_locked:
            return  # 锁定时不允许拖动
        self.drag_start_x = event.x
        self.drag_start_y = event.y

    def drag_window(self, event):
        if self.is_locked:
            return  # 锁定时不允许拖动
        x = self.root.winfo_x() + (event.x - self.drag_start_x)
        y = self.root.winfo_y() + (event.y - self.drag_start_y)
        self.root.geometry(f"+{x}+{y}")

    def show_menu(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def close_window(self, event=None):
        self.root.quit()
        self.root.destroy()


if __name__ == "__main__":
    pet = DesktopPet()
    pet.root.mainloop()
