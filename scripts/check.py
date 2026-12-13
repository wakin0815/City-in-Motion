"""Check a constant-rate film against a Chinese storyboard CSV. Requires Python 3.8+."""
import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys


def timeline(path, fps, seconds):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        columns = ("镜号", "起帧", "止帧", "场景", "主体动作", "环境响应", "衔接依据", "声音提示", "复查重点")
        missing = set(columns) - set(rows.fieldnames or [])
        if missing:
            raise ValueError("缺少列 " + "、".join(sorted(missing)))
        edge = count = 0
        for count, row in enumerate(rows, 1):
            if None in row or not all((row[k] or "").strip() for k in columns):
                raise ValueError(f"第 {count} 镜有空格未填或列数不符")
            no, start, end = (int(row[k]) for k in columns[:3])
            if no != count or start != edge or end <= start:
                raise ValueError(f"第 {count} 镜应从第 {edge} 帧起，核对镜号、空隙、重叠和止帧")
            edge = end
            print(f"{no:02}  {float(start/fps):7.3f} – {float(end/fps):7.3f} s   {end-start:4} 帧   {row['场景']}")
    if not count:
        raise ValueError("分镜表为空")
    if seconds is not None and edge != round(fps*seconds):
        raise ValueError(f"目标时长对应 {round(fps*seconds)} 帧，分镜合计 {edge} 帧")
    print(f"时间轴连续，共 {count} 镜，{edge} 帧，{float(edge/fps):.3f} 秒")
    return edge


def media(path, fps, frames):
    path = str(path.resolve(strict=True))
    meta = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-count_frames", "-show_streams", "-of", "json", path
    ]))
    streams = meta["streams"]
    video = next((s for s in streams if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    if not video or not audio:
        raise ValueError("需要视频和音频各至少一轨")
    if "nb_read_frames" not in video or int(video["nb_read_frames"]) != frames:
        raise ValueError(f"解码帧数与目标 {frames} 不符，实测 {video.get('nb_read_frames', '未知')}")
    if video.get("avg_frame_rate", "0/0") in ("0/0", "N/A") or Fraction(video["avg_frame_rate"]) != fps:
        raise ValueError(f"平均帧率应为 {fps}，实际为 {video.get('avg_frame_rate')}")
    for stream in (video, audio):
        name = stream["codec_type"]
        if stream.get("duration") in (None, "N/A"):
            raise ValueError(f"无法从文件读取 {name} 轨时长")
        if abs(Fraction(stream["duration"]) - frames/fps) > 1/fps:
            raise ValueError(f"{name} 轨时长偏差超过一帧")
    if all(s.get("start_time") not in (None, "N/A") for s in (video, audio)):
        if abs(Fraction(video["start_time"])-Fraction(audio["start_time"])) > 1/fps:
            raise ValueError("音视频轨起点偏差超过一帧")
    else:
        print("轨道起点未知，请人工复核同步")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", path,
                    "-map", f"0:{video['index']}", "-map", f"0:{audio['index']}", "-f", "null", "-"], check=True)
    print(f"完成解码  {video['width']} × {video['height']}  {video['codec_name']}  {audio['codec_name']}  {audio['channels']} 声道")
    print("请另行回看画面动作、拟音触点和字幕，技术检查不评判表演。")


def main():
    p = argparse.ArgumentParser(description="核对分镜时间轴，可选核对恒定帧率的有声成片。")
    p.add_argument("csv", type=Path, help="UTF-8 分镜表")
    p.add_argument("--fps", type=Fraction, default=Fraction(24), help="帧率，如 24 或 30000/1001")
    p.add_argument("--seconds", type=Fraction, help="预期秒数，按最接近的整帧检查")
    p.add_argument("--video", type=Path, help="成片文件路径，需 ffprobe 和 ffmpeg")
    args = p.parse_args()
    if args.fps <= 0 or (args.seconds is not None and args.seconds <= 0):
        p.error("帧率和目标时长必须大于零")
    frames = timeline(args.csv, args.fps, args.seconds)
    if args.video:
        media(args.video, args.fps, frames)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error, subprocess.CalledProcessError, ZeroDivisionError) as exc:
        sys.exit(f"检查未通过。{exc}")
