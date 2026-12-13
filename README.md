# City in Motion · 让一座城动起来

一套用于城市短片创作与改片的中文技能。挑一个当地人熟悉的动作，追踪它留下的痕迹，让观众在最后一镜认出片头的线索。

**[下载完整技能包](downloads/city-in-motion.zip) · [北京案例](references/beijing.md) · [阅读四页图解](references/guide.pdf) · [查看 SKILL.md](SKILL.md)**

## 从这里开始

下载并解压技能包，保留 `city-in-motion` 文件夹内的相对路径。支持 SKILL.md 的工具可以读取这个目录。也可以在对话中上传技能包，说明城市、时长和画幅。

> 按 city-in-motion 为泉州构思一支 25 秒的短片。用提线木偶艺人的手指开场，最后揭晓这根线牵着谁。先给我三个能连起来的镜头。

改片时，附上原片并明确需要保留的部分。

> 保留原来的音乐、镜头顺序和切点。重做拉爬犁、换弓、花滑三段，留意脚底、弓弦和冰刀的接触。用相同的时间区间导出新旧对比。

想让一个意象贯穿全片，可以这样提要求。

> 用 $city-in-motion 为北京做一支 25 秒的秋日短片。银杏可以偶尔离开画面。让它在不同场景里留下踪迹，最后由叶片本身展开成折扇。音乐要能听出情绪在变化。

## 工作材料

| 文件 | 用途 |
| --- | --- |
| [三部作品拆解](references/films.md) | 对照《中国》的构图、《哈尔滨》的旋律与《北京》的形态变化 |
| [分镜表模板](assets/storyboard.csv) | 将六段创作提示展开为实际镜头，按需改变时长 |
| [哈尔滨逐镜时间表](assets/harbin-24fps.csv) | 查看 22 镜、648 帧的动作、转场、音效和复查重点 |
| [北京逐镜时间表](assets/beijing-24fps.csv) | 对照《一扇京秋》的 16 镜、600 帧，追踪银杏与音乐的变化 |
| [银杏怎样变成折扇](references/beijing.md) | 看懂叶柄、叶脉和叶缘如何连续变形，学习用原配乐定位动作 |
| [表演与复查](references/performance.md) | 诊断滑步、关节僵硬、匀速旋转和声画脱节 |
| [时间线检查脚本](scripts/check.py) | 检查帧数、切点连续性及成片音视频轨时长 |
| [片段导出脚本](scripts/review.py) | 按帧导出一段带声音的预览，或将相同区间的新旧画面并排比较 |

## 检查分镜

在项目根目录运行下面的命令。只检查分镜需要 Python 3.8 或更高版本。表格从第 0 帧开始，包含起帧，不包含止帧。

```sh
python3 scripts/check.py assets/harbin-24fps.csv --fps 24 --seconds 27
python3 scripts/check.py assets/beijing-24fps.csv --fps 24 --seconds 25
```

如果本地有对应的成片，安装 FFmpeg 和 ffprobe 后可同时检查解码和音视频时长。把最后的路径替换为视频文件位置。

```sh
python3 scripts/check.py assets/harbin-24fps.csv --fps 24 --seconds 27 --video film.mp4
```

局部改片时可以单独预览变更段落。见 [截取最后 6.25 秒并同屏对照](references/beijing.md#片尾复查)。

本仓库保存技能与教学资料，含影片节选画面。完整视频、配乐与渲染工程另存。脚本只做技术检查，表演和节奏仍需回看。
