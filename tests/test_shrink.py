"""Making recordings smaller and keeping only the newest few: the rules, without running ffmpeg."""
from pathlib import Path

from tthostkit import shrink


def test_levels_and_custom_numbers():
    assert shrink.plan("off") is None and shrink.plan("") is None and shrink.plan("nonsense") is None
    light, strong = shrink.plan("light"), shrink.plan("strong")
    assert light["crf"] < shrink.plan("balanced")["crf"] < strong["crf"] and light["side"] == 0     # each level goes further
    assert shrink.plan("smallest")["side"] == 960                                                    # the picture gets smaller too
    assert shrink.plan("custom", 35, "720") == {"crf": 35, "side": 720, "codec": "h265"}
    assert shrink.plan("custom", 99, 0)["crf"] == 40 and shrink.plan("custom", 1, 0)["crf"] == 18    # kept within sensible limits
    assert shrink.plan("balanced", codec="h264") == {"crf": 24, "side": 0, "codec": "h264"}          # the same look needs a lower number
    assert shrink.plan("balanced", codec="???")["codec"] == "h265"


def test_command_keeps_sound_and_never_enlarges():
    a = shrink.ffmpeg_args("ffmpeg", Path("in.mp4"), Path("in.shrinking.mp4"), 29, 0, "h265")
    assert a[a.index("-c:v") + 1] == "libx265" and a[a.index("-crf") + 1] == "29" and a[a.index("-c:a") + 1] == "copy"
    assert "-vf" not in a and "hvc1" in a and a[-1] == "in.shrinking.mp4"
    b = shrink.ffmpeg_args("ffmpeg", Path("in.mkv"), Path("out.mkv"), 24, 720, "h264")
    assert b[b.index("-c:v") + 1] == "libx264" and "min(720,iw)" in b[b.index("-vf") + 1] and "hvc1" not in b
    assert shrink.temp_path(Path("live_2026.mp4")).name == "live_2026.shrinking.mp4"


def test_the_original_is_only_replaced_by_something_better():
    assert shrink.worth_keeping(1000, 500)
    assert not shrink.worth_keeping(1000, 980)             # not worth losing quality for 2%
    assert not shrink.worth_keeping(1000, 0) and not shrink.worth_keeping(1000, 1200)
    assert shrink.worth_keeping(1000, 500, 3600, 3599.5)
    assert not shrink.worth_keeping(1000, 500, 3600, 3000)  # cut short: keep the original
    assert shrink.saved_text(440 * 1024 ** 2, 198 * 1024 ** 2) == "440 MB → 198 MB (55% smaller)"


def test_half_made_copies_are_found(tmp_path):
    (tmp_path / "a").mkdir()
    for name in ("a/live_1.mp4", "a/live_1.shrinking.mp4", "a/live_2.shrinking.ts", "a/shrinking.txt"):
        (tmp_path / name).write_bytes(b"x")
    assert sorted(p.name for p in shrink.leftovers(tmp_path)) == ["live_1.shrinking.mp4", "live_2.shrinking.ts"]
    assert shrink.leftovers(tmp_path / "missing") == []


def test_keeping_only_the_newest():
    files = [(Path(f"a_{i}.mp4"), 100.0 + i) for i in range(5)] + [(Path("a_now.shrinking.mp4"), 999.0), (Path("notes.txt"), 998.0)]
    assert shrink.beyond_newest(files, 0) == []                                              # 0 means no limit
    assert [p.name for p in shrink.beyond_newest(files, 2)] == ["a_2.mp4", "a_1.mp4", "a_0.mp4"]
    assert shrink.beyond_newest(files, 5) == [] and shrink.beyond_newest(files, 50) == []
