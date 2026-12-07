"""Render one video from its spec + narration mp3.
python3 build.py ../specs/day01_de.json narration.mp3 ../videos/day01_de.mp4
Scene starts = the N-1 longest pauses in the narration (N = number of scenes)."""
import sys, json, re, subprocess, os
import regista as R

def est_len(txt):
    import re as _re
    return len(txt) + 3.5 * len(_re.findall(r"\d", txt))

def scene_starts(audio, n, says=None):
    out = subprocess.run(["ffmpeg", "-i", audio, "-af", "silencedetect=noise=-32dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio]))
    gaps = [(e - s, s, e) for s, e in zip(st, en) if s > 0.3 and e < dur - 0.3]
    if says is None:
        best = sorted(sorted(gaps, reverse=True)[:n - 1], key=lambda g: g[1])
        return [0.0] + [g[2] for g in best], best
    L = [est_len(x) for x in says]; tot = sum(L)
    speech0 = st[0] if st and st[0] < 0.3 and en else 0.0
    exp = [sum(L[:k + 1]) / tot * dur for k in range(n - 1)]
    G = sorted(gaps, key=lambda g: g[1]); m = len(G)
    INF = 1e9
    # dp[k][j]: best cost using gap j for boundary k
    dp = [[INF] * m for _ in range(n - 1)]; bk = [[-1] * m for _ in range(n - 1)]
    cost = lambda k, j: abs(G[j][1] - exp[k]) - 6.0 * G[j][0]
    for j in range(m): dp[0][j] = cost(0, j)
    for k in range(1, n - 1):
        for j in range(m):
            for i in range(j):
                v = dp[k - 1][i] + cost(k, j)
                if v < dp[k][j]: dp[k][j] = v; bk[k][j] = i
    j = min(range(m), key=lambda x: dp[n - 2][x]); sel = []
    for k in range(n - 2, -1, -1): sel.append(G[j]); j = bk[k][j]
    best = sel[::-1]
    return [0.0] + [g[2] for g in best], best

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); audio = sys.argv[2]; out = sys.argv[3]
    n = len(spec["scenes"])
    starts, gaps = scene_starts(audio, n, [sc['say'] for sc in spec['scenes']])
    if len(starts) != n:
        sys.exit(f"found {len(starts)} scene starts, need {n}")
    print("scene starts:", [round(s, 2) for s in starts], "gaps:", [round(g[0], 2) for g in gaps])
    wav = out.replace(".mp4", ".voice.wav")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", audio, "-ar", "44100", "-ac", "1", wav])
    work = "/tmp/work_" + os.path.basename(out).replace(".mp4", "")
    durs = R.render(spec, wav, starts, out, work)
    os.remove(wav)
    print("durations:", durs, "total:", round(sum(durs), 1))
