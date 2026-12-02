"""Recording the app: the picture of one of its windows and the sound the PC is playing,
joined into one MP4.

Picture: Qt records the window (it does not have to stay in front). Sound: what the speakers are
playing, read back from Windows (WASAPI loopback) into a WAV file kept on the recording's clock.
When the recording stops, ffmpeg joins the two. Sound needs the PyAudioWPatch package; without
it, or with sound switched off, the recording is picture only."""
from __future__ import annotations

import logging
import subprocess
import threading
import time
import wave
from pathlib import Path

from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtMultimedia import (QCapturableWindow, QMediaCaptureSession, QMediaFormat, QMediaRecorder, QVideoSink,
                                  QWindowCapture)
from PySide6.QtWidgets import QWidget

from .. import capture, plat
from ..i18n import tr

log = logging.getLogger(__name__)

# The picture reaches the file a little after the sound that goes with it (drawing, the window
# capture and the encoder each take a moment). Measured on a five-minute test recording of a
# window that flashed and ticked together 61 times: sound led by 85 ms on average, with no drift
# (9 ms over the five minutes). The sound track is held back by this much when the two are joined.
PICTURE_LAG = 0.085


class SpeakerSound:
    """What the PC is playing, written to a WAV file whose time 0 is the moment start() was called."""

    def __init__(self):
        self.rate, self.channels = 48000, 2
        self.started = 0.0
        self.written = 0  # frames in the file
        self.error = ""
        self._pa = None
        self._stream = None
        self._wav: wave.Wave_write | None = None
        self._lock = threading.Lock()

    @staticmethod
    def available() -> bool:
        try:
            import pyaudiowpatch  # noqa: F401
            return True
        except Exception:  # noqa: BLE001 - the package is optional
            return False

    def start(self, path: str | Path) -> bool:
        try:
            import pyaudiowpatch as pa
            self._pa = pa.PyAudio()
            dev = self._pa.get_default_wasapi_loopback()
            self.rate, self.channels = int(dev["defaultSampleRate"]), int(dev["maxInputChannels"])
            self._wav = wave.open(str(path), "wb")
            self._wav.setnchannels(self.channels)
            self._wav.setsampwidth(2)
            self._wav.setframerate(self.rate)
            self.written = 0
            self.started = time.perf_counter()
            self._stream = self._pa.open(format=pa.paInt16, channels=self.channels, rate=self.rate, input=True,
                                         input_device_index=dev["index"], frames_per_buffer=self.rate // 50,
                                         stream_callback=self._block)
            return True
        except Exception as e:  # noqa: BLE001 - no output device, package missing, device busy
            self.error = f"{type(e).__name__}: {e}"
            log.warning("no sound for this recording: %s", self.error)
            self._close()
            return False

    def _block(self, data, frames, _info, _status):
        import pyaudiowpatch as pa
        elapsed = time.perf_counter() - self.started
        with self._lock:
            if self._wav is not None:
                gap = capture.silence_needed(elapsed, self.rate, self.written, frames)
                if gap:
                    self._silence(gap)
                self._wav.writeframes(data)
                self.written += frames
        return None, pa.paContinue

    def _silence(self, frames: int) -> None:
        chunk = b"\x00" * (2 * self.channels * min(frames, self.rate))
        left = frames
        while left > 0:
            n = min(left, self.rate)
            self._wav.writeframes(chunk[: 2 * self.channels * n])
            left -= n
        self.written += frames

    def stop(self) -> float:
        """Close the file. Returns its length in seconds (padded with silence up to now)."""
        with self._lock:
            if self._wav is not None:
                gap = int((time.perf_counter() - self.started) * self.rate) - self.written
                if gap > 0:
                    self._silence(gap)
        self._close()
        return self.written / self.rate if self.rate else 0.0

    def _close(self) -> None:
        try:
            if self._stream is not None:
                self._stream.stop_stream()
                self._stream.close()
        except Exception:  # noqa: BLE001
            pass
        self._stream = None
        with self._lock:
            try:
                if self._wav is not None:
                    self._wav.close()
            except Exception:  # noqa: BLE001
                pass
            self._wav = None
        try:
            if self._pa is not None:
                self._pa.terminate()
        except Exception:  # noqa: BLE001
            pass
        self._pa = None


# The app's own players (live viewer, replay, post player), kept so a Mac recording can take its sound from them.
_PLAYERS: list = []          # (weak reference to the QMediaPlayer, weak reference to its QAudioOutput)
# How far the picture trails the sound on the players' route. NOT MEASURED: no one has run the
# flash-and-tick test on a Mac. The Windows figure is used until someone does.
PLAYER_LAG = PICTURE_LAG


def register_player(player, audio) -> None:
    """Called by each window that plays video, so its sound can be recorded on a Mac."""
    import weakref
    _PLAYERS[:] = [(p, a) for p, a in _PLAYERS if p() is not None]
    _PLAYERS.append((weakref.ref(player), weakref.ref(audio)))


class PlayerSound:
    """The sound of the app's own players, taken from the players themselves instead of from the speakers.
    This is the Mac's route: a Mac cannot read back what its speakers play without an extra driver.

    What it records and what it leaves out, by choice:
    - the live viewer, replay and the post player, at the volume and mute the user has set on each;
    - one player at a time: the first one heard owns the track until it has been quiet for half a second;
    - not the app's alert sounds and not the built-in browser, which do not pass through these players."""

    RATE, CHANNELS = 48000, 2

    def __init__(self):
        self.rate, self.channels = self.RATE, self.CHANNELS
        self.started = 0.0
        self.written = 0
        self.error = ""
        self._wav: wave.Wave_write | None = None
        self._lock = threading.Lock()
        self._taps: list = []                 # (player, buffer output)
        self._owner = None
        self._owner_at = 0.0

    @staticmethod
    def available() -> bool:
        try:
            from PySide6.QtMultimedia import QAudioBufferOutput  # noqa: F401 - Qt 6.8 and later
            return True
        except Exception:  # noqa: BLE001
            return False

    def start(self, path: str | Path) -> bool:
        try:
            from PySide6.QtMultimedia import QAudioBufferOutput, QAudioFormat
            fmt = QAudioFormat()
            fmt.setSampleRate(self.rate)
            fmt.setChannelCount(self.channels)
            fmt.setSampleFormat(QAudioFormat.SampleFormat.Int16)
            self._wav = wave.open(str(path), "wb")
            self._wav.setnchannels(self.channels)
            self._wav.setsampwidth(2)
            self._wav.setframerate(self.rate)
            self.written = 0
            self.started = time.perf_counter()
            for pref, aref in _PLAYERS:
                player, audio = pref(), aref()
                if player is None:
                    continue
                tap = QAudioBufferOutput(fmt, player)
                tap.audioBufferReceived.connect(lambda buf, key=id(player), aref=aref: self._buffer(buf, key, aref))
                player.setAudioBufferOutput(tap)
                self._taps.append((player, tap))
            return True
        except Exception as e:  # noqa: BLE001 - an older Qt, or a player that refuses
            self.error = f"{type(e).__name__}: {e}"
            log.warning("no sound for this recording: %s", self.error)
            self._close()
            return False

    def _buffer(self, buf, key, aref) -> None:
        now = time.perf_counter()
        with self._lock:
            if self._wav is None:
                return
            if self._owner not in (None, key) and now - self._owner_at < 0.5:
                return                                   # another player has the track
            self._owner, self._owner_at = key, now
            frames = buf.frameCount()
            if frames <= 0:
                return
            data = level(bytes(buf.constData())[: frames * 2 * self.channels], aref())
            gap = capture.silence_needed(now - self.started, self.rate, self.written, frames)
            if gap:
                self._silence(gap)
            self._wav.writeframes(data)
            self.written += frames

    _silence = SpeakerSound._silence

    def stop(self) -> float:
        with self._lock:
            if self._wav is not None:
                gap = int((time.perf_counter() - self.started) * self.rate) - self.written
                if gap > 0:
                    self._silence(gap)
        self._close()
        return self.written / self.rate

    def _close(self) -> None:
        for player, tap in self._taps:
            try:
                player.setAudioBufferOutput(None)
                tap.deleteLater()
            except Exception:  # noqa: BLE001 - the window may have closed meanwhile
                pass
        self._taps = []
        with self._lock:
            try:
                if self._wav is not None:
                    self._wav.close()
            except Exception:  # noqa: BLE001
                pass
            self._wav = None


def level(data: bytes, audio) -> bytes:
    """16-bit sound as the user hears it: silent when the player is muted, quieter at a lower volume."""
    try:
        if audio is None:
            return data
        if audio.isMuted():
            return bytes(len(data))
        vol = float(audio.volume())
    except Exception:  # noqa: BLE001
        return data
    if vol >= 0.995:
        return data
    import array
    a = array.array("h")
    a.frombytes(data[: len(data) // 2 * 2])
    return array.array("h", [int(s * vol) for s in a]).tobytes()


def capturable(window: QWidget) -> QCapturableWindow | None:
    """Qt's handle for recording one of our own windows."""
    handle = window.windowHandle()
    if handle is not None:
        try:
            cw = QCapturableWindow(handle)
            if cw.isValid():
                return cw
        except TypeError:  # an older Qt: find it in the list by its title
            pass
    title = window.windowTitle()
    for cw in QWindowCapture.capturableWindows():
        if cw.isValid() and cw.description() == title:
            return cw
    return None


class AppRecording(QObject):
    """One recording of one window. start() ... stop(); `finished` carries the MP4 (or '' and why)."""

    finished = Signal(str, str)  # path, error

    def __init__(self, ffmpeg: str, parent=None):
        super().__init__(parent)
        self.ffmpeg = ffmpeg
        self.active = False
        self.started = 0.0
        self.out: Path | None = None
        self.size: tuple[int, int] | None = None   # a fixed frame to fit the picture in, or None
        self.brand: dict | None = None             # stamp the recording with this brand
        self._panel = None                         # (window, widget): record only this panel
        self._vsize = (0, 0)
        self.picture_at = 0.0  # when the first frame arrived
        self.sound: SpeakerSound | PlayerSound | None = None
        self._tmp_v: Path | None = None
        self._tmp_a: Path | None = None
        self._cap = QWindowCapture(self)
        self._session = QMediaCaptureSession(self)
        self._rec = QMediaRecorder(self)
        self._sink = QVideoSink(self)
        self._session.setWindowCapture(self._cap)
        self._session.setRecorder(self._rec)
        self._session.setVideoSink(self._sink)
        self._sink.videoFrameChanged.connect(self._frame)
        self._rec.recorderStateChanged.connect(self._state)
        self._rec.errorOccurred.connect(lambda _e, text: self._fail(text))
        self._cap.errorOccurred.connect(lambda _e, text: self._fail(text))
        self._err = ""

    def elapsed(self) -> float:
        return time.perf_counter() - self.started if self.active else 0.0

    def start(self, window: QWidget, out: str | Path, sound: bool = True, size: tuple[int, int] | None = None, fps: int = 30,
              panel: QWidget | None = None, brand: dict | None = None) -> bool:
        if self.active:
            return False
        cw = capturable(window)
        if cw is None:
            self._err = tr("This window cannot be recorded.")
            return False
        self.out, self.size, self._err, self.picture_at = Path(out), size, "", 0.0
        self.brand, self._vsize = brand, (0, 0)
        self._panel = None
        if panel is not None:  # where the panel is now; it is expected to stay put while recording
            dpr = window.devicePixelRatioF()
            tl = panel.mapTo(window, panel.rect().topLeft())
            self._panel = ((round(window.width() * dpr), round(window.height() * dpr)),
                           (round(tl.x() * dpr), round(tl.y() * dpr), round(panel.width() * dpr), round(panel.height() * dpr)))
        self.out.parent.mkdir(parents=True, exist_ok=True)
        self._tmp_v = self.out.with_name(self.out.stem + ".picture.mp4")
        self._tmp_a = self.out.with_name(self.out.stem + ".sound.wav")
        fmt = QMediaFormat(QMediaFormat.FileFormat.MPEG4)
        fmt.setVideoCodec(QMediaFormat.VideoCodec.H264)
        self._rec.setMediaFormat(fmt)
        self._rec.setQuality(QMediaRecorder.Quality.HighQuality)
        self._rec.setVideoFrameRate(fps)
        self._rec.setOutputLocation(QUrl.fromLocalFile(str(self._tmp_v)))
        self._cap.setWindow(cw)
        self.sound = None
        Sound = PlayerSound if plat.IS_MAC else SpeakerSound      # a Mac takes the sound from the app's own players
        if sound and Sound.available():
            s = Sound()
            if s.start(self._tmp_a):
                self.sound = s
        self.started = time.perf_counter()
        self.active = True
        self._cap.setActive(True)  # the picture source first: the recorder refuses to start without one
        self._rec.record()
        return True

    def _frame(self, f) -> None:
        if self.active and not self.picture_at:
            self.picture_at = time.perf_counter()
            try:
                self._vsize = (f.width(), f.height())
            except Exception:  # noqa: BLE001
                pass

    def _fail(self, text: str) -> None:
        if text:
            self._err = text
            log.warning("recording: %s", text)

    def stop(self) -> None:
        if not self.active:
            return
        self.active = False
        self._cap.setActive(False)
        if self.sound is not None:
            self.sound.stop()
        self._rec.stop()  # _state() carries on once the file is closed
        if self._rec.recorderState() == QMediaRecorder.RecorderState.StoppedState:
            # it never started (no encoder, or no permission), so no change of state is coming
            self._state(QMediaRecorder.RecorderState.StoppedState)

    def _state(self, state) -> None:
        if state != QMediaRecorder.RecorderState.StoppedState or self.active or self._tmp_v is None:
            return
        v, a, out = self._tmp_v, (self._tmp_a if self.sound is not None else None), self.out
        self._tmp_v = None
        # the sound file began when start() was called; the picture began at its first frame
        lag = PLAYER_LAG if isinstance(self.sound, PlayerSound) else PICTURE_LAG
        offset = (self.sound.started - self.picture_at + lag) if (self.sound is not None and self.picture_at) else 0.0
        crop = capture.crop_rect(self._vsize, *self._panel) if (self._panel and self._vsize[0]) else None
        stamp = None
        if self.brand and self.brand.get("stamp") and self._vsize[0]:
            from . import cards as draw
            width = self.size[0] if self.size else capture.even(crop[2] if crop else self._vsize[0])
            stamp = out.with_name(out.stem + ".stamp.png")
            if not draw.stamp_strip(self.brand, width, max(1.0, width / 1280.0)).save(str(stamp), "PNG"):
                stamp = None
        args = capture.mux_args(self.ffmpeg, v, a, out, offset, self.size, crop, stamp)

        def work() -> None:
            err = ""
            try:
                if not Path(v).exists() or Path(v).stat().st_size < 1024:
                    raise RuntimeError(self._err or tr("no picture was recorded"))
                r = subprocess.run(args, capture_output=True, text=True, creationflags=plat.NO_WINDOW, timeout=3600)
                if r.returncode != 0 or not Path(out).exists():
                    raise RuntimeError((r.stderr or tr("ffmpeg failed")).strip()[-300:])
                for tmp in (v, a, stamp):
                    if tmp:
                        Path(tmp).unlink(missing_ok=True)
            except Exception as e:  # noqa: BLE001 - reported to the user
                err = str(e)
                log.warning("recording not finished: %s", err)
            self.finished.emit("" if err else str(out), err)

        threading.Thread(target=work, name="recording-join", daemon=True).start()
