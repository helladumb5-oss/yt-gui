import http.server
import socketserver
import json
import subprocess
import threading
import os
import sys
import re
import glob
import shutil
import base64
import mimetypes
import urllib.request

APP_VERSION = "1.1.4"
GITHUB_RAW_URL = "https://raw.githubusercontent.com/helladumb5-oss/yt-gui/main/yt-gui.py"
PORT = 8420
TMP_DIR = os.path.expanduser("~/Documents/.ytgui_tmp")
os.makedirs(TMP_DIR, exist_ok=True)

ICON_PNG = base64.b64decode(
"""
iVBORw0KGgoAAAANSUhEUgAAAgAAAAIACAIAAAB7GkOtAAAn0UlEQVR42u3de5xU5Z3n8ec5p+4N
aiNKo4AiogEaEsWJgDJCBDqCCELb1S/dFcQYozHxEp04Yy4mOOuuZqJRN7q6yyTGaKwGWy5LQBEU
CAgoKjQgF0FRbiIXobvu5zzzR++wBgWB86vqU92f9yv/ZF6TovpU1e/73B/dvXt3BQBoeyweAQAQ
AAAAAgAAQAAAAAgAAAABAAAgAAAABAAAgAAAABAAAAACAABAAAAACAAAAAEAACAAAAAEAACAAAAA
EAAAAAIAAEAAAAAIAAAAAQAAIAAAAAQAABAAAAACAABAAAAACAAAAAEAACAAAAAEAACAAAAAEAAA
AAIAAEAAAAAIAAAAAQAAIAAAAAQAAIAAAAAQAAAAAgAAQAAAAAgAAAABAAAgAAAABAAAEAAAAAIA
AEAAAAAIAAAAAQAAIAAAAAQAAIAAAAAQAAAAAgAAQAAAAAgAAAABAAAgAAAABAAAgAAAABAAAAAC
AABAAAAACAAAAAEAACAAAAAEAACAAAAAAgAAQAAAAAgAAAABAAAgAAAABAAAgAAAABAAAAACAABA
AAAACAAAAAEAACAAAAAEAACAAAAAEAAAAAIAAEAAAAAIAAAAAQAAIAAAAAQAAIAAAAACAABAAAAA
CAAAAAEAACAAAAAEAACAAAAAEAAAAAIAAEAAAAAIAAAAAQAAIAAAAAQAAIAAAAAQAAAAAgAAQAAA
AAgAAAABAAAgAAAABAAAgAAAABAAAEAAAAAIAAAAAQAAIAAAAAQAAIAAAAAQAAAAAgAAQAAAAAgA
AAABAAAgAAAABAAAgAAAABAAAAACAABAAAAACAAAAAEAACAAAAAEAACAAAAAEAAAQAAAAAgAAAAB
AAAgAAAABAAAgAAAABAAAAACAABAAAAACAAAAAEAACAAAAAEAACAAAAAEAAAAAIAAEAAAAAIAAAA
AQAAIAAAAAQAAIAAAAAQAAAAAgAACAAAAAEAACAAAAAEAACAAAAAEAAAAAIAAEAAAAAIAAAAAQAA
IAAAAAQAAIAAAAAQAAAAAgAAQAAAAKQEeAQA0LKG5PNTUimPL+Iq1a9du6TW9AAAoGT0dV3vL7LZ
so6r+hMAANDyKh3H+4s02Pbx/k8IAABo6R6ASABYx13PCQAAaEkdjakwxvvrrKIHAAClRWT8x1Vq
LT0AACgt/VpoBpgAAIDW0ANYffzjPwQAALSGADiBGWACAABaktQMMD0AACgxfVtuBpgAAIAWDQCJ
GeAPTmgGmAAAgJbUUnuACQAAaOkeQMvNABMAANBiTjOmUwvtASYAAKAlSe0BXkcPAABKS8vOACul
dPfu3b2/g9GjR1dVVSUSicWLF7sSfxIAoNBkbgQLh8MjR44cOXLkjh07pk2bNnXq1K1bt/JwAcDP
hIeAOnfufNttty1YsOD5558fO3ZsJBLhEQOAP9nl5eXeX6V3797Dhw8/9F+11l26dKmqqrr++uu7
dOmyZ8+eXbt28awBoDX3AA7Tvn37a6+9tr6+fu7cuTfeeGOHDh144gDQJgLgkJ49e953331vvvnm
k08+OXToUPtEV60CAKQEivqPBQJVVVVVVVW7du2qr69PJBIffvghnwEAtOYewGE6der0gx/8YP78
+S+++GJ1dXUsFuOTAIAiK8gk8LE788wzhw8fPmHChLPOOmvv3r07duzgIwGA1twDOExZWVlNTc3U
qVNfffXV73//+x07duSDAYA2EQCH9OjR49577126dOnTTz89fPhw5ooBoHACPnxPtm0PGzZs2LBh
n332WX19fV1d3aZNm/ioAKA19wAO07Fjx5tuuumVV16ZOnVqPB4vKyvjAwMAsdZ2y04CH6POnTsP
GzZs4sSJ3bt3//zzz7dt28YnBwCtuQdwmFgsNn78+L/85S/z58+/5ZZbOnXqxOcHACdM5jjo6urq
hx56qMhv3XGcRYsWJRKJefPm5fN5PksUX4Ux33Scbq7bxXW7GtPZdWNKxYyJKhUxJq9URuvPtd6t
9XatN1nWetteadufnujp7YCsQOm+ddu2hwwZMmTIkH379jXvK96wYQOfKArtVGOq8vkB+fyFrnvG
UW+/CCkVMqa9MV2UuuAL//cPLWt+IPBqILDctk/gPsBBjvNcMunlT1hvWVd4nlH7SzL5bc8XWt0X
ibwQDBbhU3s0nb4ql/P4IitsOy6xa1Xk0U0JhR4Ih9tuABxSXl4+adKkSZMmrVq1qq6ubsaMGQcP
HqROQVbMmLH5/Khc7tuO43F58tmuOymbnZTNfmJZiWDwuWBw//H0Cao8F7K3PC+w1kr1lrj6abVV
pFHoPhKXL66RWJgu9ejWSDy6VnUlZL9+/SZPnrxs2bLf/va3AwcO1HS0IeE0Y+7JZJY0NT2QTg/0
XP2/qIvr3pXJLG5quieTKTvmy8H/0XMte9tzIevmuu0832aeV2p9Ufb6xIzp7puaK/LolFINEo9O
JgC2bt26e/dun/xcI5HI2LFj//znPy9YsOBHP/pR586dKWE44cLxz5nMosbGW7LZkyR+tEf6V27J
Zuc3NV15DFNZZ7ruWZ5r2UrPtaOPRD1db1m5onyO33BdkUon0gOolHh0aaU2+6cHsHz58kGDBt1y
yy2vv/66f+4E7tat25133rlo0aI//vGPo0aNCoVCVDQcu1H5/Lymppuy2eJ8b04z5rFU6rfpdOyo
STPIc/P/M623eq4dlRIjKg3F2uov8m4zSm2UqLkig1HrbNuReDJicwCO48ydO3fu3LkVFRU1NTXX
XHPNmWee6YefsWVZgwcPHjx48P79+6dPn15XV7d27VqqG46inTEPp9NVLbG0bGwud57j3BSL7TjC
AOYAH4z/KKFR7OIFgEh/Rajm9vHNYJQqxBzAzp07H3vsscsuu2zixIlz5szxzwLNU045ZcKECbNm
zZo5c+b1119/8sknU+nwZee77oxksqrlvre9Xbcumex6hDLhffXISomyK9KMbSitGWChd+uf6Wgl
tQ/gKE499dTx48fH4/FC/0PHK5vNzp07t66ubsmSJf4ZtkLLGprPP5FORws23H/stlnWuFhs99/3
AyqMWdLY6PGVr4nFPHYCRN6Go1Rl+/aZwj/JoFJrDh70Ptbxs0jkec8rVkUenVLqqljMR5PAR7Fn
z56nn3768ssvr62tffnll9PptE9+6qFQaPTo0c8+++zChQvvuOOOLl26UP7auKp8/qlUyg/VXyl1
pus+nUodtsz7Hzz3S/ISAy8ibdiNlpUpypM833FERrpFegAisxE5udVTxVsGunz58rvuumvAgAH3
33//unXr/POzP+OMM3784x+/8cYbzz333FVXXRX2vLcCpWh0Pv9EKhX001v6puP8NPN3RfIfPJeP
tbbtvez2aXsTAI5S7/tm6GyD3OqpYu8DOHDgwLPPPjtq1KixY8e+8MILTU1NPvmxaa0HDRr06KOP
Llu2bPLkyX379qUmth0DHOffUikf3j4xIZsd+IWScZHn8vGeb9axlNYEwCah/orMDLBcdrbYRrBV
q1bdd999F1988b333vvOO+/45yd30kknXXfdddOnT589e/YNN9wgcloq/Ows1/19KuXPPfFaqZ+n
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
KrU4EFht2+9b1mbLOqB1o1IprYNKhY051ZjOxpzjupWOM8Bxusk1+Q/ZblkjY7EDjP6DAACO5H+k
09fkWtswiaPUdbHYcu5+gTTmANCqPBYKpVvdH/WLSITqj0Kwy8vLeQpoNQ5qndF6sPRC/hb0eCj0
DCt/QA8AOBZTQqGVraW9/Odg8JFwmM8UBABwTFylbo1Gd5b+fOkTodDPIxE+UBAAwHH4VOvvxWIH
SzYDXKV+EYn8lrY/CADgBKy1rGtjsX0lmAE7tL42FnuOA39AAAAnbI1l1cRim0vq4pTZgcAVZWWs
+QEBAHj1gWVdFYvNLIXrc7dY1s3R6G3RKLu9UDQsA0Url9N6TjD4vm1f4LoniZ7NIGWf1g+Hw/dE
o5u45RHFxU5gtBVRYyblcpOy2XLfxMBGy/pDKFQfDKb5eEAAAEWIgZpc7tpcrmcBTuw5Rge1fi0Q
mBYM/o2xfhAAQPFVOs7V+fzl+Xy3YiXBDq0XBwJzAoHFgQCnOoMAAFreWa472HEudJxKxznHdQWH
4Q9ovdmy1ljWCtteEQjsYHYXBADgWzFjerhuN2O6um4X1z3VmHJjyo05yZiIUkGlgsYElHKVymqd
VSqnVFbrpFJ7td7T/B/L2qn1FsvabFmfUfFBAAAAfIhlZwBAAAAACAAAAAEAACAAAAAEAACAAAAA
EAAAAAIAAEAAAAAIAAAAAQAAIAAAAAQAAIAAAAAQAAAAAgAAQAAAAAgAAAABAAAgAAAABAAAgAAA
ABAAAEAAAAAIAAAAAQAAIAAAAAQAAIAAAAAQAAAAAgAAQAAAAAgAAAABAAAgAAAABAAAgAAAABAA
AAACAABAAAAACAAAAAEAACAAAAAEAACAAAAAEAAAQADwCACAAAAAEAAAAAIAAEAAAAAIAAAAAQAA
IAAAAAQAAIAAAAAQAAAAAgAAQAAAAAgAAAABAAAgAAAABAAAgAAAABAAAAACAABAAAAACAAAAAEA
ACAAAIAAAAAQAAAAAgAAQAAAAAgAAAABAAAgAAAABAAAgAAAABAAAAACAABAAAAACAAAAAEAACAA
AAAEAACAAAAAEAAAAAIAAEAAAAAIAAAAAQAAIAAAgAAAABAAAAACAABAAAAACAAAAAEAACAAAAAE
AACAAAAAEAAAAAIAAEAAAAAIAAAAAQAAIAAAAAQAAIAAAAAQAAAAAgAAQAAAAAgAAAABAAAgAAAA
BAAAEAAAAAIAAEAAAAAIAAAAAQAAIAAAAAQAAIAAAAAQAAAAAgAAQAAAAAgAAAABAAAgAAAABAAA
gAAAABAAAAACAABAAAAACAAAAAEAACAAAAAEAAAQAAAAAgAAQAAAAAgAAAABAAAgAAAABAAAgAAA
ABAAAAACAABAAAAACAAAAAEAACAAAAAEAACAAAAAEAAAAAIAAEAAAAAIAAAAAQAAIAAAAAQAAIAA
AAACAABAAAAACAAAAAEAACAAAAAEAACgRP0HtWQ+Gp7TReIAAAAASUVORK5CYII=
"""
)


def get_ytdlp_version():
    try:
        res = subprocess.run(
            ["yt-dlp", "--version"], capture_output=True, text=True, timeout=5
        )
        return res.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


YTDLP_VERSION = get_ytdlp_version()

state = {
    "status": "idle",
    "progress": 0,
    "log": "",
    "file": "",
    "filename": "",
    "ytdlp_version": YTDLP_VERSION,
    "ytdlp_update_log": "",
    "ytdlp_update_ok": False,
    "updating_ytdlp": False,
    "gui_update_log": "",
    "gui_update_ok": False,
    "updating_gui": False,
}

active_proc = None
proc_lock = threading.Lock()
cancel_requested = False

HTML_UI = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
<title>yt-gui</title>
<style>
  :root {{
    --bg: #F2F2F7;
    --card: #FFFFFF;
    --text: #0A0A0C;
    --secondary: #6E6E73;
    --tertiary: #AEAEB2;
    --accent: #007AFF;
    --accent-pressed: #0066D6;
    --danger: #FF3B30;
    --success: #34C759;
    --border: rgba(60, 60, 67, 0.10);
    --card-shadow: 0 1px 2px rgba(0, 0, 0, 0.04), 0 0 0 0.5px rgba(0, 0, 0, 0.06);
    --segment-bg: rgba(118, 118, 128, 0.12);
    --segment-active: #FFFFFF;
    --segment-shadow: 0 1px 3px rgba(0, 0, 0, 0.08), 0 0 0 0.5px rgba(0, 0, 0, 0.04);
    --switch-off: #E9E9EA;
    --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
    --ease-sheet: cubic-bezier(0.32, 0.72, 0, 1);
  }}
  :root[data-theme="dark"] {{
    --bg: #000000;
    --card: #1C1C1E;
    --text: #F5F5F7;
    --secondary: #8E8E93;
    --tertiary: #636366;
    --accent: #0A84FF;
    --accent-pressed: #2B95FF;
    --danger: #FF453A;
    --success: #30D158;
    --border: rgba(255, 255, 255, 0.08);
    --card-shadow: 0 1px 2px rgba(0, 0, 0, 0.35), 0 0 0 0.5px rgba(255, 255, 255, 0.07);
    --segment-bg: rgba(118, 118, 128, 0.24);
    --segment-active: #3A3A3C;
    --segment-shadow: 0 1px 4px rgba(0, 0, 0, 0.32), 0 0 0 0.5px rgba(255, 255, 255, 0.06);
    --switch-off: #39393D;
  }}
  @media (prefers-color-scheme: dark) {{
    :root:not([data-theme="light"]) {{
      --bg: #000000;
      --card: #1C1C1E;
      --text: #F5F5F7;
      --secondary: #8E8E93;
      --tertiary: #636366;
      --accent: #0A84FF;
      --accent-pressed: #2B95FF;
      --danger: #FF453A;
      --success: #30D158;
      --border: rgba(255, 255, 255, 0.08);
      --card-shadow: 0 1px 2px rgba(0, 0, 0, 0.35), 0 0 0 0.5px rgba(255, 255, 255, 0.07);
      --segment-bg: rgba(118, 118, 128, 0.24);
      --segment-active: #3A3A3C;
      --segment-shadow: 0 1px 4px rgba(0, 0, 0, 0.32), 0 0 0 0.5px rgba(255, 255, 255, 0.06);
      --switch-off: #39393D;
    }}
  }}
  * {{
    box-sizing: border-box;
    -webkit-tap-highlight-color: transparent;
  }}
  html, body {{
    min-height: 100dvh;
    margin: 0;
  }}
  body {{
    padding: env(safe-area-inset-top, 16px) 16px calc(env(safe-area-inset-bottom, 20px) + 12px);
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", sans-serif;
    background: var(--bg);
    color: var(--text);
    display: flex;
    flex-direction: column;
    align-items: center;
    -webkit-font-smoothing: antialiased;
    transition: background-color 220ms var(--ease-out), color 220ms var(--ease-out);
  }}
  .container {{
    width: 100%;
    max-width: 440px;
  }}
  .header-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin: 14px 2px 18px;
  }}
  h1 {{
    font-size: 32px;
    font-weight: 700;
    letter-spacing: -0.03em;
    line-height: 1.1;
    margin: 0;
  }}
  .icon-btn {{
    background: var(--card);
    border: none;
    color: var(--text);
    width: 38px;
    height: 38px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    box-shadow: var(--card-shadow);
    transition: transform 140ms var(--ease-out), opacity 140ms var(--ease-out), background-color 220ms var(--ease-out);
  }}
  .icon-btn:active {{
    transform: scale(0.92);
    opacity: 0.78;
  }}
  .icon-btn svg {{
    width: 19px;
    height: 19px;
    stroke: currentColor;
    stroke-width: 2;
    stroke-linecap: round;
    stroke-linejoin: round;
    fill: none;
  }}
  .card {{
    background: var(--card);
    border-radius: 16px;
    overflow: hidden;
    margin-bottom: 16px;
    box-shadow: var(--card-shadow);
    transition: background-color 220ms var(--ease-out);
  }}
  .input-row {{
    display: flex;
    align-items: center;
    padding: 13px 12px 13px 16px;
    border-bottom: 0.5px solid var(--border);
    gap: 8px;
  }}
  input[type="url"] {{
    flex: 1;
    min-width: 0;
    border: none;
    background: transparent;
    color: var(--text);
    font-size: 16px;
    line-height: 1.3;
    outline: none;
    padding: 2px 0;
  }}
  input[type="url"]::placeholder {{
    color: var(--tertiary);
  }}
  .clear-btn {{
    background: var(--segment-bg);
    color: var(--secondary);
    border: none;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    flex-shrink: 0;
    padding: 0;
    opacity: 0;
    transform: scale(0.9);
    pointer-events: none;
    transition: opacity 160ms var(--ease-out), transform 160ms var(--ease-out);
  }}
  .clear-btn.visible {{
    opacity: 1;
    transform: scale(1);
    pointer-events: auto;
  }}
  .clear-btn:active {{
    transform: scale(0.88);
  }}
  .clear-btn svg {{
    width: 11px;
    height: 11px;
    stroke: currentColor;
    stroke-width: 2.6;
    stroke-linecap: round;
  }}
  /* Segmented control with GPU-composited sliding pill */
  .segmented {{
    position: relative;
    display: grid;
    grid-template-columns: 1fr 1fr;
    background: var(--segment-bg);
    border-radius: 10px;
    padding: 3px;
    margin: 12px 16px;
  }}
  .segment-pill {{
    position: absolute;
    top: 3px;
    bottom: 3px;
    left: 3px;
    width: calc(50% - 3px);
    background: var(--segment-active);
    border-radius: 7.5px;
    box-shadow: var(--segment-shadow);
    transform: translate3d(0%, 0, 0);
    transition: transform 240ms var(--ease-sheet), background-color 220ms var(--ease-out);
    will-change: transform;
    z-index: 0;
    pointer-events: none;
  }}
  .segmented[data-mode="audio"] .segment-pill {{
    transform: translate3d(100%, 0, 0);
  }}
  .segmented button {{
    position: relative;
    z-index: 1;
    border: none;
    background: transparent;
    color: var(--secondary);
    font-size: 14px;
    font-weight: 500;
    padding: 7px 0;
    border-radius: 7.5px;
    cursor: pointer;
    transition: color 180ms var(--ease-out), transform 120ms var(--ease-out);
  }}
  .segmented button.active {{
    color: var(--text);
    font-weight: 600;
  }}
  .segmented button:active {{
    transform: scale(0.97);
  }}
  .row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 13px 16px;
    border-top: 0.5px solid var(--border);
    font-size: 16px;
  }}
  .row.no-border {{ border-top: none; }}
  .mode-row {{
    transition: opacity 180ms var(--ease-out), transform 180ms var(--ease-out);
  }}
  .mode-row.hidden {{
    display: none;
  }}
  .mode-row.entering {{
    opacity: 0;
    transform: translateY(4px);
  }}
  .update-row {{
    display: flex;
    flex-direction: column;
    padding: 2px 16px;
    border-top: 0.5px solid var(--border);
  }}
  .update-row.no-border {{ border-top: none; }}
  select {{
    background: transparent;
    border: none;
    color: var(--secondary);
    font-size: 16px;
    font-weight: 500;
    direction: rtl;
    outline: none;
    cursor: pointer;
  }}
  .primary-btn, .secondary-btn, .danger-btn {{
    width: 100%;
    border: none;
    border-radius: 14px;
    padding: 15px;
    font-size: 16px;
    font-weight: 600;
    letter-spacing: -0.01em;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    transition: transform 140ms var(--ease-out), opacity 140ms var(--ease-out), background-color 140ms var(--ease-out);
  }}
  .primary-btn {{
    background: var(--accent);
    color: #FFF;
    box-shadow: 0 2px 8px rgba(0, 122, 255, 0.24);
  }}
  .primary-btn:active {{
    transform: scale(0.97);
    background: var(--accent-pressed);
  }}
  .secondary-btn {{
    background: var(--segment-bg);
    color: var(--text);
    margin-top: 12px;
    padding: 12px;
    font-size: 15px;
  }}
  .secondary-btn:active, .danger-btn:active {{
    transform: scale(0.97);
  }}
  .danger-btn {{
    background: rgba(255, 59, 48, 0.12);
    color: var(--danger);
    margin-top: 12px;
    padding: 12px;
    font-size: 15px;
  }}
  .link-btn {{
    width: 100%;
    background: transparent;
    border: none;
    color: var(--accent);
    font-size: 16px;
    font-weight: 500;
    text-align: left;
    padding: 12px 0;
    cursor: pointer;
    transition: opacity 120ms var(--ease-out), transform 120ms var(--ease-out);
  }}
  .link-btn:active {{
    opacity: 0.65;
    transform: scale(0.985);
  }}
  .primary-btn svg, .secondary-btn svg {{
    width: 18px;
    height: 18px;
    stroke: currentColor;
    stroke-width: 2.3;
    stroke-linecap: round;
    stroke-linejoin: round;
    fill: none;
  }}
  button:disabled {{
    opacity: 0.45;
    pointer-events: none;
  }}
  @media (hover: hover) and (pointer: fine) {{
    .primary-btn:hover {{ filter: brightness(1.06); }}
    .icon-btn:hover {{ opacity: 0.85; }}
    .secondary-btn:hover {{ opacity: 0.9; }}
    .link-btn:hover {{ opacity: 0.78; }}
  }}
  .status-card {{
    padding: 16px;
    margin-top: 16px;
    display: none;
    opacity: 0;
    transform: translateY(6px) scale(0.98);
    transition: opacity 220ms var(--ease-out), transform 220ms var(--ease-out);
  }}
  .status-card.visible {{
    opacity: 1;
    transform: translateY(0) scale(1);
  }}
  .status-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 14px;
    font-weight: 600;
    margin-bottom: 10px;
  }}
  #status-pct {{
    font-variant-numeric: tabular-nums;
    color: var(--secondary);
  }}
  .progress-track {{
    width: 100%;
    height: 5px;
    background: var(--segment-bg);
    border-radius: 99px;
    overflow: hidden;
  }}
  .progress-fill {{
    height: 100%;
    width: 100%;
    background: var(--accent);
    transform-origin: left center;
    transform: scaleX(0);
    transition: transform 240ms var(--ease-out), background-color 200ms var(--ease-out);
  }}
  .progress-fill.done {{
    background: var(--success);
  }}
  .log {{
    margin-top: 10px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12px;
    color: var(--secondary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .switch {{
    position: relative;
    display: inline-block;
    width: 50px;
    height: 30px;
    flex-shrink: 0;
  }}
  .switch input {{ opacity: 0; width: 0; height: 0; }}
  .slider {{
    position: absolute;
    cursor: pointer;
    inset: 0;
    background-color: var(--switch-off);
    transition: background-color 200ms var(--ease-out);
    border-radius: 99px;
  }}
  .slider:before {{
    position: absolute;
    content: "";
    height: 24px;
    width: 24px;
    left: 3px;
    bottom: 3px;
    background-color: white;
    transition: transform 220ms var(--ease-sheet);
    border-radius: 50%;
    box-shadow: 0 2px 4px rgba(0,0,0,0.18);
  }}
  input:checked + .slider {{ background-color: var(--success); }}
  input:checked + .slider:before {{ transform: translateX(20px); }}
  /* iOS Sheet modal with swipe-to-dismiss handle */
  .modal-backdrop {{
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.42);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    display: flex;
    align-items: flex-end;
    justify-content: center;
    z-index: 50;
    opacity: 0;
    pointer-events: none;
    transition: opacity 220ms var(--ease-out);
  }}
  .modal-backdrop.open {{
    opacity: 1;
    pointer-events: auto;
  }}
  .modal-backdrop.dragging {{
    transition: none;
  }}
  .modal-sheet {{
    width: 100%;
    max-width: 440px;
    background: var(--bg);
    border-radius: 22px 22px 0 0;
    padding: 0 16px calc(env(safe-area-inset-bottom, 20px) + 12px);
    max-height: 86dvh;
    overflow-y: auto;
    box-shadow: 0 -8px 32px rgba(0, 0, 0, 0.18);
    transform: translateY(100%);
    transition: transform 280ms var(--ease-sheet), background-color 220ms var(--ease-out);
    will-change: transform;
  }}
  .modal-backdrop.open .modal-sheet {{
    transform: translateY(0);
  }}
  .modal-sheet.dragging {{
    transition: none;
  }}
  .sheet-drag-zone {{
    padding: 10px 4px 14px;
    touch-action: none;
    user-select: none;
    -webkit-user-select: none;
    cursor: grab;
  }}
  .sheet-drag-zone:active {{
    cursor: grabbing;
  }}
  .sheet-grabber {{
    width: 36px;
    height: 4px;
    border-radius: 99px;
    background: var(--tertiary);
    opacity: 0.48;
    margin: 0 auto 12px;
  }}
  .modal-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .modal-header h2 {{
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.02em;
    margin: 0;
  }}
  .done-btn {{
    background: none;
    border: none;
    color: var(--accent);
    font-size: 17px;
    font-weight: 600;
    cursor: pointer;
    padding: 4px 6px;
    transition: opacity 120ms var(--ease-out), transform 120ms var(--ease-out);
  }}
  .done-btn:active {{
    opacity: 0.6;
    transform: scale(0.95);
  }}
  .update-box {{
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12px;
    color: var(--secondary);
    padding: 0 0 12px;
    white-space: pre-wrap;
    word-break: break-word;
    display: none;
    max-height: 110px;
    overflow-y: auto;
    align-items: center;
    gap: 6px;
  }}
  .update-box.ok {{
    display: flex;
    color: var(--success);
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", sans-serif;
    font-size: 13px;
    font-weight: 500;
  }}
  .update-box svg {{
    width: 16px;
    height: 16px;
    stroke: var(--success);
    stroke-width: 2.8;
    stroke-linecap: round;
    stroke-linejoin: round;
    fill: none;
    flex-shrink: 0;
  }}
  .accordion {{
    display: grid;
    grid-template-rows: 0fr;
    transition: grid-template-rows 240ms var(--ease-sheet);
  }}
  .accordion.open {{
    grid-template-rows: 1fr;
  }}
  .accordion-inner {{
    overflow: hidden;
    opacity: 0;
    transition: opacity 180ms var(--ease-out);
  }}
  .accordion.open .accordion-inner {{
    opacity: 1;
  }}
  .shortcut-guide {{
    padding: 0 0 14px;
    font-size: 13px;
    color: var(--secondary);
    line-height: 1.45;
  }}
  .shortcut-header {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
  }}
  .shortcut-icon {{
    width: 48px;
    height: 48px;
    border-radius: 12px;
    display: block;
    box-shadow: 0 2px 8px rgba(0,0,0,0.18), 0 0 0 0.5px rgba(255,255,255,0.08);
    flex-shrink: 0;
    -webkit-touch-callout: default;
    -webkit-user-select: none;
    user-select: none;
  }}
  .shortcut-guide ol {{
    margin: 6px 0 12px;
    padding-left: 18px;
  }}
  .shortcut-actions {{
    display: flex;
    gap: 8px;
  }}
  .shortcut-actions button {{
    flex: 1;
    border: none;
    border-radius: 10px;
    padding: 10px;
    font-size: 13px;
    font-weight: 600;
    text-align: center;
    cursor: pointer;
    transition: transform 140ms var(--ease-out), opacity 140ms var(--ease-out);
  }}
  .shortcut-actions button:active {{
    transform: scale(0.96);
  }}
  .shortcut-actions .copy-cmd-btn {{
    background: var(--segment-bg);
    color: var(--text);
  }}
  .shortcut-actions .open-sc-btn {{
    background: var(--accent);
    color: #FFF;
  }}
  .version-footer {{
    text-align: center;
    font-size: 12px;
    color: var(--tertiary);
    margin-top: 4px;
    padding-bottom: 4px;
    font-variant-numeric: tabular-nums;
  }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{
      transition-duration: 120ms !important;
      animation-duration: 120ms !important;
    }}
  }}
</style>
</head>
<body>
<div class="container">
  <div class="header-row">
    <h1>yt-dlp</h1>
    <button class="icon-btn" onclick="openSettings()" aria-label="Settings">
      <svg viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="3"></circle>
        <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
      </svg>
    </button>
  </div>

  <div class="card">
    <div class="input-row">
      <input type="url" id="url" placeholder="Paste video URL..." autocomplete="off" oninput="toggleClear()">
      <button class="clear-btn" id="clear-btn" onclick="clearUrl()" aria-label="Clear URL">
        <svg viewBox="0 0 24 24">
          <line x1="18" y1="6" x2="6" y2="18"></line>
          <line x1="6" y1="6" x2="18" y2="18"></line>
        </svg>
      </button>
    </div>
    <div class="segmented" id="segmented" data-mode="video">
      <div class="segment-pill"></div>
      <button id="mode-video" class="active" onclick="setMode('video')">Video</button>
      <button id="mode-audio" onclick="setMode('audio')">Audio</button>
    </div>
    <div class="row mode-row" id="quality-row">
      <span>Quality</span>
      <select id="quality" onchange="savePrefs()">
        <option value="best">Best (MP4)</option>
        <option value="1080">1080p</option>
        <option value="720">720p</option>
      </select>
    </div>
    <div class="row mode-row hidden" id="audio-fmt-row">
      <span>Audio Format</span>
      <select id="audio-fmt" onchange="savePrefs()">
        <option value="aac">AAC</option>
        <option value="m4a">M4A</option>
      </select>
    </div>
  </div>

  <button class="primary-btn" id="dl-btn" onclick="startDownload()">
    <svg viewBox="0 0 24 24">
      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
      <polyline points="7 10 12 15 17 10"></polyline>
      <line x1="12" y1="15" x2="12" y2="3"></line>
    </svg>
    <span>Download</span>
  </button>

  <div class="card status-card" id="status-card">
    <div class="status-header">
      <span id="status-text">Downloading...</span>
      <span id="status-pct">0%</span>
    </div>
    <div class="progress-track">
      <div class="progress-fill" id="progress-fill"></div>
    </div>
    <div class="log" id="status-log">Starting yt-dlp...</div>
    <button class="danger-btn" id="cancel-btn" onclick="cancelDownload()" style="display: none;">Cancel Download</button>
    <button class="secondary-btn" id="share-btn" onclick="triggerShare()" style="display: none;">
      <svg viewBox="0 0 24 24">
        <path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"></path>
        <polyline points="16 6 12 2 8 6"></polyline>
        <line x1="12" y1="2" x2="12" y2="15"></line>
      </svg>
      <span>Share</span>
    </button>
  </div>
</div>

<!-- Settings Sheet -->
<div class="modal-backdrop" id="settings-modal" onclick="backdropClose(event)">
  <div class="modal-sheet" id="settings-sheet">
    <div class="sheet-drag-zone" id="sheet-drag-zone">
      <div class="sheet-grabber"></div>
      <div class="modal-header">
        <h2>Settings</h2>
        <button class="done-btn" onclick="closeSettings()">Done</button>
      </div>
    </div>
    <div class="card">
      <div class="row no-border">
        <span>Dark Mode</span>
        <label class="switch">
          <input type="checkbox" id="opt-dark" onchange="toggleDarkMode()">
          <span class="slider"></span>
        </label>
      </div>
      <div class="row">
        <span>Embed Metadata</span>
        <label class="switch">
          <input type="checkbox" id="opt-metadata" onchange="savePrefs()">
          <span class="slider"></span>
        </label>
      </div>
      <div class="row">
        <span>Trim Titles</span>
        <label class="switch">
          <input type="checkbox" id="opt-trim" onchange="savePrefs()">
          <span class="slider"></span>
        </label>
      </div>
    </div>
    <div class="card">
      <div class="update-row no-border">
        <button class="link-btn" onclick="toggleShortcutGuide()">Add Shortcut to Home Screen</button>
        <div class="accordion" id="shortcut-accordion">
          <div class="accordion-inner">
            <div class="shortcut-guide">
              <div class="shortcut-header">
                <img src="/icon.png" alt="yt-gui icon" class="shortcut-icon">
                <div>
                  <strong style="color: var(--text);">Create Home Screen Shortcut</strong><br>
                  <span style="font-size: 12px; color: var(--secondary);">Long-press icon to save · iOS Shortcuts</span>
                </div>
              </div>
              <ol>
                <li>Open <strong>Shortcuts</strong> and tap <strong>+</strong>.</li>
                <li>Add <strong>a-Shell/a-Shell mini → Execute Command</strong>.</li>
                <li>Paste <code>yt-gui</code> as the command.</li>
                <li>Tap the shortcut title → <strong>Add to Home Screen</strong>.</li>
              </ol>
              <div class="shortcut-actions">
                <button class="copy-cmd-btn" id="copy-cmd-btn" onclick="copyShortcutCmd()">Copy Command</button>
                <button class="open-sc-btn" onclick="openShortcutsApp()">Open Shortcuts</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="card">
      <div class="update-row no-border">
        <button class="link-btn" id="update-ytdlp-btn" onclick="checkYtdlpUpdates()">Check for yt-dlp Updates</button>
        <div class="update-box" id="update-ytdlp-box"></div>
      </div>
      <div class="update-row">
        <button class="link-btn" id="update-gui-btn" onclick="checkGuiUpdates()">Check for yt-gui Updates</button>
        <div class="update-box" id="update-gui-box"></div>
      </div>
    </div>
    <div class="version-footer" id="version-footer">yt-gui v{APP_VERSION} · yt-dlp {YTDLP_VERSION}</div>
  </div>
</div>

<script>
  let mode = 'video';
  let pollTimer = null;
  let ytdlpUpdateTimer = null;
  let guiUpdateTimer = null;
  let lastFilename = '';
  const APP_VERSION = '{APP_VERSION}';

  function applyTheme(theme) {{
    if (theme === 'dark' || theme === 'light') {{
      document.documentElement.setAttribute('data-theme', theme);
      document.getElementById('opt-dark').checked = theme === 'dark';
    }} else {{
      document.documentElement.removeAttribute('data-theme');
      const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
      document.getElementById('opt-dark').checked = prefersDark;
    }}
  }}

  function toggleDarkMode() {{
    const isDark = document.getElementById('opt-dark').checked;
    const theme = isDark ? 'dark' : 'light';
    localStorage.setItem('ytgui_theme', theme);
    applyTheme(theme);
  }}

  function loadPrefs() {{
    const savedTheme = localStorage.getItem('ytgui_theme');
    applyTheme(savedTheme);
    mode = localStorage.getItem('ytgui_mode') || 'video';
    document.getElementById('quality').value = localStorage.getItem('ytgui_quality') || 'best';
    document.getElementById('audio-fmt').value = localStorage.getItem('ytgui_audio_fmt') || 'aac';
    document.getElementById('opt-metadata').checked = localStorage.getItem('ytgui_meta') === 'true';
    document.getElementById('opt-trim').checked = localStorage.getItem('ytgui_trim') === 'true';
    applyModeUI(false);
  }}

  function savePrefs() {{
    localStorage.setItem('ytgui_mode', mode);
    localStorage.setItem('ytgui_quality', document.getElementById('quality').value);
    localStorage.setItem('ytgui_audio_fmt', document.getElementById('audio-fmt').value);
    localStorage.setItem('ytgui_meta', document.getElementById('opt-metadata').checked);
    localStorage.setItem('ytgui_trim', document.getElementById('opt-trim').checked);
  }}

  function applyModeUI(animate = true) {{
    document.getElementById('segmented').setAttribute('data-mode', mode);
    document.getElementById('mode-video').classList.toggle('active', mode === 'video');
    document.getElementById('mode-audio').classList.toggle('active', mode === 'audio');
    const qRow = document.getElementById('quality-row');
    const aRow = document.getElementById('audio-fmt-row');
    const showRow = mode === 'video' ? qRow : aRow;
    const hideRow = mode === 'video' ? aRow : qRow;

    hideRow.classList.add('hidden');
    if (animate) {{
      showRow.classList.add('entering');
      showRow.classList.remove('hidden');
      requestAnimationFrame(() => {{
        requestAnimationFrame(() => showRow.classList.remove('entering'));
      }});
    }} else {{
      showRow.classList.remove('hidden', 'entering');
    }}
  }}

  function setMode(m) {{
    if (m === mode) return;
    mode = m;
    applyModeUI(true);
    savePrefs();
  }}

  function toggleClear() {{
    const val = document.getElementById('url').value;
    document.getElementById('clear-btn').classList.toggle('visible', val.length > 0);
  }}

  function clearUrl() {{
    const inp = document.getElementById('url');
    inp.value = '';
    toggleClear();
    inp.focus();
  }}

  // Check clipboard at most once per page load (never on focus/app switch)
  async function autoFillClipboardOnce() {{
    if (sessionStorage.getItem('ytgui_clip_checked') === '1') return;
    sessionStorage.setItem('ytgui_clip_checked', '1');
    const inp = document.getElementById('url');
    if (inp.value.trim().length > 0) return;
    try {{
      const res = await fetch('/clipboard');
      const data = await res.json();
      if (data.url && /^https?:\/\//i.test(data.url.trim())) {{
        inp.value = data.url.trim();
        toggleClear();
      }}
    }} catch (e) {{}}
  }}

  function openSettings() {{
    const backdrop = document.getElementById('settings-modal');
    const sheet = document.getElementById('settings-sheet');
    sheet.style.transform = '';
    backdrop.style.opacity = '';
    backdrop.classList.add('open');
  }}

  function closeSettings() {{
    const backdrop = document.getElementById('settings-modal');
    const sheet = document.getElementById('settings-sheet');
    sheet.classList.remove('dragging');
    backdrop.classList.remove('dragging');
    sheet.style.transform = '';
    backdrop.style.opacity = '';
    backdrop.classList.remove('open');
  }}

  function backdropClose(e) {{
    if (e.target.id === 'settings-modal') closeSettings();
  }}

  // Swipe-to-dismiss gesture from top handle/header of Settings sheet
  (function initSheetSwipe() {{
    const dragZone = document.getElementById('sheet-drag-zone');
    const backdrop = document.getElementById('settings-modal');
    const sheet = document.getElementById('settings-sheet');
    let startY = 0;
    let currentY = 0;
    let startTime = 0;
    let isDragging = false;

    dragZone.addEventListener('touchstart', (e) => {{
      if (e.target.closest('.done-btn')) return;
      startY = e.touches[0].clientY;
      currentY = startY;
      startTime = Date.now();
      isDragging = true;
      sheet.classList.add('dragging');
      backdrop.classList.add('dragging');
    }}, {{ passive: true }});

    dragZone.addEventListener('touchmove', (e) => {{
      if (!isDragging) return;
      currentY = e.touches[0].clientY;
      const deltaY = Math.max(0, currentY - startY);
      if (deltaY > 0) {{
        e.preventDefault();
        sheet.style.transform = `translateY(${{deltaY}}px)`;
        const progress = Math.min(deltaY / 360, 1);
        backdrop.style.opacity = String(1 - progress * 0.65);
      }}
    }}, {{ passive: false }});

    function endDrag() {{
      if (!isDragging) return;
      isDragging = false;
      const deltaY = Math.max(0, currentY - startY);
      const elapsed = Math.max(1, Date.now() - startTime);
      const velocity = deltaY / elapsed;
      sheet.classList.remove('dragging');
      backdrop.classList.remove('dragging');
      if (deltaY > 80 || velocity > 0.5) {{
        closeSettings();
      }} else {{
        sheet.style.transform = '';
        backdrop.style.opacity = '';
      }}
    }}

    dragZone.addEventListener('touchend', endDrag, {{ passive: true }});
    dragZone.addEventListener('touchcancel', endDrag, {{ passive: true }});
  }})();

  function toggleShortcutGuide() {{
    document.getElementById('shortcut-accordion').classList.toggle('open');
  }}

  async function copyShortcutCmd() {{
    const btn = document.getElementById('copy-cmd-btn');
    try {{
      if (navigator.clipboard) {{
        await navigator.clipboard.writeText('yt-gui');
      }} else {{
        await fetch('/copy-command', {{ method: 'POST' }});
      }}
      btn.innerText = 'Copied!';
      setTimeout(() => {{ btn.innerText = 'Copy Command'; }}, 1500);
    }} catch (e) {{
      btn.innerText = 'Failed';
    }}
  }}

  async function openShortcutsApp() {{
    try {{
      await fetch('/open-shortcuts', {{ method: 'POST' }});
    }} catch (e) {{}}
  }}

  const CHECK_SVG = '<svg viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"></polyline></svg>';

  function renderUpdateBox(box, text, isOk) {{
    if (isOk) {{
      box.classList.add('ok');
      box.innerHTML = CHECK_SVG + '<span></span>';
      box.querySelector('span').innerText = text;
    }} else {{
      box.classList.remove('ok');
      box.innerText = text;
    }}
  }}

  async function checkYtdlpUpdates() {{
    const btn = document.getElementById('update-ytdlp-btn');
    const box = document.getElementById('update-ytdlp-box');
    btn.disabled = true;
    btn.innerText = 'Checking yt-dlp...';
    box.classList.remove('ok');
    box.style.display = 'block';
    box.innerText = 'Comparing installed yt-dlp with PyPI...';

    await fetch('/update-ytdlp', {{ method: 'POST' }});
    if (ytdlpUpdateTimer) clearInterval(ytdlpUpdateTimer);
    ytdlpUpdateTimer = setInterval(async () => {{
      const res = await fetch('/status');
      const data = await res.json();
      if (data.ytdlp_version) {{
        document.getElementById('version-footer').innerText = `yt-gui v${{APP_VERSION}} · yt-dlp ${{data.ytdlp_version}}`;
      }}
      if (data.ytdlp_update_log) {{
        renderUpdateBox(box, data.ytdlp_update_log, data.ytdlp_update_ok);
      }}
      if (!data.updating_ytdlp) {{
        btn.disabled = false;
        btn.innerText = 'Check for yt-dlp Updates';
        clearInterval(ytdlpUpdateTimer);
      }}
    }}, 500);
  }}

  async function checkGuiUpdates() {{
    const btn = document.getElementById('update-gui-btn');
    const box = document.getElementById('update-gui-box');
    btn.disabled = true;
    btn.innerText = 'Checking yt-gui...';
    box.classList.remove('ok');
    box.style.display = 'block';
    box.innerText = 'Checking GitHub for latest version...';

    await fetch('/update-gui', {{ method: 'POST' }});
    if (guiUpdateTimer) clearInterval(guiUpdateTimer);
    guiUpdateTimer = setInterval(async () => {{
      const res = await fetch('/status');
      const data = await res.json();
      if (data.gui_update_log) {{
        renderUpdateBox(box, data.gui_update_log, data.gui_update_ok);
      }}
      if (!data.updating_gui) {{
        btn.disabled = false;
        btn.innerText = 'Check for yt-gui Updates';
        clearInterval(guiUpdateTimer);
      }}
    }}, 500);
  }}

  function setProgress(pct, isDone = false) {{
    const fill = document.getElementById('progress-fill');
    const clamped = Math.max(0, Math.min(100, pct));
    fill.style.transform = `scaleX(${{clamped / 100}})`;
    fill.classList.toggle('done', isDone);
    document.getElementById('status-pct').innerText = Math.round(clamped) + '%';
  }}

  function showStatusCard() {{
    const card = document.getElementById('status-card');
    card.style.display = 'block';
    requestAnimationFrame(() => {{
      requestAnimationFrame(() => card.classList.add('visible'));
    }});
  }}

  async function startDownload() {{
    const url = document.getElementById('url').value.trim();
    if (!url) {{
      document.getElementById('url').focus();
      return;
    }}

    const payload = {{
      url,
      mode,
      quality: document.getElementById('quality').value,
      audioFormat: document.getElementById('audio-fmt').value,
      embedMetadata: document.getElementById('opt-metadata').checked,
      trimTitles: document.getElementById('opt-trim').checked,
    }};

    document.getElementById('dl-btn').disabled = true;
    showStatusCard();
    document.getElementById('cancel-btn').style.display = 'flex';
    document.getElementById('cancel-btn').disabled = false;
    document.getElementById('share-btn').style.display = 'none';
    document.getElementById('status-text').innerText = 'Starting...';
    setProgress(0, false);

    await fetch('/download', {{
      method: 'POST',
      headers: {{'Content-Type': 'application/json'}},
      body: JSON.stringify(payload)
    }});

    if (pollTimer) clearInterval(pollTimer);
    pollTimer = setInterval(checkStatus, 800);
  }}

  async function cancelDownload() {{
    document.getElementById('cancel-btn').disabled = true;
    await fetch('/cancel', {{ method: 'POST' }});
  }}

  async function triggerShare() {{
    const log = document.getElementById('status-log');
    const btn = document.getElementById('share-btn');
    btn.disabled = true;
    try {{
      if (navigator.share) {{
        const resp = await fetch('/file');
        if (resp.ok) {{
          const blob = await resp.blob();
          const name = lastFilename || 'download';
          const file = new File([blob], name, {{ type: blob.type || 'application/octet-stream' }});
          if (!navigator.canShare || navigator.canShare({{ files: [file] }})) {{
            await navigator.share({{ files: [file] }});
            return;
          }}
        }}
      }}
      const res = await fetch('/share', {{ method: 'POST' }});
      const data = await res.json();
      if (!data.ok && data.error) {{
        log.innerText = data.error;
      }}
    }} catch (e) {{
      if (e && e.name !== 'AbortError') {{
        log.innerText = 'Share error: ' + (e.message || e);
      }}
    }} finally {{
      btn.disabled = false;
    }}
  }}

  async function checkStatus() {{
    const res = await fetch('/status');
    const data = await res.json();
    document.getElementById('status-log').innerText = data.log || '';
    if (data.filename) lastFilename = data.filename;

    if (data.status === 'downloading') {{
      document.getElementById('status-text').innerText = 'Downloading...';
      setProgress(data.progress, false);
      document.getElementById('cancel-btn').disabled = false;
    }} else if (data.status === 'done') {{
      document.getElementById('status-text').innerText = 'Ready to share';
      setProgress(100, true);
      document.getElementById('dl-btn').disabled = false;
      document.getElementById('cancel-btn').style.display = 'none';
      document.getElementById('share-btn').style.display = 'flex';
      clearInterval(pollTimer);
    }} else if (data.status === 'cancelled') {{
      document.getElementById('status-text').innerText = 'Cancelled';
      document.getElementById('dl-btn').disabled = false;
      document.getElementById('cancel-btn').style.display = 'none';
      clearInterval(pollTimer);
    }} else if (data.status === 'error') {{
      document.getElementById('status-text').innerText = 'Error';
      document.getElementById('dl-btn').disabled = false;
      document.getElementById('cancel-btn').style.display = 'none';
      clearInterval(pollTimer);
    }}
  }}

  loadPrefs();
  autoFillClipboardOnce();
</script>
</body>
</html>
"""


def cleanup_tmp():
    for path in glob.glob(os.path.join(TMP_DIR, "*")):
        try:
            if os.path.isfile(path):
                os.remove(path)
            else:
                shutil.rmtree(path, ignore_errors=True)
        except OSError:
            pass


def open_share_sheet(filepath):
    if not filepath or not os.path.exists(filepath):
        return False, "File not found"
    last_err = ""
    for cmd_name in ("share", "open"):
        try:
            subprocess.Popen(
                [cmd_name, filepath],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            return True, ""
        except Exception as e:
            last_err = f"{cmd_name}: {e}"
    return False, last_err or "Share command unavailable"


def run_ytdlp(url, mode, quality, audio_format, embed_metadata, trim_titles):
    global active_proc, cancel_requested
    cancel_requested = False
    state["status"] = "downloading"
    state["progress"] = 0
    state["log"] = "Preparing..."
    state["file"] = ""
    state["filename"] = ""

    cleanup_tmp()

    cmd = ["yt-dlp", "--newline", "--no-playlist", "-P", TMP_DIR, "-o", "%(title)s.%(ext)s"]
    if trim_titles:
        cmd += ["--trim-filenames", "60"]
    if embed_metadata:
        cmd += ["--embed-metadata"]

    if mode == "audio":
        if audio_format == "aac":
            cmd += ["-f", "bestaudio[acodec^=aac]/bestaudio[ext=aac]/bestaudio[ext=m4a]/bestaudio"]
        else:
            cmd += ["-f", "bestaudio[ext=m4a]/bestaudio"]
    else:
        if quality == "1080":
            cmd += ["-f", "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best"]
        elif quality == "720":
            cmd += ["-f", "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best"]
        else:
            cmd += ["-f", "best[ext=mp4]/best"]

    cmd += ["--print", "after_move:filepath", url]

    last_path = ""
    try:
        with proc_lock:
            active_proc = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1
            )
        for line in active_proc.stdout:
            line = line.strip()
            if not line:
                continue
            if line.startswith(TMP_DIR) and os.path.exists(line):
                last_path = line
                continue
            state["log"] = line
            if "[download]" in line and "%" in line:
                try:
                    state["progress"] = float(line.split("%")[0].split()[-1])
                except ValueError:
                    pass
        active_proc.wait()

        if cancel_requested:
            state["status"] = "cancelled"
            state["log"] = "Download stopped."
            cleanup_tmp()
        elif active_proc.returncode == 0:
            if not last_path:
                files = sorted(
                    (f for f in glob.glob(os.path.join(TMP_DIR, "*")) if os.path.isfile(f)),
                    key=os.path.getmtime,
                    reverse=True,
                )
                last_path = files[0] if files else ""
            state["file"] = last_path
            state["filename"] = os.path.basename(last_path) if last_path else ""
            state["progress"] = 100
            state["status"] = "done"
            state["log"] = state["filename"] or "Finished"
        else:
            state["status"] = "error"
    except Exception as e:
        state["status"] = "error"
        state["log"] = str(e)
    finally:
        with proc_lock:
            active_proc = None


def run_update_ytdlp():
    state["updating_ytdlp"] = True
    state["ytdlp_update_ok"] = False
    state["ytdlp_update_log"] = "Checking installed version..."
    try:
        current = get_ytdlp_version()
        state["ytdlp_version"] = current
        state["ytdlp_update_log"] = f"Installed: {current}\nChecking PyPI..."
        req = urllib.request.Request(
            "https://pypi.org/pypi/yt-dlp/json",
            headers={"User-Agent": f"yt-gui/{APP_VERSION}"},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            latest = json.loads(resp.read().decode("utf-8"))["info"]["version"]

        if current == latest:
            state["ytdlp_update_ok"] = True
            state["ytdlp_update_log"] = f"yt-dlp is up to date ({current})"
            return

        state["ytdlp_update_log"] = f"Update found: {current} -> {latest}\nUpdating via pip..."
        proc = subprocess.Popen(
            [sys.executable, "-m", "pip", "install", "-U", "yt-dlp"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        lines = [state["ytdlp_update_log"]]
        for line in proc.stdout:
            line = line.strip()
            if not line:
                continue
            lines.append(line)
            state["ytdlp_update_log"] = "\n".join(lines[-8:])
        proc.wait(timeout=120)
        if proc.returncode == 0:
            state["ytdlp_version"] = latest
            state["ytdlp_update_ok"] = True
            state["ytdlp_update_log"] = f"Updated yt-dlp to {latest}"
        else:
            state["ytdlp_update_log"] += f"\n(pip exited with code {proc.returncode})"
    except Exception as e:
        state["ytdlp_update_log"] = f"Update check failed:\n{e}"
    finally:
        state["updating_ytdlp"] = False


def parse_version(v):
    return tuple(int(x) for x in re.findall(r"\d+", v))


def run_update_gui():
    state["updating_gui"] = True
    state["gui_update_ok"] = False
    state["gui_update_log"] = "Checking GitHub..."
    try:
        req = urllib.request.Request(
            GITHUB_RAW_URL,
            headers={
                "User-Agent": f"yt-gui/{APP_VERSION}",
                "Range": "bytes=0-2048",
            },
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            remote_code = resp.read().decode("utf-8")

        match = re.search(r'APP_VERSION\s*=\s*"([^"]+)"', remote_code)
        if not match:
            state["gui_update_log"] = "Could not read version from GitHub."
            return

        latest = match.group(1)
        if parse_version(latest) <= parse_version(APP_VERSION):
            state["gui_update_ok"] = True
            state["gui_update_log"] = f"yt-gui is up to date ({APP_VERSION})"
            return

        state["gui_update_log"] = f"Update found: {APP_VERSION} -> {latest}\nDownloading script..."
        req_full = urllib.request.Request(
            GITHUB_RAW_URL,
            headers={"User-Agent": f"yt-gui/{APP_VERSION}"},
        )
        with urllib.request.urlopen(req_full, timeout=10) as resp:
            full_code = resp.read().decode("utf-8")

        script_path = os.path.abspath(__file__)
        tmp_path = script_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(full_code)
        os.replace(tmp_path, script_path)

        state["gui_update_ok"] = True
        state["gui_update_log"] = f"Updated to v{latest} — restart yt-gui"
    except Exception as e:
        state["gui_update_log"] = f"Update check failed:\n{e}"
    finally:
        state["updating_gui"] = False


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _json(self, obj, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode("utf-8"))

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_UI.encode("utf-8"))
        elif self.path == "/icon.png":
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(ICON_PNG)))
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
            self.wfile.write(ICON_PNG)
        elif self.path == "/status":
            self._json(state)
        elif self.path == "/file":
            fp = state.get("file", "")
            if fp and os.path.exists(fp):
                mime = mimetypes.guess_type(fp)[0] or "application/octet-stream"
                self.send_response(200)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(os.path.getsize(fp)))
                self.send_header(
                    "Content-Disposition",
                    f'attachment; filename="{os.path.basename(fp)}"',
                )
                self.end_headers()
                with open(fp, "rb") as f:
                    shutil.copyfileobj(f, self.wfile)
            else:
                self.send_response(404)
                self.end_headers()
        elif self.path == "/clipboard":
            try:
                res = subprocess.run(["pbpaste"], capture_output=True, text=True, timeout=2)
                self._json({"url": res.stdout.strip()})
            except Exception:
                self._json({"url": ""})
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/download":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            threading.Thread(
                target=run_ytdlp,
                args=(
                    body.get("url", ""),
                    body.get("mode", "video"),
                    body.get("quality", "best"),
                    body.get("audioFormat", "aac"),
                    bool(body.get("embedMetadata", False)),
                    bool(body.get("trimTitles", False)),
                ),
                daemon=True,
            ).start()
            self._json({"ok": True})
        elif self.path == "/cancel":
            global cancel_requested
            cancel_requested = True
            with proc_lock:
                if active_proc and active_proc.poll() is None:
                    active_proc.terminate()
            self._json({"ok": True})
        elif self.path == "/share":
            ok, err = open_share_sheet(state.get("file", ""))
            self._json({"ok": ok, "error": err})
        elif self.path == "/open-shortcuts":
            try:
                subprocess.Popen(["open", "shortcuts://"])
                self._json({"ok": True})
            except Exception:
                self._json({"ok": False})
        elif self.path == "/copy-command":
            try:
                subprocess.run(["pbcopy"], input="yt-gui", text=True, timeout=2)
                self._json({"ok": True})
            except Exception:
                self._json({"ok": False})
        elif self.path == "/update-ytdlp":
            if not state["updating_ytdlp"]:
                threading.Thread(target=run_update_ytdlp, daemon=True).start()
            self._json({"ok": True})
        elif self.path == "/update-gui":
            if not state["updating_gui"]:
                threading.Thread(target=run_update_gui, daemon=True).start()
            self._json({"ok": True})
        else:
            self.send_response(404)
            self.end_headers()


if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    url = f"http://127.0.0.1:{PORT}"
    subprocess.Popen(["internalbrowser", url])

    print(f"yt-gui v{APP_VERSION} (yt-dlp {YTDLP_VERSION}) opened inside a-Shell mini at {url}")
    print("Keep this window active or press Ctrl+C to stop.")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        httpd.shutdown()