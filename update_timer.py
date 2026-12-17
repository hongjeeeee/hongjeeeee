from datetime import datetime, timedelta, timezone
from pathlib import Path

# === 설정값 ===
KST = timezone(timedelta(hours=9))
# 입영 시간까지 정확히 맞추려면 (2026, 12, 21, 14, 0, 0)처럼 시/분을 수정하세요.
TARGET_DT = datetime(2026, 12, 21, 0, 0, 0, tzinfo=KST)
OUTPUT_PATH = Path("military_timer.svg")

# === 현재 시각 및 모드 계산 ===
now = datetime.now(KST)
if now < TARGET_DT:
    mode = "countdown"  # 12월 21일 전: 타이머(카운트다운)
    total_sec = int((TARGET_DT - now).total_seconds())
else:
    mode = "stopwatch"  # 12월 21일 이후: 스톱워치(카운트업)
    total_sec = int((now - TARGET_DT).total_seconds())

hours = total_sec // 3600
minutes = (total_sec % 3600) // 60
seconds = total_sec % 60

# 시간 자릿수 (최소 2자리, 100시간 이상이면 3·4·5자리로 자동 확장)
h_len = max(2, len(str(hours)))
time_str = f"{hours:0{h_len}d}{minutes:02d}{seconds:02d}"

# === 레이아웃 ===
FONT_SIZE = 56
SLOT_W = 40
SLOT_H = 72
COLON_W = 20
PAD_X = 12
BASELINE_Y = 56

slots = []
for idx in range(h_len):
    power = h_len - 1 - idx
    slots.append((time_str[idx], 10, 3600 * (10 ** power)))
slots.append(":")
slots.append((time_str[h_len], 6, 600))      # 분 십의 자리
slots.append((time_str[h_len + 1], 10, 60))  # 분 일의 자리
slots.append(":")
slots.append((time_str[h_len + 2], 6, 10))   # 초 십의 자리
slots.append((time_str[h_len + 3], 10, 1))   # 초 일의 자리

# === SVG 조립 ===
parts = []
x = PAD_X
for slot in slots:
    if slot == ":":
        parts.append(
            f'  <text x="{x + COLON_W / 2:.1f}" y="{BASELINE_Y - 3}" '
            f'text-anchor="middle" class="digit">:</text>'
        )
        x += COLON_W
        continue

    ch, base, unit = slot
    period = base * unit

    # 100시간(360,000초) 이하 자리만 애니메이션 적용 (긴 주기 브라우저 오차 방지)
    if period <= 360000:
        if mode == "countdown":
            digits = [str(d) for d in range(base - 1, -1, -1)]
            delay = (period - 1) - (total_sec % period)
        else:
            digits = [str(d) for d in range(base)]
            delay = total_sec % period

        texts = "\n".join(
            f'      <text x="{SLOT_W / 2:.1f}" y="{BASELINE_Y + i * SLOT_H}" '
            f'text-anchor="middle" class="digit">{d}</text>'
            for i, d in enumerate(digits)
        )
        parts.append(
            f'  <g transform="translate({x}, 0)" clip-path="url(#slotClip)">\n'
            f'    <g style="animation: roll{base} {period}s steps({base}, end) -{delay}s infinite;">\n'
            f'{texts}\n'
            f'    </g>\n'
            f'  </g>'
        )
    else:
        parts.append(
            f'  <text x="{x + SLOT_W / 2:.1f}" y="{BASELINE_Y}" '
            f'text-anchor="middle" class="digit">{ch}</text>'
        )
    x += SLOT_W

width = x + PAD_X
height = SLOT_H
body = "\n".join(parts)

svg = f"""<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <clipPath id="slotClip">
      <rect x="0" y="0" width="{SLOT_W}" height="{SLOT_H}" />
    </clipPath>
  </defs>
  <style>
    .digit {{
      font-family: ui-monospace, 'SFMono-Regular', 'SF Mono', Menlo, Monaco, Consolas, monospace;
      font-size: {FONT_SIZE}px;
      font-weight: 700;
      fill: #1f2328;
      user-select: none;
    }}
    @media (prefers-color-scheme: dark) {{
      .digit {{
        fill: #e6edf3;
      }}
    }}
    @keyframes roll10 {{
      from {{ transform: translateY(0px); }}
      to {{ transform: translateY(-{10 * SLOT_H}px); }}
    }}
    @keyframes roll6 {{
      from {{ transform: translateY(0px); }}
      to {{ transform: translateY(-{6 * SLOT_H}px); }}
    }}
  </style>
{body}
</svg>
"""

OUTPUT_PATH.write_text(svg.strip() + "\n", encoding="utf-8")
