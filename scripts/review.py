"""Export a frame range from short, constant-rate edits. Python 3.8+, FFmpeg."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys


def inspect(path, end):
    """Check presentation times as well as average frame rate before comparing."""
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "V:0", "-show_entries",
        "stream=index,avg_frame_rate,width,height,time_base:frame=best_effort_timestamp",
        "-of", "json", str(path)
    ]))
    if not info.get("streams"):
        raise ValueError(f"{path.name} 没有视频画面")
    stream = info["streams"][0]
    frames = info.get("frames", [])
    if len(frames) < end:
        raise ValueError(f"{path.name} 只有 {len(frames)} 帧，止帧不能超过总帧数")
    fps = Fraction(stream["avg_frame_rate"])
    tick = Fraction(stream["time_base"])
    if fps <= 0 or any("best_effort_timestamp" not in f for f in frames[:end]):
        raise ValueError(f"{path.name} 缺少有效帧率或时间戳")
    first = int(frames[0]["best_effort_timestamp"])
    for i, f in enumerate(frames[:end]):
        elapsed = (int(f["best_effort_timestamp"]) - first) * tick
        if abs(elapsed - i / fps) > min(tick, 1 / (4 * fps)):
            raise ValueError(f"{path.name} 第 {i} 帧时间不连续，请先导出恒定帧率版本")
    return stream["index"], fps, stream["width"] >= stream["height"]


def main():
    parser = argparse.ArgumentParser(description="按帧截取 MP4 预览。对照时旧版在上或左，声音取自新版。")
    parser.add_argument("current", type=Path, help="新版成片")
    parser.add_argument("output", type=Path, help="新建的 .mp4 路径")
    parser.add_argument("--start", required=True, type=int, help="起帧，含此帧，从 0 计数")
    parser.add_argument("--end", required=True, type=int, help="止帧，不含此帧")
    parser.add_argument("--previous", type=Path, help="可选，同帧率、同剪辑起点的旧版成片")
    args = parser.parse_args()
    start, end = args.start, args.end
    if not 0 <= start < end:
        parser.error("起帧应非负，止帧应大于起帧")
    if args.output.suffix.lower() != ".mp4" or args.output.exists():
        parser.error("请提供一个尚不存在的 .mp4 文件路径")

    paths = [args.current] if not args.previous else [args.current, args.previous]
    inputs, filters = [], []
    for i, path in enumerate(paths):
        path = path.resolve(strict=True)
        stream, rate, wide = inspect(path, end)
        if i == 0:
            fps, landscape = rate, wide
        elif fps != rate or landscape != wide:
            parser.error("请提供帧率相同、画幅方向一致的两个版本")
        inputs.extend(["-i", str(path)])
        size = ("768:-2" if landscape else "-2:768") if args.previous else ("960:-2" if landscape else "-2:960")
        filters.append(f"[{i}:{stream}]trim=start_frame={start}:end_frame={end},"
                       f"setpts=PTS-STARTPTS,scale={size}:flags=lanczos,setsar=1[v{i}]")

    video = "[v0]"
    if args.previous:
        stack = "vstack" if landscape else "hstack"
        filters.append(f"[v1][v0]{stack}=inputs=2[out]")
        video = "[out]"
    t0, t1 = float(start / fps), float(end / fps)
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n", *inputs,
        "-filter_complex", ";".join(filters), "-map", video, "-map", "0:a:0?",
        "-af", f"atrim=start={t0:.9f}:end={t1:.9f},asetpts=PTS-STARTPTS",
        "-r", str(fps), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast",
        "-crf", "19", "-maxrate", "1000k", "-bufsize", "1280k", "-c:a", "aac",
        "-b:a", "128k", "-movflags", "+faststart", str(args.output.absolute())
    ], check=True)
    print(f"{args.output}  [{start}, {end})  {end-start} 帧  {t1-t0:.3f} 秒")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ZeroDivisionError, subprocess.CalledProcessError) as exc:
        sys.exit(f"导出失败。{exc}")
