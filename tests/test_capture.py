"""Where captures are saved and what they are called."""
import time
from pathlib import Path

from tiktokwatch import capture
from tiktokwatch.paths import DataPaths

T = time.mktime((2026, 12, 1, 14, 5, 9, 0, 0, -1))


def test_screenshot_goes_in_the_accounts_folder():
    p = capture.shot_path("root", "@nova.demo", T, exists=lambda _p: False)
    assert p == Path("root") / "nova.demo" / "nova.demo_2026-12-01_14-05-09.png"


def test_no_account_uses_the_app_folder_and_names_are_made_safe():
    assert capture.shot_path("root", "", T, exists=lambda _p: False) == Path("root") / "app" / "app_2026-12-01_14-05-09.png"
    assert capture.folder_name("a/b?c:d") == "a_b_c_d" and capture.folder_name("...") == "app"
    p = capture.shot_path("root", "nova.demo", T, what="Top gifters!", exists=lambda _p: False)
    assert p.name == "nova.demo_top_gifters_2026-12-01_14-05-09.png"


def test_a_second_capture_in_the_same_second_does_not_overwrite(tmp_path):
    first = capture.shot_path(tmp_path, "nova.demo", T)
    first.parent.mkdir(parents=True)
    first.write_bytes(b"x")
    second = capture.shot_path(tmp_path, "nova.demo", T)
    second.write_bytes(b"y")
    third = capture.shot_path(tmp_path, "nova.demo", T)
    assert [p.name for p in (first, second, third)] == [
        "nova.demo_2026-12-01_14-05-09.png", "nova.demo_2026-12-01_14-05-09_2.png", "nova.demo_2026-12-01_14-05-09_3.png"]


def test_screenshots_folder_is_under_the_data_folder(tmp_path):
    assert DataPaths(tmp_path).screenshots == tmp_path / "Screenshots"


def test_silence_is_filled_so_sound_keeps_pace_with_the_clock():
    rate = 48000
    # ordinary back-to-back blocks: nothing added, even with a little jitter
    assert capture.silence_needed(0.010, rate, 0, 480) == 0
    assert capture.silence_needed(1.03, rate, 48000, 480) == 0
    # the PC was silent for 5 seconds: the missing time is written as silence
    assert capture.silence_needed(6.0, rate, 48000, 480) == 6 * rate - 480 - 48000
    # never negative when the file is ahead of the clock
    assert capture.silence_needed(1.0, rate, 60000, 480) == 0


def test_mux_arguments():
    a = capture.mux_args("ffmpeg", "v.mp4", "a.wav", "out.mp4", audio_offset=-0.25)
    assert a[a.index("-itsoffset") + 1] == "-0.250" and a[a.index("-c:v") + 1] == "copy"
    assert "-shortest" in a and a[-1] == "out.mp4" and a.count("-map") == 2
    b = capture.mux_args("ffmpeg", "v.mp4", None, "out.mp4", size=(1080, 1920))
    assert "-itsoffset" not in b and "-c:a" not in b and b.count("-map") == 1
    assert "pad=1080:1920" in b[b.index("-vf") + 1] and b[b.index("-c:v") + 1] == "libx264"
    c = capture.mux_args("ffmpeg", "v.mp4", "a.wav", "out.mp4", crop=(10, 20, 300, 200), size=(1080, 1080), stamp="s.png")
    g = c[c.index("-filter_complex") + 1]
    assert g.startswith("[0:v]crop=300:200:10:20,scale=1080:1080") and "[2:v]scale=1080:-2[s]" in g and "overlay=0:H-h" in g
    assert c.count("-i") == 3 and c[c.index("-c:v") + 1] == "libx264" and "[out]" in c
    d = capture.mux_args("ffmpeg", "v.mp4", None, "out.mp4", stamp="s.png")
    assert "[v][1:v]vstack" in d[d.index("-filter_complex") + 1] and capture.even(817) == 818 and capture.even(818) == 818


def test_where_a_panel_sits_in_the_recorded_window():
    # a 640x360 window at 125%: content 800x450, recorded frame 818x496 (9 px borders, 37 px title bar)
    assert capture.crop_rect((818, 496), (800, 450), (100, 50, 301, 201)) == (109, 87, 300, 200)
    # a panel that reaches past the edge is trimmed to the frame
    assert capture.crop_rect((818, 496), (800, 450), (700, 400, 300, 300)) == (709, 437, 108, 58)


def test_last_seconds_arguments():
    a = capture.last_seconds_args("ffmpeg", "live.ts", 30, "clip.mp4")
    assert a[a.index("-sseof") + 1] == "-30.0" and a[a.index("-c") + 1] == "copy" and a[-1] == "clip.mp4"
    assert a.index("-sseof") < a.index("-i")  # it must come before the input it applies to
