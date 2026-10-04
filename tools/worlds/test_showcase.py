"""Refuse incomplete or misleading presentation captures without a GPU."""
import json
from types import SimpleNamespace

from PIL import Image
import pytest

from tools.worlds import showcase


def test_gallery_can_select_work_without_changing_other_camera_moments():
    ticks = showcase.shot_ticks(["field_emergency", "living_colony"])
    assert ticks["field_emergency", "ego"] < ticks["field_emergency", "full"]
    assert ticks["field_emergency", "full"] == 2100
    assert ticks["living_colony", "ego"] == 250
    selected = showcase.shot_ticks(["living_colony"], 150,
                                   [showcase.clip_selection("living_colony:ego:245")])
    assert selected == {("living_colony", "full"): 150,
                        ("living_colony", "follow"): 150, ("living_colony", "ego"): 245}
    with pytest.raises(ValueError, match="not in the gallery"):
        showcase.shot_ticks(["living_colony"], selections=[("field_emergency", "ego", 475)])


def test_successful_viewer_without_output_cannot_reuse_old_image(tmp_path, monkeypatch):
    image = tmp_path / "scene.png"
    Image.new("RGB", showcase.SHOT_SIZE, "white").save(image)
    monkeypatch.setattr(showcase.subprocess, "run", lambda *a, **kw: None)
    showcase.run(["viewer"], tmp_path / "viewer.log", outputs=[image])
    with pytest.raises(FileNotFoundError):
        showcase.check_image(image)


@pytest.mark.parametrize("size", [(1920, 1080), (900, 506)])
def test_blank_or_desktop_clamped_image_is_not_a_capture(tmp_path, size):
    image = tmp_path / "scene.png"
    Image.new("RGB", size, "black").save(image)
    with pytest.raises(ValueError, match="blank|expected"):
        showcase.check_image(image)


def test_partial_final_raw_frame_is_refused(tmp_path):
    raw = tmp_path / "clip.rgba"
    frame_bytes = showcase.CLIP_SIZE[0] * showcase.CLIP_SIZE[1] * 4
    with raw.open("wb") as stream:
        stream.truncate(frame_bytes * 120 - 1)
    with pytest.raises(ValueError, match="120 complete RGBA frames"):
        showcase.check_raw(raw, 120)


@pytest.mark.parametrize("stream", [
    {"width": 1280, "height": 720, "nb_read_frames": "119"},
    {"width": 900, "height": 506, "nb_read_frames": "120"},
])
def test_encoded_clip_must_decode_at_requested_size_and_length(tmp_path, monkeypatch, stream):
    monkeypatch.setattr(showcase.subprocess, "run", lambda *a, **kw:
                        SimpleNamespace(stdout=json.dumps({"streams": [stream]})))
    with pytest.raises(ValueError, match="decoded frames|dimensions"):
        showcase.check_movie(tmp_path / "clip.mp4", 120)


def test_gallery_and_motion_cannot_render_beyond_recorded_play(tmp_path):
    source = tmp_path / "seat.jsonl"
    source.write_text('\n'.join(json.dumps(row) for row in [
        {"type": "hello"}, {"type": "view", "tick": 1}, {"type": "view", "tick": 2400},
    ]) + '\n')
    rows = showcase.recording_views(source)
    showcase.check_range(rows, 2100, 2220, source)
    with pytest.raises(ValueError, match="recorded 1 through 2400"):
        showcase.check_range(rows, 2350, 2470, source)


def test_repeated_observation_plays_a_delivered_phrase_once():
    phrases = json.loads((showcase.ROOT / "tools/viewer/radio/phrases.json").read_text())
    phrase = phrases[0]
    message = {"sender": phrase["sender"], "tick": 40, "received_tick": 65,
               "payload": {"Note": {"text": phrase["text"]}}}
    row = {"type": "view", "obs": {"radio": [message]}}
    assert list(showcase.delivered([row, row], 60, 180)) == [
        (65, showcase.ROOT / f"thaw-viewer/assets/audio/radio_{phrase['id']}.ogg")]
    assert list(showcase.delivered([row], 66, 180)) == []
