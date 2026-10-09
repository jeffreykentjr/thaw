"""Offline inspection files remain portable and failures cannot become material."""
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

import pytest

from tools.viewer import review_bundle as bundle


def curation(tmp_path, **item):
    value = {"id": "supply", "title": "Supply <work>", "status": "pending",
             "input": "pending", "audio": "pending", "notes": "Still awaiting review."}
    value.update(item)
    path = tmp_path / "curation.json"
    path.write_text(json.dumps({"title": "Inspection", "notes": "Unaccepted material.",
                               "sections": [{"title": "Supply", "items": [value]}]}))
    return path


def test_skeleton_is_visible_and_does_not_claim_complete_decoding(tmp_path):
    source = curation(tmp_path)
    result = bundle.assemble(source, tmp_path / "inspection", tmp_path / "inspection.zip")
    assert result["pending"] == 1 and result["decoded"] == 0
    with zipfile.ZipFile(tmp_path / "inspection.zip") as archive:
        text = archive.read('inspection/index.html').decode()
    assert 'Supply &lt;work&gt;' in text
    assert 'pending | pending | audio: pending' in text
    assert 'Complete media decoding has not run.' in text
    assert 'Inclusion does not accept art' in text


def test_web_build_keeps_layout_and_portable_links(tmp_path):
    web = tmp_path / 'web'
    (web / 'assets').mkdir(parents=True)
    (web / 'index.html').write_text('<script src="assets/client.js"></script>')
    (web / 'assets/client.js').write_text('console.log("reference")')
    path = curation(tmp_path, status='experimental', input='reference fixture', audio='silent',
                    files=[{'source': 'web', 'name': 'webgl2', 'kind': 'file'}])
    output = tmp_path / 'inspection'
    bundle.assemble(path, output, tmp_path / 'inspection.zip')
    with zipfile.ZipFile(tmp_path / 'inspection.zip') as archive:
        archive.extractall(tmp_path / 'unpacked')
    copied = tmp_path / 'unpacked/inspection/files/supply/webgl2'
    assert (copied / 'assets/client.js').read_text() == 'console.log("reference")'
    assert 'files/supply/webgl2/index.html' in (output / 'index.html').read_text()


@pytest.mark.parametrize('sources', [('web', 'other/index.html'),
                                   ('other/index.html', 'web'),
                                   ('web', 'other'),
                                   ('other/index.html', 'other/index.html')])
def test_shared_entry_names_cannot_replace_a_runnable_build(tmp_path, sources):
    for directory, text in [('web', 'original build'), ('other', 'different build')]:
        (tmp_path / directory).mkdir()
        (tmp_path / directory / 'index.html').write_text(text)
    source = curation(tmp_path, status='experimental',
                      files=[{'source': path, 'name': 'reference'} for path in sources])
    output, archive = tmp_path / 'inspection', tmp_path / 'inspection.zip'
    with pytest.raises(ValueError, match='duplicate destination'):
        bundle.assemble(source, output, archive)
    assert not output.exists() and not archive.exists()
    assert not list(tmp_path.glob('.inspection-*'))
    assert (tmp_path / 'web/index.html').read_text() == 'original build'
    assert (tmp_path / 'other/index.html').read_text() == 'different build'


def test_distinct_entry_names_keep_both_original_build_and_sidecar(tmp_path):
    (tmp_path / 'web').mkdir()
    (tmp_path / 'web/index.html').write_text('original build')
    (tmp_path / 'index.html').write_text('sidecar')
    source = curation(tmp_path, status='experimental',
                      files=[{'source': 'web', 'name': 'reference'},
                             {'source': 'index.html', 'name': 'sidecar.html'}])
    output = tmp_path / 'inspection'
    bundle.assemble(source, output, tmp_path / 'inspection.zip')
    with zipfile.ZipFile(tmp_path / 'inspection.zip') as archive:
        assert archive.read('inspection/files/supply/reference/index.html') == b'original build'
        assert archive.read('inspection/files/supply/sidecar.html') == b'sidecar'


@pytest.mark.parametrize('location', ['curation', 'artifact'])
def test_bearer_material_rejected_without_partial_output(tmp_path, location):
    item = {'status': 'historical failure', 'input': 'actual input', 'audio': 'silent'}
    secret = 'ws://localhost:8080/seat?token=private-value'
    if location == 'curation':
        item['command'] = secret
    else:
        (tmp_path / 'host.log').write_text(secret)
        item['files'] = [{'source': 'host.log', 'name': 'host.log'}]
    with pytest.raises(ValueError, match='bearer'):
        bundle.assemble(curation(tmp_path, **item), tmp_path / 'inspection')
    assert not (tmp_path / 'inspection').exists()
    assert not list(tmp_path.glob('.inspection-*'))


@pytest.mark.parametrize('field', ['title', 'notes', 'command'])
@pytest.mark.parametrize('escaped', [r'\u003ftoken=', r'?\u0074oken='])
def test_decoded_curation_credentials_fail_before_creating_output_parent(tmp_path, field, escaped):
    source = curation(tmp_path, **{field: 'wss://localhost/seat?token=private-value'})
    source.write_text(source.read_text().replace('?token=', escaped))
    assert not bundle.SECRET.search(source.read_text())
    output = tmp_path / 'new-parent' / 'inspection'
    archive = tmp_path / 'new-parent' / 'inspection.zip'
    with pytest.raises(ValueError, match='bearer'):
        bundle.assemble(source, output, archive)
    assert not output.parent.exists()


@pytest.mark.parametrize('location', ['curation', 'artifact', 'rendered'])
def test_html_interpreted_credentials_do_not_publish(tmp_path, monkeypatch, location):
    route = 'wss://localhost/seat&quest;token=private-value'
    item = {}
    if location == 'curation':
        item['command'] = route
    elif location == 'artifact':
        (tmp_path / 'host.html').write_text(route)
        item.update(status='historical failure',
                    files=[{'source': 'host.html', 'name': 'host.html'}])
    else:
        monkeypatch.setattr(bundle, 'render', lambda *args: route)
    with pytest.raises(ValueError, match='bearer'):
        bundle.assemble(curation(tmp_path, **item), tmp_path / 'inspection', tmp_path / 'inspection.zip')
    assert not (tmp_path / 'inspection').exists()
    assert not (tmp_path / 'inspection.zip').exists()
    assert not list(tmp_path.glob('.inspection-*'))


@pytest.mark.parametrize('paths', [('same', 'same'), ('directory', 'directory/archive.zip'),
                                 ('archive.zip/directory', 'archive.zip'),
                                 ('directory', 'unused/../directory')])
def test_overlapping_output_paths_fail_before_mutation(tmp_path, paths):
    source = curation(tmp_path)
    parent = tmp_path / 'new-parent'
    with pytest.raises(ValueError, match='must not overlap'):
        bundle.assemble(source, parent / paths[0], parent / paths[1])
    assert not parent.exists()


@pytest.mark.parametrize('name', ['../escape', '/tmp/escape', 'a/b', '..'])
def test_unsafe_destination_refused(tmp_path, name):
    (tmp_path / 'input.txt').write_text('safe')
    source = curation(tmp_path, status='current reference', files=[{'source': 'input.txt', 'name': name}])
    with pytest.raises(ValueError, match='unsafe local name'):
        bundle.assemble(source, tmp_path / 'inspection')


def test_symlink_and_size_overflow_do_not_publish(tmp_path):
    (tmp_path / 'input.txt').write_text('safe input')
    (tmp_path / 'linked.txt').symlink_to(tmp_path / 'input.txt')
    source = curation(tmp_path, status='experimental', files=[{'source': 'linked.txt', 'name': 'notes.txt'}])
    with pytest.raises(ValueError, match='linked source'):
        bundle.assemble(source, tmp_path / 'inspection')
    source = curation(tmp_path, status='experimental', files=[{'source': 'input.txt', 'name': 'notes.txt'}])
    with pytest.raises(ValueError, match='size cap'):
        bundle.assemble(source, tmp_path / 'inspection', tmp_path / 'inspection.zip', limit=4)
    assert not (tmp_path / 'inspection').exists()
    assert not (tmp_path / 'inspection.zip').exists()


def test_pending_and_successful_empty_material_are_not_interchangeable(tmp_path):
    (tmp_path / 'input.txt').write_text('safe')
    with pytest.raises(ValueError, match='pending item'):
        bundle.assemble(curation(tmp_path, files=[{'source': 'input.txt', 'name': 'notes.txt'}]),
                        tmp_path / 'inspection')
    with pytest.raises(ValueError, match='no material'):
        bundle.assemble(curation(tmp_path, status='current reference'), tmp_path / 'inspection')


def test_full_decode_detects_truncated_audio(tmp_path):
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        pytest.skip('optional media tools are unavailable')
    wav = tmp_path / 'contact.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'sine=frequency=400:duration=0.2',
                    '-threads', '1', str(wav)], check=True)
    result = bundle.decode_media(wav, {'audio': True, 'seconds': .2})
    assert result['complete_decode'] and result['audio_streams'] == 1
    # A playable WAV header with missing sample bytes still passes a header probe.
    wav.write_bytes(wav.read_bytes()[:-2000])
    with pytest.raises(subprocess.CalledProcessError):
        bundle.decode_media(wav)


def test_dimensions_and_audio_are_checked_before_publishing(tmp_path, monkeypatch):
    info = {'streams': [{'codec_type': 'video', 'width': 1280, 'height': 720,
                         'avg_frame_rate': '30/1'}], 'format': {'duration': '90'}}
    monkeypatch.setattr(bundle, 'run', lambda *args: type('Result', (), {'stdout': json.dumps(info)})())
    with pytest.raises(ValueError, match='missing audio'):
        bundle.decode_media(Path('silent.mp4'), {'size': [1280, 720], 'fps': 30, 'seconds': 90, 'audio': True})
    with pytest.raises(ValueError, match='dimensions'):
        bundle.decode_media(Path('wrong.mp4'), {'size': [1920, 1080]})


@pytest.fixture(scope='module')
def single_stream_media(tmp_path_factory):
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        pytest.skip('optional media tools are unavailable')
    directory = tmp_path_factory.mktemp('single-stream-media')
    wav, video = directory / 'contact.wav', directory / 'silent.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'sine=frequency=400:duration=0.2',
                    '-threads', '1', str(wav)], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=size=32x32:rate=5:duration=0.2',
                    '-an', '-c:v', 'libx264', '-threads', '1', str(video)], check=True)
    return {'audio': wav, 'video': video}


@pytest.mark.parametrize('kind', ['audio', 'video'])
def test_declared_media_kind_requires_its_stream_before_publication(tmp_path, single_stream_media, kind):
    other = 'video' if kind == 'audio' else 'audio'
    source = curation(tmp_path, status='experimental', input='reference fixture', audio='live source',
                      files=[{'source': str(single_stream_media[other]), 'name': 'media', 'kind': kind}])
    output, archive = tmp_path / 'inspection', tmp_path / 'inspection.zip'
    with pytest.raises(ValueError, match=f'missing {kind} stream'):
        bundle.assemble(source, output, archive, decode=True)
    assert not output.exists() and not archive.exists()
    assert not list(tmp_path.glob('.inspection-*'))

    source = curation(tmp_path, status='experimental', input='reference fixture', audio='silent',
                      files=[{'source': str(single_stream_media[kind]), 'name': 'media', 'kind': kind}])
    assert bundle.assemble(source, output, archive, decode=True)['decoded'] == 1
    decoded = json.loads((output / 'media-decode.json').read_text())[0]
    assert decoded['complete_decode'] and decoded[f'{kind}_streams'] == 1
    assert decoded[f'{other}_streams'] == 0
